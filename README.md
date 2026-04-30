# MiMo-Agent-Orchestrator 🤖

> 基于 OpenClaw 的多模型 AI Agent 编排系统
>
> Multi-Model AI Agent Orchestration System powered by OpenClaw

[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## ✨ 项目简介

MiMo-Agent-Orchestrator 是一个**多 Agent 协作、多模型路由**的智能体编排框架。它通过 OpenClaw 作为统一调度层，协调多个专业 Agent（市场分析、风险评估、策略生成）协同工作，支持动态切换底层大模型（Claude / GPT / DeepSeek / MiniMax），实现成本优化与任务分流。

## 🎯 核心痛点

| 痛点 | 解决方案 |
|------|---------|
| 单一模型难以覆盖复杂场景 | 多模型动态路由，按任务类型选最优模型 |
| 量化研究依赖人工分析 | Agent 自动化：数据获取→信号分析→策略生成→回测验证 |
| 不同工具各自为政 | OpenClaw 统一调度层，跨工具协作 |
| API 成本不可控 | 模型分级策略：复杂任务用强模型，简单任务用轻量模型 |

## 🏗️ 架构设计

```
┌─────────────────────────────────────────────┐
│              OpenClaw 调度层                  │
│    (定时任务 / 心跳监测 / 跨工具协作)          │
└──────────┬──────────┬──────────┬─────────────┘
           │          │          │
   ┌───────▼──┐ ┌────▼─────┐ ┌▼──────────┐
   │ 市场分析  │ │ 风险评估  │ │ 策略生成   │
   │  Agent   │ │  Agent   │ │  Agent    │
   │ (GPT-4o) │ │(4o-mini) │ │(Claude)   │
   └─────┬────┘ └────┬─────┘ └─────┬─────┘
         │            │             │
         └────────────┼─────────────┘
                      │
              ┌───────▼────────┐
              │  LangGraph     │
              │  状态机编排     │
              └────────────────┘
```

## 🔧 技术栈

| 组件 | 技术 |
|------|------|
| Agent 编排 | **LangGraph** (状态机 + 条件分支) |
| LLM 调用 | **OpenRouter API** (多模型统一接入) |
| 数据源 | **yfinance**, **akshare** (A/美股实时行情) |
| 调度层 | **OpenClaw** (cron 定时 + 心跳监控) |
| 主力模型 | GPT-4o, GPT-4o-mini, Claude 3.5, DeepSeek V3 |

## 📦 安装

```bash
# 克隆项目
git clone https://github.com/<your-username>/MiMo-Agent-Orchestrator.git
cd MiMo-Agent-Orchestrator

# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# 或 .venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 填入你的 API Key
```

## ⚡ 快速开始

### 1. 单 Agent 分析示例

```bash
python -m src.agents.market_agent --symbol AAPL --days 30
```

### 2. 多 Agent 协作分析

```bash
python -m src.orchestrator --symbols "AAPL,TSLA,NVDA" --mode full
```

### 3. 启动定时监控服务

```bash
python run_service.py
```

## 🤖 Agent 说明

### MarketAnalysisAgent（市场分析 Agent）
- **职责**: 技术面/基本面综合分析，生成交易信号
- **默认模型**: GPT-4o（代码质量高、速度快）
- **能力**: K线形态识别、MACD/RSI/BOLL 指标计算、板块联动分析

### RiskAssessmentAgent（风险评估 Agent）
- **职责**: 计算仓位风险、最大回撤、VaR
- **默认模型**: GPT-4o-mini（轻量快速）
- **能力**: 波动率分析、相关性矩阵、止损止盈建议

### StrategyGenerationAgent（策略生成 Agent）
- **职责**: 整合多维度信号，输出可执行交易策略
- **默认模型**: Claude 3.5（思维链清晰、逻辑严谨）
- **能力**: 多信号融合、置信度评分、仓位管理建议

## 🔄 多模型路由策略

```
任务类型判断
  ├─ 代码生成 / 复杂推理 → GPT-4o 或 Claude Opus
  ├─ 快速数据分析        → GPT-4o-mini（成本低 10x）
  ├─ 中文内容理解        → DeepSeek V3（中文能力强）
  └─ 成本敏感批量任务    → Qwen / MiniMax-M2
```

通过模型路由策略，相比单一使用 GPT-4o，**综合成本降低约 40%**。

## 📊 项目成果

- ✅ 完成多 Agent 编排框架本地化部署
- ✅ 实现 A 股/美股实时行情数据采集与分析
- ✅ 配置 OpenRouter 多模型路由（4 个模型系列）
- ✅ 接入 OpenClaw 定时任务与心跳监测
- ✅ 日均处理约 50 万 Token，预计扩展至 500 万/天

## 🛠️ 开发工具链

| 工具 | 用途 |
|------|------|
| **OpenClaw** | 统一调度 & 定时任务 |
| **Claude Code** | 复杂架构设计与重构 |
| **Cursor** | 日常编码辅助 |
| **Codex (VS Code)** | IDE 内嵌代码解释 |
| **Aider** | Git 集成代码审查 |

## 📄 License

MIT License - 详见 [LICENSE](LICENSE) 文件。

## 🙏 致谢

- [OpenClaw](https://github.com/openclaw) - Agent 编排平台
- [LangChain/LangGraph](https://github.com/langchain-ai) - Agent 框架
- [OpenRouter](https://openrouter.ai) - 统一模型 API
- [小米 MiMo](https://100t.xiaomimimo.com) - 百万亿 Token 激励计划
