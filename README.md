# 🔮 Vibe-Radar (跨媒介审美图谱引擎)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18+-61DAFB.svg)](https://react.dev/)
[![Docker Support](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)

> **"不基于冷冰冰的协同过滤，只相信直击灵魂的跨媒介通感。"**

Vibe-Radar 是一个基于大模型（LLM）与图数据库的**开源跨媒介审美推荐引擎**。它通过提取游戏、电影、书籍背后的"情绪（Vibe）"、"机制"与"美学"标签，在本地构建高维度的知识图谱，并实时渲染出动态神经元网络，为你生成极具深度的心理侧写。

![Demo Screenshot](docs/demo-screenshot.png)

---

## ✨ 核心亮点 (Features)

- 🧠 **Zero-Shot 审美指纹提取**：告别传统大数据的标签堆砌。利用大模型的逻辑推理，精准捕捉《赛博朋克2077》与《1984》之间共享的"反叛内核"。
- 🕸️ **动态图谱可视化 (Force-Directed Graph)**：不再是干瘪的对话框。用户的每一次分析，都会在前端实时渲染为会呼吸的力导向神经元图谱。
- ⚡ **异步智能体工作流 (Async Agentic Workflow)**：彻底解决大模型长文本响应超时。采用 FastAPI `BackgroundTasks` 状态机轮询，支持高并发任务调度。
- 💾 **本地图谱沉淀 (Graph Persistence)**：内置图数据库（SQLite/KuzuDB），每一次用户查询都在为你的专属"赛博世界大脑"添砖加瓦。
- 🎯 **深度心理侧写 (Psycho-Profiling)**：基于雷达图的 6 维审美基因分析，生成"比你还懂你自己"的深度报告。
- 🔌 **多模型兼容**：支持 OpenAI、Anthropic Claude、Gemini 及任意 OpenAI 兼容中转站。

---

## 🛠️ 技术架构 (Architecture)

```text
User Input ──> [ FastAPI 异步状态机 ] 
                    │
                    ├──> Agent 1: 实体与 Vibe 提取 (LLM)
                    ├──> Agent 2: 多维心理侧写生成 (LLM)
                    └──> Agent 3: 跨界通感推荐 (LLM)
                    │
                    └─> 写入 GraphDB (数据沉淀)
                    │
Frontend <──轮询── [ 状态更新与 JSON 返回 ] ──> 实时渲染 Force Graph
```

### 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | React 18 + Vite + react-force-graph-2d + Framer Motion |
| 后端 | FastAPI + Pydantic + asyncio |
| LLM | OpenAI SDK / httpx 直连，支持多模型切换 |
| 数据库 | SQLite / KuzuDB (可配置) |
| 部署 | Docker Compose 一键启动 |

---

## 🚀 快速开始 (Quick Start)

### 方式一：Docker 一键部署（推荐）

```bash
# 克隆仓库
git clone https://github.com/yourusername/vibe-radar.git
cd vibe-radar

# 配置环境变量
cp .env.example .env
# 编辑 .env，填入你的 API Key

# 启动服务
docker-compose up -d

# 访问 http://localhost:5173
```

### 方式二：本地开发环境

#### 1. 环境要求

- Python 3.10+
- Node.js 18+
- 大模型 API Key（OpenAI / Claude / Gemini 或中转站）

#### 2. 安装依赖

```bash
# 后端依赖
cd backend
pip install -r requirements.txt

# 前端依赖
cd ../frontend
npm install
```

#### 3. 配置环境变量

```bash
# 项目根目录
cp .env.example .env
```

编辑 `.env` 文件：

```env
# OpenAI 兼容 API（支持中转站）
OPENAI_API_KEY=sk-your-key-here
OPENAI_BASE_URL=https://api.openai.com/v1

# Claude 中转站（可选）
ANTHROPIC_API_KEY=sk-your-key-here
ANTHROPIC_BASE_URL=https://your-proxy.com/claude/v1

# Gemini（可选）
GEMINI_API_KEY=your-key-here
GEMINI_BASE_URL=https://your-proxy.com/gemini

# 数据库配置
DATABASE_BACKEND=sqlite  # 可选: memory, sqlite, kuzu

# 开发端口
BACKEND_PORT=8001
FRONTEND_PORT=5173
```

#### 4. 启动服务

```bash
# 项目根目录
npm run dev
```

或分别启动：

```bash
# 终端 1 - 后端
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001

# 终端 2 - 前端
cd frontend
npm run dev
```

访问 http://localhost:5173 开始使用！

---

## ⚙️ 配置说明 (Configuration)

所有配置集中在 `backend/config.yaml`：

```yaml
# LLM 配置
llm:
  provider: "openai"  # openai | anthropic | gemini
  openai:
    model: "gpt-4o"
    base_url: "${OPENAI_BASE_URL}"
    temperature: 0.7
    max_tokens: 2048

# 数据库配置
database:
  backend: "sqlite"  # memory | sqlite | kuzu
  sqlite:
    path: "./data/vibe_radar.db"

# 领域配置（可自定义）
domain:
  name: "游戏审美图谱"
  entity_types: ["game", "mechanic", "emotion", "recommend"]
  media_categories: ["游戏", "电影", "音乐", "书籍", "动漫"]
```

---

## 📝 使用指南

### 基本使用

1. 在输入框描述你喜欢的游戏/电影/书籍
2. 点击"开始分析"，等待 3 个智能体完成工作
3. 查看动态生成的审美图谱和心理侧写
4. 获取跨媒介推荐

### API 接口

```bash
# 提交分析任务
curl -X POST http://localhost:8001/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"user_input": "我喜欢塞尔达传说和空洞骑士"}'

# 查询任务状态
curl http://localhost:8001/api/tasks/{task_id}

# 获取完整图谱
curl http://localhost:8001/api/tasks/graph/full
```

---

## 🐳 Docker 部署

```bash
# 构建镜像
docker-compose build

# 后台运行
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

---

## 🤝 贡献指南

欢迎提交 Issue 和 PR！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

---

## 📄 许可证

[MIT](LICENSE) © 2024 Vibe-Radar Contributors

---

## 🙏 致谢

- 工程架构灵感来自 [MiroFish](https://github.com/mirofish)
- 力导向图可视化基于 [react-force-graph](https://github.com/vasturiano/react-force-graph)
- 异步任务调度参考 FastAPI 最佳实践

---

> "在算法的尽头，是灵魂的共鸣。"
