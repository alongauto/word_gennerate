# DeepSeek API 快速参考

## 🔑 配置信息

```
API Key: sk-fb41a8731d824a9f87e3514f01d74a51
Base URL: https://api.deepseek.com
模型: deepseek-chat / deepseek-reasoner
```

## 🚀 快速开始

### 1. 启动服务
```bash
cd backend
python app.py
```

### 2. Web 配置
访问: http://localhost:5000
点击右上角 "⚙️ 配置"

### 3. 填写表单
- 提供商: `deepseek`
- 模型: `deepseek-chat`
- API Key: `sk-fb41a8731d824a9f87e3514f01d74a51`
- Base URL: `https://api.deepseek.com`

### 4. 创建文档
1. 新建文档
2. 添加章节
3. 点击生成
4. 导出 Word

## 🧪 测试脚本

### 功能测试
```bash
cd backend
python test_deepseek.py
```

### 配置测试
```bash
cd backend
python test_api_config.py
```

## 📊 测试结果

| 测试 | 结果 |
|------|------|
| API 连接 | ✅ 通过 |
| 流式输出 | ✅ 通过 |
| 中文生成 | ✅ 通过 |
| 系统提示词 | ✅ 通过 |
| 保存配置 | ✅ 通过 |
| 读取配置 | ✅ 通过 |

**总计**: 6/6 核心功能通过

## 💡 使用建议

### Temperature 设置
- 技术文档: `0.5-0.6`
- 产品文档: `0.7-0.8`
- 创意内容: `0.8-0.9`

### Max Tokens 设置
- 短章节 (< 500字): `1000`
- 中等章节 (500-1000字): `2000`
- 长章节 (> 1000字): `3000`

### Prompt 要点
1. 明确结构（编号列表）
2. 指定格式（Markdown）
3. 控制字数（范围）
4. 说明风格（专业/通俗）

## 📁 相关文件

- `backend/services/llm_service.py:64-73` - DeepSeek 集成代码
- `backend/test_deepseek.py` - 功能测试脚本
- `backend/test_api_config.py` - 配置测试脚本
- `DeepSeek配置指南.md` - 详细指南
- `DeepSeek集成测试报告.md` - 完整测试报告

## 🔗 资源链接

- DeepSeek API 文档: https://api-docs.deepseek.com/zh-cn/
- 项目地址: http://localhost:5000
- API 端点: http://localhost:5000/api/

---

**状态**: ✅ 就绪
**版本**: 1.0
**日期**: 2026-01-09
