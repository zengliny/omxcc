# OpenClaw OmXCC Controller

> OmXCC (OmX Controller Enhanced) - 多代理协作工作流框架 v1.1

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-2026.4+-green.svg)](https://github.com/openclaw/openclaw)

## 🎯 简介

OmXCC Controller 是 OpenClaw 原生的多代理协作工作流框架 v1.1，从 omx_controller 1.0 升级而来：

- **$team 模式**: 多代理并行协作，交叉验证结果
- **$ralph 模式**: 持久执行循环，迭代直到成功
- **$plan 模式**: 计划制定 → 验证 → 执行
- **$ask 模式**: 深度需求澄清，多轮对话

## ✨ 特性 (v1.1)

### $team 模式 - 多代理并行
- 同时启动多个专业代理角色
- 交叉验证不同角色的输出
- 自动合并生成最优解决方案
- 支持 2-10 个代理并行

### $ralph 模式 - 持久迭代
- 循环执行直到达成目标
- 每次迭代后自动验证
- 失败自动回滚重试
- 最大次数保护防止无限循环

### $plan 模式 - 规划执行 (NEW)
- 先制定详细执行计划
- 用户确认后执行
- 支持 DAG 依赖编排
- 阶段性验证点

### $ask 模式 - 深度澄清 (NEW)
- 多轮对话澄清需求
- 自动生成需求文档
- 关键点确认机制
- 减少返工

### 新增模块

| 模块 | 说明 |
|------|------|
| `workflow_state.py` | 工作流状态持久化 |
| `monitoring.py` | 监控和告警 |
| `dag_workflow.py` | DAG 工作流编排 |

## 🚀 快速开始

### 安装

```bash
cd ~/.openclaw/workspace
git clone https://github.com/zengliny/omxcc.git
```

### 使用方式

```python
from omx_controller import team, ralph, plan, ask, list_roles

# $team 模式 - 多代理并行
result = await team(
    task="优化这段Python代码",
    roles=["Code Reviewer", "Backend Architect", "Security Engineer"]
)

# $ralph 模式 - 持久迭代
result = await ralph(
    task="修复这个Bug",
    max_iterations=5
)

# $plan 模式 - 规划执行 (NEW)
result = await plan(
    task="设计一个用户系统",
    roles=["Product Manager", "Backend Architect"]
)

# $ask 模式 - 深度澄清 (NEW)
result = await ask(
    task="帮我梳理一下需求",
    max_turns=5
)

# DAG 工作流 (NEW)
from dag_workflow import DAGWorkflowExecutor
executor = DAGWorkflowExecutor(controller)
executor.define_workflow("项目设计", "描述", stages=[
    {"id": "s1", "name": "需求", "roles": ["PM"], "task": "分析需求: {task}", "dependencies": []},
    {"id": "s2", "name": "架构", "roles": ["Architect"], "task": "设计架构", "dependencies": ["s1"]}
])
result = await executor.execute({"task": "用户系统"})
```

### 在 OpenClaw 中使用

```
@team [CodeReviewer,SecurityEngineer] 审查代码
@ralph 修复这个Bug
@plan 设计一个用户登录系统    # (NEW)
@ask 帮我梳理需求细节          # (NEW)
```

### 监控和状态

```python
from workflow_state import save_workflow_state, load_workflow_state, get_workflow_stats
from monitoring import track_workflow_start, track_workflow_end, get_stats

# 状态管理
save_workflow_state("wf-001", "plan", "设计系统", "completed")
stats = get_workflow_stats()

# 监控
track_workflow_start("wf-001", "team", "分析代码")
# ... 执行任务 ...
track_workflow_end("wf-001", "completed")
```

## 📁 项目结构

```
omxcc/
├── omx_controller.py     # 核心控制器 (team/ralph/plan/ask)
├── skill.py              # Skill 入口
├── workflow_state.py     # 状态持久化 (NEW)
├── monitoring.py         # 监控告警 (NEW)
├── dag_workflow.py       # DAG 编排 (NEW)
├── test_*.py             # 测试文件
├── SKILL.md              # Skill 定义
└── README.md             # 本文档
```

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📝 许可证

MIT License

---

**作者:** OpenClaw Team  
**版本:** 1.1.0  
**日期:** 2026-04-05