# Word AI 文档生成系统

基于 LangChain 和 Flask 的智能 Word 文档生成系统，支持多章节文档的 AI 自动生成、流式输出、上下文记忆和富文本编辑。

## ✨ 核心功能

- 📝 **多文档管理**：创建和管理多个文档项目
- 🤖 **AI 智能生成**：使用大语言模型自动生成章节内容
- 🔄 **流式输出**：实时显示生成过程，提升用户体验
- 🧠 **上下文记忆**：利用 LangChain Memory 保持章节间内容一致性
- ✏️ **富文本编辑**：支持手动编辑 AI 生成的内容
- 📄 **Word 导出**：支持目录、图片、表格等复杂格式
- 🔧 **灵活配置**：支持 OpenAI、Claude 等多种大模型

## 🏗️ 技术架构

- **前端**：HTML5 + Bootstrap 5 + Quill.js
- **后端**：Python 3.9+ + Flask + LangChain
- **数据库**：SQLite + SQLAlchemy
- **AI 框架**：LangChain (支持多种 LLM)
- **文档生成**：python-docx + Markdown

## 📦 安装部署

### 1. 环境要求

- Python 3.9 或更高版本
- pip（Python 包管理器）
- 现代浏览器（Chrome、Firefox、Edge 等）

### 2. 安装步骤

#### 克隆或下载项目

```bash
cd word_gennerate
```

#### 安装 Python 依赖

```bash
cd backend
pip install -r requirements.txt
```

如果遇到安装问题，可以尝试：

```bash
# 使用国内镜像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

#### 创建环境变量（可选）

创建 `backend/.env` 文件：

```env
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
```

### 3. 启动应用

```bash
cd backend
python app.py
```

启动成功后，你会看到：

```
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║        Word AI 文档生成系统                              ║
║        后端服务已启动                                    ║
║                                                          ║
║        访问地址: http://localhost:5000                   ║
║        API 文档: http://localhost:5000/api/              ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
```

### 4. 访问系统

打开浏览器访问：http://localhost:5000

## 📖 使用指南

### 第一步：配置 AI 模型

1. 点击右上角的 **⚙️ 配置** 按钮
2. 选择模型提供商（OpenAI / Claude / 自定义）
3. 填写 API Key 和其他配置信息
4. 设置全局系统提示词（定义文档整体风格）
5. 点击 **保存配置**

**示例配置：**

- **OpenAI**
  - 模型：`gpt-4` 或 `gpt-3.5-turbo`
  - API Key：从 https://platform.openai.com/api-keys 获取

- **Claude**
  - 模型：`claude-3-opus-20240229`
  - API Key：从 https://console.anthropic.com/ 获取

### 第二步：创建文档

1. 在首页点击 **➕ 新建文档**
2. 输入文档标题和描述
3. 点击 **创建**

### 第三步：添加章节

1. 进入文档编辑页面
2. 点击 **➕ 添加章节**
3. 填写：
   - **章节标题**：如"第一章 项目背景"
   - **生成描述**：简要说明本章节需要生成的内容
   - **章节 Prompt**：详细的生成要求
4. 点击 **保存**

**Prompt 示例：**

```
请生成一份详细的项目背景介绍，包括：
1. 行业现状和痛点
2. 项目目标和愿景
3. 目标用户群体
4. 预期效益

要求：内容专业、数据支撑、逻辑清晰，字数 800-1000 字。
```

### 第四步：生成内容

有三种生成模式：

1. **单章生成**：点击某个章节的 **生成** 按钮
2. **顺序生成**：从第一章开始依次生成所有章节
3. **批量生成**：点击 **🚀 生成全部** 按钮

生成过程中，内容会实时显示在右侧预览区。

### 第五步：编辑和完善

1. 点击 **查看** 按钮查看生成的内容
2. 点击 **编辑内容** 进行手动修改
3. 使用富文本编辑器调整格式
4. 点击 **保存编辑**

### 第六步：导出 Word 文档

1. 点击页面右上角的 **⬇️ 导出** 按钮
2. 浏览器会自动下载 `.docx` 格式的文档
3. 在 Word 中打开后，右键点击目录选择"更新域"以生成完整目录

## 🎯 核心特性说明

### 1. LangChain Memory 机制

系统使用 `ConversationSummaryBufferMemory` 实现章节间的上下文记忆：

- **自动摘要**：旧章节内容会被智能压缩成摘要
- **完整记忆**：最近的章节保留完整内容
- **持久化**：Memory 数据存储在数据库中，支持断点续传

**效果**：
- 第2章生成时会参考第1章的内容
- 第3章生成时会参考第1、2章的内容
- 保证人物、情节、风格的一致性

### 2. 流式输出

使用 Server-Sent Events (SSE) 技术实现：

- 生成过程实时显示
- 无需等待全部生成完毕
- 提升用户体验

### 3. Markdown 支持

生成的内容支持 Markdown 格式：

- 标题：`# ## ###`
- 列表：`- 1.`
- 表格：`| 列1 | 列2 |`
- 图片：`![描述](url)`
- 粗体/斜体：`**粗体** *斜体*`

