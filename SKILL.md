---
name: omxcc-controller
description: >
  OmXCC (OmX Controller Enhanced) 多代理协作工作流框架 v1.1。
  支持 $team 多代理并行、$ralph 持久迭代、$plan 规划执行、$ask 深度澄清四种模式。
  当用户要求使用多个代理角色分析问题、并行执行任务、循环迭代、制定执行计划、或需要多轮需求澄清时使用此 Skill。
  Triggers: "@team", "@ralph", "@plan", "@ask", "omx", "多代理", "并行分析", "循环迭代", "规划", "澄清".
metadata:
  openclaw:
    homepage: https://github.com/zengliny/omxcc
    version: "1.1.0"
---

# OmXCC Controller Skill v1.1

## 功能说明

这个 Skill 提供四种核心工作流模式：

### 1. $team 模式 - 多代理并行协作
当用户需要多个专业代理角色同时分析同一个问题时使用。

**触发词：**
- "@team [角色1,角色2] 任务描述"
- "使用 team 模式"
- "多代理分析"

**可用角色：**
- Frontend Developer
- Backend Architect
- AI Engineer
- Code Reviewer
- Security Engineer
- DevOps Automator
- Database Optimizer
- Mobile App Builder
- Growth Hacker
- Xiaohongshu Specialist
- Douyin Strategist
- WeChat Official Account
- Senior Developer
- Technical Writer
- SRE

**使用示例：**
```
用户: @team [CodeReviewer,SecurityEngineer] 审查这段代码
→ 你应该：调用子代理系统，分别以 Code Reviewer 和 Security Engineer 角色分析，然后合并结果

用户: 用 team 模式，让 Backend Architect 和 DevOps 设计这个系统
→ 你应该：并行调用两个代理角色，然后总结结果
```

### 2. $ralph 模式 - 持久迭代执行
当用户需要循环尝试直到成功时使用（如修复 Bug、反复优化等）。

**触发词：**
- "@ralph 任务描述"
- "使用 ralph 模式"
- "循环迭代直到成功"

**使用示例：**
```
用户: @ralph 修复这个Bug
→ 你应该：尝试修复 → 验证 → 如果失败重试，最多 10 次

用户: 用 ralph 模式重构这个函数
→ 你应该：迭代重构，每次迭代后验证改进
```

### 3. $plan 模式 - 规划执行 (v1.1 新增)
当用户需要先制定执行计划，用户确认后再执行时使用。

**触发词：**
- "@plan 任务描述"
- "使用 plan 模式"
- "制定执行计划"

**工作流程：**
1. 📋 需求分析
2. 🏗️ 架构/方案设计
3. 📅 详细执行计划
4. ✅ 用户确认
5. 🚀 执行计划

**使用示例：**
```
用户: @plan 设计一个用户登录系统
→ 你应该：先制定详细计划，输出计划大纲，等待用户确认后执行

用户: @plan [ProductManager,BackendArchitect] 制定项目计划
→ 你应该：多角色协作制定计划，输出完整方案
```

### 4. $ask 模式 - 深度需求澄清 (v1.1 新增)
当用户需要多轮对话澄清需求、生成需求文档时使用。

**触发词：**
- "@ask 需求澄清"
- "使用 ask 模式"
- "帮我梳理需求"

**工作流程：**
1. 🤔 追问需求细节
2. 📝 生成需求文档
3. ✅ 关键点确认
4. 🔄 减少返工

**使用示例：**
```
用户: @ask 用户登录系统的需求细节
→ 你应该：多轮提问澄清，生成需求文档草稿

用户: @ask 这个功能的具体约束条件
→ 你应该：询问约束、性能要求、边界情况等
```

## Skill 实现代码

这个 Skill 的 Python 代码位于：`/home/ly/.openclaw/workspace/omxcc/`

主要文件：
- `omx_controller.py` - 核心控制器
- `skill.py` - Skill 入口 (v1.1)

## 命令对比

| 命令 | 模式 | 用途 | 等待确认 |
|------|------|------|----------|
| @team | 并行 | 多专家同时分析 | 否 |
| @ralph | 迭代 | 循环执行直到成功 | 否 |
| @plan | 规划 | 计划→验证→执行 | 是 |
| @ask | 澄清 | 多轮对话需求 | 可选 |

## 注意事项

- $team 模式：使用 `sessions_spawn` 或 `subagents` 工具创建并行子代理
- $ralph 模式：使用循环结构，每次迭代后验证结果
- $plan 模式：必须等待用户确认后再执行后续步骤
- $ask 模式：保持对话直到需求清晰，生成文档
- 所有角色都有默认的专业指令，可以根据任务调整