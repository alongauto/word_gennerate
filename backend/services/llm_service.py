"""
LLM 服务 - 章节生成
"""

from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain.callbacks.base import BaseCallbackHandler
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import StrOutputParser
from .memory_service import PersistentMemoryManager
import queue
import threading


class StreamingCallbackHandler(BaseCallbackHandler):
    """自定义流式回调处理器"""

    def __init__(self, token_queue):
        self.queue = token_queue

    def on_llm_new_token(self, token: str, **kwargs):
        """每生成一个 token 就调用"""
        self.queue.put(token)

    def on_llm_end(self, response, **kwargs):
        """生成结束"""
        self.queue.put(None)  # 发送结束信号

    def on_llm_error(self, error, **kwargs):
        """生成错误"""
        self.queue.put(f"\n\n[错误: {str(error)}]")
        self.queue.put(None)


class ChapterGenerationService:
    """章节生成服务（支持流式输出）"""

    def __init__(self, document_id, config):
        self.document_id = document_id
        self.config = config
        self.llm = self._create_llm(streaming=False)
        self.llm_streaming = self._create_llm(streaming=True)
        self.memory_manager = PersistentMemoryManager(document_id, config)
        self.prompt = self._create_prompt_template()

    def _create_llm(self, streaming=False):
        """创建 LLM 实例"""
        common_params = {
            'temperature': self.config.llm_temperature,
            'max_tokens': self.config.llm_max_tokens
        }

        if self.config.llm_provider == 'openai':
            params = {
                'model': self.config.llm_model,
                'api_key': self.config.llm_api_key,
                'streaming': streaming,
                **common_params
            }
            if self.config.llm_base_url:
                params['base_url'] = self.config.llm_base_url
            return ChatOpenAI(**params)

        elif self.config.llm_provider == 'deepseek':
            # DeepSeek 使用兼容 OpenAI API 的接口
            params = {
                'model': self.config.llm_model,
                'api_key': self.config.llm_api_key,
                'base_url': self.config.llm_base_url or 'https://api.deepseek.com',
                'streaming': streaming,
                **common_params
            }
            return ChatOpenAI(**params)

        elif self.config.llm_provider == 'claude':
            return ChatAnthropic(
                model=self.config.llm_model,
                anthropic_api_key=self.config.llm_api_key,
                streaming=streaming,
                **common_params
            )

        else:
            # 兼容 OpenAI API 的其他模型
            params = {
                'model': self.config.llm_model,
                'api_key': self.config.llm_api_key,
                'streaming': streaming,
                **common_params
            }
            if self.config.llm_base_url:
                params['base_url'] = self.config.llm_base_url
            return ChatOpenAI(**params)

    def _create_prompt_template(self):
        """创建 Prompt 模板"""
        return ChatPromptTemplate.from_messages([
            ("system", "{global_system_prompt}"),
            MessagesPlaceholder(variable_name="chapter_history"),
            ("user", """
【当前章节信息】
标题: {chapter_title}

【生成要求】
{chapter_prompt}

【用户描述】
{user_description}

请根据以上要求和前文内容，生成符合要求的章节内容。

要求:
1. 与前面章节保持风格一致、逻辑连贯
2. 支持 Markdown 格式（标题、列表、表格、图片等）
3. 内容详实、结构清晰
4. 如需插入图片，使用 Markdown 格式: ![图片描述](placeholder.jpg)
5. 如需插入表格，使用 Markdown 表格语法
            """)
        ])

    def generate_chapter_streaming(self, chapter):
        """流式生成章节内容（生成器）"""

        # 创建队列用于接收流式内容
        token_queue = queue.Queue()

        # 获取上下文
        context = self.memory_manager.get_context()

        # 构建输入
        inputs = {
            "global_system_prompt": self.config.global_system_prompt or "你是一个专业的文档撰写助手。",
            "chapter_history": context.get("chapter_history", []),
            "chapter_title": chapter.title,
            "chapter_prompt": chapter.chapter_prompt,
            "user_description": chapter.user_description or ""
        }

        # 创建回调处理器
        callback = StreamingCallbackHandler(token_queue)

        # 在新线程中执行生成
        def generate():
            try:
                chain = self.prompt | self.llm_streaming
                chain.invoke(
                    inputs,
                    config={"callbacks": [callback]}
                )
            except Exception as e:
                token_queue.put(f"\n\n[生成错误: {str(e)}]")
                token_queue.put(None)

        thread = threading.Thread(target=generate)
        thread.start()

        # 从队列中读取并 yield
        full_content = ""
        while True:
            token = token_queue.get()
            if token is None:
                break
            full_content += token
            yield token

        # 保存到 Memory
        if full_content and not full_content.startswith("\n\n[生成错误"):
            self.memory_manager.add_chapter(chapter.title, full_content)

    def generate_chapter_sync(self, chapter):
        """同步生成章节内容（不使用流式）"""

        # 获取上下文
        context = self.memory_manager.get_context()

        # 构建输入
        inputs = {
            "global_system_prompt": self.config.global_system_prompt or "你是一个专业的文档撰写助手。",
            "chapter_history": context.get("chapter_history", []),
            "chapter_title": chapter.title,
            "chapter_prompt": chapter.chapter_prompt,
            "user_description": chapter.user_description or ""
        }

        # 执行生成
        chain = self.prompt | self.llm | StrOutputParser()
        content = chain.invoke(inputs)

        # 保存到 Memory
        self.memory_manager.add_chapter(chapter.title, content)

        return content