导出时会自动转换为 Word 格式。

## 📁 项目结构

```
word_gennerate/
├── backend/
│   ├── models/               # 数据库模型
│   │   ├── config.py        # 配置表
│   │   ├── document.py      # 文档表
│   │   ├── chapter.py       # 章节表
│   │   └── generation_history.py  # 生成历史
│   ├── services/            # 业务逻辑
│   │   ├── llm_service.py   # LangChain 集成
│   │   ├── memory_service.py  # Memory 管理
│   │   └── word_service.py  # Word 生成
│   ├── routes/              # API 路由
│   │   ├── documents.py     # 文档 API
│   │   ├── chapters.py      # 章节 API
│   │   ├── streaming.py     # 流式生成 API
│   │   ├── config_routes.py # 配置 API
│   │   └── export.py        # 导出 API
│   ├── app.py              # Flask 应用入口
│   ├── config.py           # 应用配置
│   ├── requirements.txt    # Python 依赖
│   └── database.db         # SQLite 数据库
├── frontend/
│   ├── index.html          # 文档列表页
│   ├── editor.html         # 编辑器页面
│   ├── config.html         # 配置页面
│   ├── css/
│   │   └── style.css       # 样式文件
│   └── js/
│       ├── api.js          # API 封装
│       ├── app.js          # 首页逻辑
│       ├── editor.js       # 编辑器逻辑
│       └── streaming.js    # 流式输出
├── outputs/                # 生成的 Word 文档
├── 技术方案设计文档.md      # 详细技术方案
└── README.md              # 本文件
```

## 🔧 API 文档

### 文档管理

- `GET /api/documents` - 获取所有文档
- `POST /api/documents` - 创建新文档
- `GET /api/documents/<id>` - 获取文档详情
- `PUT /api/documents/<id>` - 更新文档
- `DELETE /api/documents/<id>` - 删除文档

### 章节管理

- `GET /api/chapters?document_id=<id>` - 获取章节列表
- `POST /api/chapters` - 创建章节
- `PUT /api/chapters/<id>` - 更新章节
- `DELETE /api/chapters/<id>` - 删除章节
- `POST /api/chapters/reorder` - 调整章节顺序

### 内容生成

- `GET /api/stream/generate/<chapter_id>` - 流式生成章节（SSE）
- `GET /api/stream/generate/batch/<document_id>` - 批量生成

### 配置管理

- `GET /api/config` - 获取配置
- `POST /api/config` - 保存配置

### 导出

- `GET /api/export/word/<document_id>` - 导出 Word 文档

## 🐛 常见问题

### 1. 安装依赖失败

**问题**：`pip install` 报错

**解决**：
```bash
# 使用国内镜像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 或升级 pip
pip install --upgrade pip
```

### 2. 启动后无法访问

**问题**：浏览器打开 http://localhost:5000 无法访问

**解决**：
- 检查 Python 程序是否正常运行
- 确认端口 5000 没有被占用
- 尝试访问 http://127.0.0.1:5000

### 3. 生成内容失败

**问题**：点击生成按钮后报错

**解决**：
- 检查 AI 配置是否正确（API Key、模型名称）
- 检查网络连接（是否能访问 OpenAI/Claude API）
- 查看浏览器控制台（F12）的错误信息
- 查看后端终端的错误日志

### 4. Word 导出失败

**问题**：点击导出按钮后没有下载

**解决**：
- 确保至少有一个章节已生成内容
- 检查 `outputs` 目录是否有写入权限
- 查看后端终端的错误信息

### 5. 内容不一致

**问题**：生成的章节内容前后矛盾

**解决**：
- 确保按顺序生成章节（不要跳章节生成）
- 优化全局系统提示词，明确一致性要求
- 调整 Memory 的 `max_token_limit` 参数（在 `memory_service.py` 中）

## 🔒 安全建议

1. **不要**在生产环境中使用默认的 `SECRET_KEY`
2. **不要**将 API Key 提交到代码仓库
3. 建议使用环境变量存储敏感信息
4. 生产部署时启用 HTTPS

## 🚀 性能优化建议

1. **使用更快的模型**：如 `gpt-3.5-turbo` 代替 `gpt-4`
2. **减小 max_tokens**：根据需求调整每次生成的最大 token 数
3. **调整 Memory 参数**：在 `memory_service.py` 中修改 `max_token_limit`
4. **使用 Redis**：替换 SQLite 作为 Memory 存储（需修改代码）

## 📝 许可证

MIT License

## 🙏 致谢

- [LangChain](https://github.com/langchain-ai/langchain) - AI 应用框架
- [Flask](https://flask.palletsprojects.com/) - Web 框架
- [python-docx](https://python-docx.readthedocs.io/) - Word 文档处理
- [Quill](https://quilljs.com/) - 富文本编辑器
- [Bootstrap](https://getbootstrap.com/) - UI 框架

## 📧 联系方式

如有问题或建议，欢迎提交 Issue。

---

**开发日期**：2026-01-09
**版本**：v1.0
**作者**：Claude Code with Happy
