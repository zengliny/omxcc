# OpenClaw OmXCC Controller

> OmXCC (OmX Controller Enhanced) - 多代理协作工作流框架 v1.1

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-2026.4+-green.svg)](https://github.com/openclaw/openclaw)

## 🎯 简介

OmXCC Controller 是 OpenClaw 原生的多代理协作工作流框架，从 omx_controller 1.0 升级而来：

- **$team 模式**: 多代理并行协作，交叉验证结果
- **$ralph 模式**: 持久执行循环，迭代直到成功
- **$plan 模式 (NEW)**: 计划制定 → 验证 → 执行
- **$ask 模式 (NEW)**: 深度需求澄清，多轮对话

## ✨ 特性 (v1.1 新增)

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

### $plan 模式 (NEW) - 规划执行
- 先制定详细执行计划
- 用户确认后执行
- 支持 DAG 依赖编排
- 阶段性验证点

### $ask 模式 (NEW) - 深度澄清
- 多轮对话澄清需求
- 自动生成需求文档
- 关键点确认机制
- 减少返工

### 角色池
- 内置 15+ 专业角色
- 兼容 agency-agents 56个角色库
- 快速调用，灵活配置

## 🚀 快速开始

### 使用方式

```python
from omx_controller import team, ralph, plan, ask, list_roles

# 列出所有可用角色
roles = list_roles()
print(roles)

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
```

### 在 OpenClaw 中使用

```
用户: @team [CodeReviewer,SecurityEngineer] 审查这段代码
→ 自动分配给2个角色并行分析
→ 合并结果 → 输出完整报告

用户: @ralph 修复这个Bug
→ 自动迭代修复 → 验证 → 失败继续 → 成功输出

用户: @plan 设计一个用户登录系统
→ 先输出执行计划 → 用户确认 → 自动执行

用户: @ask 帮我梳理一下需求
→ 多轮对话澄清 → 生成需求文档
```

## 📖 文档

- [SKILL.md](./SKILL.md) - Skill 完整说明
- [API 文档](./omx_controller.py) - Python API
- [升级说明](./UPGRADE.md) - 从 1.0 升级指南

## 🏗️ 架构

```
┌─────────────────────────────────────┐
│  OmXCC Controller v1.1 (Skill)      │
└──────────────┬──────────────────────┘
               │
    ┌──────────┼──────────┐
    ▼          ▼          ▼
$team      $ralph      $plan
(并行)     (迭代)      (规划)
    │          │          │
    └──────────┼──────────┘
               ▼
┌─────────────────────────────────────┐
│  agency-agents 角色池 (56+ 角色)    │
└─────────────────────────────────────┘
```

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📝 许可证

MIT License

---

**作者:** OpenClaw Team  
**版本:** 1.1.0  
**日期:** 2026-04-05  
**基于:** omx_controller v1.0.0