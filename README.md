# 🤖 智扫通机器人智能客服

基于 **LangGraph + RAG + Streamlit** 的智能客服系统，专为扫地机器人场景打造。支持多工具调用、动态提示词切换、报告生成和流式对话。

## 🏗️ 架构概览

```
├── app.py                     # Streamlit 前端入口
├── agent/
│   ├── react_agent.py         # ReAct 智能体核心
│   └── tools/
│       ├── agent_tools.py     # 工具集（RAG检索、天气、用户信息等）
│       └── middleware.py      # 中间件（工具监控、提示词切换、日志）
├── rag/
│   ├── rag_service.py         # RAG 总结服务
│   └── vector_store.py        # Chroma 向量数据库
├── model/
│   └── factory.py             # 模型工厂（ChatTongyi + DashScopeEmbeddings）
├── utils/
│   ├── config_handler.py      # YAML 配置加载
│   ├── prompt_loader.py       # 提示词加载器
│   ├── logger_handler.py      # 日志系统
│   ├── path_tool.py           # 路径工具
│   └── file_handler.py        # 文件处理（PDF/TXT加载、MD5去重）
├── config/
│   ├── rag.yml                # 模型与RAG配置
│   ├── chroma_config.yml      # 向量数据库配置
│   ├── prompts.yml            # 提示词路径配置
│   └── agent.yml              # Agent 配置
├── prompts/
│   ├── main_prompt.txt        # 主系统提示词
│   ├── rag_summarize_prompt.txt  # RAG 总结提示词
│   └── report_prompt.txt      # 报告生成提示词
├── data/                      # 知识库文档
│   └── external/records.csv   # 外部数据
└── .env.example               # 环境变量模板
```

## 🚀 快速开始

### 1. 环境要求

- Python >= 3.14
- [uv](https://docs.astral.sh/uv/) 包管理器
- 阿里云 DashScope API Key

### 2. 克隆项目

```bash
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>
```

### 3. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的 API Key：

```env
ALIBABA_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
ALIBABA_API_KEY=你的阿里云API Key
DASHSCOPE_API_KEY=你的DashScope API Key
```

> 前往 [阿里云 DashScope](https://dashscope.console.aliyun.com/) 获取 API Key。

### 4. 安装依赖

```bash
uv sync
```

### 5. 构建向量数据库（首次运行）

```bash
uv run python -m rag.vector_store
```

这会将 `data/` 目录下的文档（PDF/TXT）转为向量存入 ChromaDB。

### 6. 启动应用

```bash
uv run streamlit run app.py
```

浏览器访问 **http://localhost:8501** 即可使用。

## 🔧 配置说明

### 模型配置 (`config/rag.yml`)

```yaml
chat_model_name: qwen-max          # DashScope 对话模型
embedding_model_name: text-embedding-v4  # DashScope 嵌入模型
```

支持的模型：`qwen-max`、`qwen-plus`、`qwen-turbo` 等。

### 向量数据库配置 (`config/chroma_config.yml`)

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `k` | 检索返回文档数 | `3` |
| `chunk_size` | 文档分块大小 | `200` |
| `chunk_overlap` | 分块重叠大小 | `20` |
| `data_path` | 知识库文档目录 | `data` |

### 提示词 (`prompts/`)

| 文件 | 用途 |
|------|------|
| `main_prompt.txt` | 默认系统提示词 |
| `rag_summarize_prompt.txt` | RAG 总结提示词 |
| `report_prompt.txt` | 报告生成提示词（`fill_context_for_report` 工具调用后自动切换） |

## 🛠️ 可用工具

| 工具名称 | 功能 |
|----------|------|
| `rag_summarize` | 从向量数据库检索参考资料并总结 |
| `get_weather` | 获取指定城市天气信息 |
| `get_user_location` | 获取用户所在位置 |
| `get_user_id` | 获取用户 ID |
| `get_current_month` | 获取当前月份 |
| `fetch_external_data` | 获取外部数据（用户特征/消耗品等） |
| `fill_context_for_report` | 触发报告模式，自动切换提示词 |

## 📝 项目特性

- **ReAct 智能体**：思考 → 行动 → 观察循环
- **动态提示词切换**：调用特定工具后自动切换为报告提示词
- **工具执行监控**：记录每个工具的调用参数与返回结果
- **流式输出**：逐字显示 AI 回复
- **RAG 检索增强**：基于 ChromaDB 的知识库问答
- **MD5 去重**：文档入库前自动检测重复

## ⚠️ 安全提醒

- `.env` 文件包含敏感 API Key，已加入 `.gitignore`
- 请勿将真实的 API Key 提交到 Git 仓库
- 使用 `.env.example` 作为配置模板分享给他人
