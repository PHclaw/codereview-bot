# CodeReview Bot 🤖

> AI-Powered GitHub PR Review — 自动代码审查，捕获漏洞、坏味道、性能问题

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-green.svg)](https://fastapi.tiangolo.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 功能特性

- 🔍 **安全扫描** — OWASP Top 10 漏洞检测（SQL注入、XSS、硬编码密钥、不安全反序列化等）
- 🧹 **代码坏味道** — 未使用变量、过长函数、深层嵌套、重复代码等
- ⚡ **性能分析** — N+1 查询、循环内数据库操作、同步阻塞等
- 🧠 **LLM 智能审查** — GPT-4 / Claude / 本地模型生成人类友好的审查意见
- 📊 **评分体系** — PR 健康度评分 (0-100)，一目了然
- 🪝 **GitHub Webhook** — PR 打开/更新自动触发审查，评论审查结果
- 📈 **Dashboard** — 查看所有 PR 审查历史和趋势
- 🔧 **自定义规则** — 通过 YAML 配置规则集，支持按语言/项目启用

## 工作原理

```
开发者 Push/PR
       ↓
GitHub Webhook 触发
       ↓
提取代码变更 (diff + patch)
       ↓
静态分析引擎扫描
       ↓
LLM 生成审查意见
       ↓
评分 + 分类 + 摘要
       ↓
评论到 GitHub PR
       ↓
记录到 Dashboard
```

## 支持语言

Python | JavaScript | TypeScript | Go | Rust | Java | Ruby | PHP | C/C++

## 快速开始

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 配置

```bash
cp backend/.env.example backend/.env
# 编辑 .env 填写你的 GitHub Token 和 LLM API Key
```

### 3. 启动服务

```bash
双击 start.bat
# 或手动:
cd backend
uvicorn main:app --reload --port 8000
```

### 4. 配置 GitHub Webhook

1. GitHub 仓库 → Settings → Webhooks → Add webhook
2. Payload URL: `http://你的IP:8000/webhook/github`
3. Content: `application/json`
4. Secret: 与 `.env` 中的 `GITHUB_WEBHOOK_SECRET` 一致
5. Events: **Pull requests**

---

## 项目结构

```
codereview-bot/
├── backend/
│   ├── main.py              # FastAPI 入口 + Dashboard API
│   ├── config.py            # 配置管理
│   ├── review.py            # 审查引擎核心
│   ├── analyzers/           # 各语言静态分析器
│   │   ├── base.py
│   │   ├── python_analyzer.py
│   │   ├── js_analyzer.py
│   │   └── go_analyzer.py
│   ├── llm/                 # LLM 接口封装
│   │   ├── base.py
│   │   ├── openai_llm.py
│   │   └── anthropic_llm.py
│   ├── github_webhook.py    # GitHub Webhook 处理器
│   ├── db.py                # SQLite 数据库
│   └── requirements.txt
├── frontend/
│   ├── index.html           # Dashboard 单页应用
│   ├── app.js
│   └── styles.css
├── docker-compose.yml
├── Dockerfile
├── .gitignore
└── start.bat
```

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/webhook/github` | GitHub Webhook 入口 |
| GET | `/api/reviews` | 审查历史列表 |
| GET | `/api/reviews/{id}` | 单条审查详情 |
| GET | `/api/stats` | Dashboard 统计数据 |
| POST | `/api/review/manual` | 手动触发审查 |
| GET | `/api/health` | 健康检查 |

## 部署

```bash
docker-compose up -d
```

## 商业化方向

- ☁️ **SaaS 版本** — 无需自托管，按仓库数计费
- 🔌 **IDE 插件** — VS Code / JetBrains 插件，实时审查
- 📊 **质量报告** — 团队代码质量趋势分析

**License:** MIT | **Author:** PHclaw
