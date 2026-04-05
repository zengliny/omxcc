# OmXCC - Multi-Agent Software Development Assistant

OmXCC (Omni-X Code Controller) 是一个多代理软件开发助手，支持团队协作、迭代优化和 DAG 工作流。

## 功能特性

| 模式 | 命令 | 说明 |
|------|------|------|
| **$plan** | @plan | 规划 → 确认 → 执行 |
| **$team** | @team | 多代理并行协作 |
| **$ralph** | @ralph | 迭代优化执行 |
| **$ask** | @ask | 深度需求澄清 |

## 快速开始

### 1. 环境配置

```bash
# 克隆项目
git clone https://github.com/zengliny/omxcc.git
cd omxcc

# 安装依赖
pip install requests aiofiles
```

### 2. 配置 LLM API

```bash
# 方式一：环境变量（推荐）
export OMX_API_KEY="your-api-key-here"
export OMX_API_URL="https://ark.cn-beijing.volces.com/api/coding/v3/chat/completions"
export OMX_MODEL="minimax-m2.5"

# 方式二：在代码中配置
controller = OmXController()
controller.api_key = "your-api-key"
controller.api_url = "your-api-url"
controller.default_model = "your-model"
```

### 3. 基本使用

```python
import asyncio
from omx_controller import OmXController, TaskNode

async def main():
    # 方式一：$plan 模式
    controller = OmXController(max_parallel_agents=5)
    result = await controller.execute_plan_mode(
        task="设计一个用户登录系统",
        roles=["Product Manager", "Backend Architect"]
    )
    print(result.output)
    
    # 方式二：$team 模式（并行）
    result = await controller.execute_team_mode(
        task="规划 omxcc 1.2 发展方向",
        roles=["PM", "Architect", "AI Engineer"]
    )
    
    # 方式三：DAG 工作流（依赖链）
    tasks = [
        TaskNode(id="pm", role="Product Manager", task="...", dependencies=[]),
        TaskNode(id="arch", role="Backend Architect", task="...", dependencies=["pm"]),
    ]
    result = await controller.execute_team_mode_with_dag(tasks)

asyncio.run(main())
```

## API 参考

### OmXController

```python
controller = OmXController(
    max_parallel_agents=5,   # 最大并行代理数
    max_iterations=10,        # 最大迭代次数
    timeout_per_task=300,     # 单任务超时（秒）
    max_retries=3             # 最大重试次数
)
```

### 主要方法

| 方法 | 说明 |
|------|------|
| `execute_plan_mode(task, roles)` | 执行规划模式 |
| `execute_team_mode(task, roles)` | 执行团队并行模式 |
| `execute_team_mode_with_dag(tasks)` | 执行 DAG 工作流 |
| `execute_ralph_mode(task, execute_fn, verify_fn)` | 执行迭代模式 |
| `execute_ask_mode(task, max_turns)` | 执行需求澄清模式 |

## 项目结构

```
omxcc/
├── omx_controller.py    # 核心控制器
├── skill.py             # 角色定义
├── dag_workflow.py      # DAG 工作流
├── workflow_state.py   # 状态管理
├── monitoring.py       # 监控告警
├── test_plan_ask.py    # 测试用例
└── README.md           # 说明文档
```

## 使用示例

### 团队协作规划

```python
# 多角色团队规划
roles = [
    "Product Manager",      # 产品规划
    "Backend Architect",    # 架构设计
    "AI Engineer",          # AI 能力
    "DevOps Automator",     # 自动化部署
    "Security Engineer"     # 安全设计
]
result = await controller.execute_team_mode(
    task="规划 omxcc 1.2 版本发展方向",
    roles=roles
)
```

### DAG 依赖执行

```python
tasks = [
    # PM 最先执行，无依赖
    TaskNode(id="pm", role="Product Manager", task=task, dependencies=[]),
    # 架构师依赖 PM
    TaskNode(id="arch", role="Backend Architect", task=task, dependencies=["pm"]),
    # AI 依赖架构
    TaskNode(id="ai", role="AI Engineer", task=task, dependencies=["arch"]),
    # DevOps 和 Security 依赖架构
    TaskNode(id="devops", role="DevOps Automator", task=task, dependencies=["arch"]),
    TaskNode(id="sec", role="Security Engineer", task=task, dependencies=["ai", "arch"]),
]
result = await controller.execute_team_mode_with_dag(tasks)
```

## 配置说明

### 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `OMX_API_KEY` | LLM API 密钥 | (必填) |
| `OMX_API_URL` | API 端点 URL | 火山引擎 |
| `OMX_MODEL` | 模型名称 | minimax-m2.5 |

### 支持的模型

- MiniMax M2.5
- Claude 3.5
- GPT-4
- 其他 OpenAI 兼容 API

---

**注意**：请勿将 API 密钥提交到版本控制系统。使用环境变量或配置文件管理敏感信息。