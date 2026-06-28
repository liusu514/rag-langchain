# 更新日志

本文档记录 RAG 智能对话助手的所有重要更改。

---

## [1.1.0] - 2026-06-28

### ✨ 新增功能

- **文档查重功能**：上传文档时自动检测是否已存在于知识库中
  - 使用 MD5 哈希算法为每个文档块生成唯一标识
  - 上传重复文档时，前端显示提示信息
  - 支持同一批次内的重复检测

- **上传时间记录**：文档入库时自动记录上传时间
  - 在文档元数据中添加 `upload_time` 字段
  - 格式：`YYYY-MM-DD HH:MM:SS`
  - 方便后续追溯文档来源

- **AI 流式输出**：实现打字机效果的逐字输出
  - 自定义 `StreamlitCallbackHandler` 回调处理器
  - 实时显示 AI 生成的每个 token
  - 添加光标动画效果，提升用户体验
  - 新增 `query_stream()` 方法支持流式查询
  - 优化输出完成后的 UI 响应，移除 spinner 延迟

- **智能问答增强**：AI 可基于自身知识回答问题
  - 修改提示词模板，支持双重回答策略
  - 文档有相关内容时标注 `【基于文档】`
  - 文档无相关内容时使用 AI 自身知识回答，标注 `【基于AI知识】`
  - 不再拒绝回答与文档无关的问题

- **历史会话保存功能**：对话历史持久化存储
  - 新增 `SessionManager` 会话管理模块
  - 对话自动保存到本地 JSON 文件
  - 支持多会话管理（新建、切换、删除）
  - 会话标题自动使用最后一条消息的简要
  - 历史会话列表显示更新时间

- **界面优化**：提升用户体验
  - 页面标题改为"知识库专业助手"
  - 侧边栏重新布局：知识库管理 → 会话管理
  - 移除侧边栏 Logo，直接展示功能
  - 固定侧边栏宽度为 300px，禁止拖动调整
  - 历史会话按时间分组显示（今天、昨天、最近7天、月份）
  - 会话操作菜单使用 popover 弹窗（置顶、重命名、删除）
  - 新增会话置顶功能，置顶会话显示在最前面

### 🐛 问题修复

- **修复 TextLoader 编码问题**：Windows 环境下 TXT 文件读取失败
  - 原因：TextLoader 默认使用 GBK 编码，中文文件需要 UTF-8
  - 解决：为 TextLoader 显式指定 `encoding="utf-8"`

- **修复 LangChain 模块导入错误**：`ModuleNotFoundError: No module named 'langchain.chains'`
  - 原因：LangChain 1.x 重构了模块结构
  - 解决：将旧 API 导入改为使用 `langchain_classic` 包

- **修复 Memory output_key 错误**：`Got multiple output keys` 错误
  - 原因：`ConversationBufferWindowMemory` 不知道从多个输出键中选择哪个保存
  - 解决：为 memory 组件显式设置 `output_key = "answer"`

### 🔧 配置变更

- **移除 .env 文件**：API 密钥等敏感配置改为从系统环境变量读取
- **移除 python-dotenv 依赖**：不再需要从文件加载环境变量

### 📦 依赖更新

- 安装 `langchain-ollama`：Ollama 嵌入模型支持
- 安装 `langchain-classic`：兼容旧版 LangChain API
- 安装 `langchain-text-splitters`：文本分割器
- 安装 `pypdf`、`docx2txt`：文档处理支持

---

## [1.0.0] - 2026-06-28

### 🎉 初始版本

#### 核心功能

- **文档上传与处理**
  - 支持 PDF、TXT、DOCX 格式文档
  - 自动文档分割（可配置分块大小和重叠）

- **向量检索**
  - 使用 Ollama 本地嵌入模型（qwen3-embedding）
  - Chroma 向量数据库持久化存储
  - 基于语义相似度的智能检索

- **智能问答**
  - 集成小米 mimo API（云端 LLM）
  - 支持多轮对话（保留最近 10 轮历史）
  - 自定义提示词模板

- **Web 界面**
  - Streamlit 构建的交互式对话界面
  - 侧边栏知识库管理
  - 显示参考来源

#### 技术架构

| 组件 | 技术选型 | 说明 |
|------|----------|------|
| 前端框架 | Streamlit | 快速构建 Web 界面 |
| RAG 框架 | LangChain | 文档处理、检索、对话链 |
| 嵌入模型 | Ollama (qwen3-embedding) | 本地运行，免费 |
| 向量数据库 | Chroma | 轻量级，本地持久化 |
| 大语言模型 | 小米 mimo API | 云端调用 |

---

## 项目结构

```
rag-chat-assistant/
├── app.py                    # Streamlit 主应用
├── requirements.txt          # Python 依赖
├── CHANGELOG.md              # 更新日志
├── config/
│   └── settings.py           # 全局配置
├── core/
│   ├── __init__.py
│   ├── embeddings.py         # 嵌入模型封装
│   ├── vectorstore.py        # 向量数据库（含查重、上传时间记录）
│   ├── llm.py                # LLM API 封装
│   └── rag_chain.py          # RAG 对话链
├── utils/
│   ├── __init__.py
│   ├── document_loader.py    # 文档加载器
│   └── text_splitter.py      # 文本分割器
└── data/
    ├── documents/            # 上传的原始文档
    └── chroma_db/            # Chroma 向量数据库
```

---

## 环境变量配置

| 变量名 | 说明 | 示例值 |
|--------|------|--------|
| `OLLAMA_BASE_URL` | Ollama 服务地址 | `http://localhost:11434` |
| `EMBEDDING_MODEL` | 嵌入模型名称 | `qwen3-embedding` |
| `MIMO_API_KEY` | 小米 mimo API 密钥 | - |
| `MIMO_API_BASE` | 小米 mimo API 地址 | `https://api.xiaomi.com/v1` |
| `MIMO_MODEL` | 小米 mimo 模型名称 | `mimo-v2.5-pro` |
| `CHROMA_PERSIST_DIR` | Chroma 数据存储目录 | `./data/chroma_db` |
| `COLLECTION_NAME` | 向量集合名称 | `rag_collection` |
| `CHUNK_SIZE` | 文本分块大小 | `500` |
| `CHUNK_OVERLAP` | 分块重叠大小 | `50` |
| `TOP_K` | 检索返回的文档数量 | `3` |
