"""
Memory 管理服务
"""

from langchain.memory import ConversationSummaryBufferMemory
from langchain_community.chat_message_histories import SQLChatMessageHistory
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
import os


class PersistentMemoryManager:
    """持久化记忆管理器 - 支持断点续传"""

    def __init__(self, document_id, config, db_path=None):
        self.document_id = document_id
        self.config = config

        # 默认数据库路径
        if db_path is None:
            base_dir = os.path.abspath(os.path.dirname(__file__))
            db_path = os.path.join(base_dir, '..', 'database.db')

        self.llm = self._create_llm()

        # 使用数据库存储对话历史
        self.message_history = SQLChatMessageHistory(
            session_id=f"doc_{document_id}",
            connection=f"sqlite:///{db_path}",  # 使用新的参数名
            table_name="chapter_memory"
        )

        # 基于数据库历史的 Memory (禁用自动token计算以避免兼容性问题)
        self.memory = ConversationSummaryBufferMemory(
            llm=self.llm,
            max_token_limit=2000,
            chat_memory=self.message_history,
            return_messages=True,
            memory_key="chapter_history"
        )

    def _create_llm(self):
        """创建用于摘要的 LLM"""
        if self.config.llm_provider == 'openai':
            params = {
                'model': self.config.llm_model,
                'api_key': self.config.llm_api_key,
                'temperature': 0.3  # 摘要用较低温度
            }
            if self.config.llm_base_url:
                params['base_url'] = self.config.llm_base_url
            return ChatOpenAI(**params)

        elif self.config.llm_provider == 'claude':
            return ChatAnthropic(
                model=self.config.llm_model,
                anthropic_api_key=self.config.llm_api_key,
                temperature=0.3
            )

        else:
            # 兼容 OpenAI API 的其他模型
            params = {
                'model': self.config.llm_model,
                'api_key': self.config.llm_api_key,
                'temperature': 0.3
            }
            if self.config.llm_base_url:
                params['base_url'] = self.config.llm_base_url
            return ChatOpenAI(**params)

    def add_chapter(self, chapter_title, chapter_content):
        """添加章节（自动持久化）"""
        try:
            self.memory.save_context(
                {"input": f"章节：{chapter_title}"},
                {"output": chapter_content}
            )
        except Exception as e:
            # 如果Memory保存失败(如token计算问题),至少保存到消息历史中
            print(f"Memory保存警告 (已降级为简单存储): {e}")
            try:
                from langchain.schema import HumanMessage, AIMessage
                self.message_history.add_message(HumanMessage(content=f"章节：{chapter_title}"))
                self.message_history.add_message(AIMessage(content=chapter_content))
            except Exception as e2:
                print(f"消息历史保存也失败: {e2}")
        # 数据自动保存到数据库

    def get_context(self):
        """获取上下文（从数据库读取）"""
        try:
            return self.memory.load_memory_variables({})
        except Exception as e:
            print(f"获取 Memory 上下文失败: {e}")
            return {"chapter_history": []}

    def clear(self):
        """清空记忆"""
        self.memory.clear()

    def get_token_count(self):
        """获取当前 Memory 的 token 数量（估算）"""
        try:
            messages = self.memory.chat_memory.messages
            total_chars = sum(len(msg.content) for msg in messages)
            # 粗略估算：中文约 2 字符 = 1 token，英文约 4 字符 = 1 token
            return total_chars // 3
        except:
            return 0
