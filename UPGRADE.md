# OmXCC 1.1 升级指南

## 从 omx_controller 1.0 升级到 OmXCC 1.1

### 版本信息

| 项目 | 旧版本 | 新版本 |
|------|--------|--------|
| 项目名 | openclaw-omx | omxcc |
| 版本 | 1.0.0 | 1.1.0 |
| 位置 | ~/workspace/openclaw-omx | ~/workspace/omxcc |

### 新增功能

#### 1. $plan 模式 - 规划执行
```python
# 旧版本 (1.0)
# 无此功能

# 新版本 (1.1)
@plan 设计一个用户登录系统
# 或
result = await plan(task="设计用户系统", roles=["PM", "Architect"])
```

#### 2. $ask 模式 - 深度澄清
```python
# 旧版本 (1.0)
# 无此功能

# 新版本 (1.1)
@ask 帮我梳理需求细节
# 或
result = await ask(task="需求澄清", max_turns=5)
```

### 命令变化

| 命令 | 1.0 | 1.1 |
|------|-----|-----|
| @team | ✅ | ✅ |
| @ralph | ✅ | ✅ |
| @plan | ❌ | ✅ |
| @ask | ❌ | ✅ |

### 兼容说明

- 1.0 版本保持不变，位于 `openclaw-omx/`
- 1.1 版本位于 `omxcc/`，完全独立
- 两者可以同时运行，互不影响

### 目录结构

```
~/workspace/
├── openclaw-omx/    # 原始版本 1.0.0
│   ├── omx_controller.py
│   ├── skill.py
│   └── ...
│
└── omxcc/           # 新版本 1.1.0
    ├── omx_controller.py  # 添加 $plan, $ask
    ├── skill.py           # 新命令支持
    ├── SKILL.md           # 更新文档
    └── README.md          # 1.1 说明
```

### 后续计划

- [ ] 实现完整的 $plan 模式（用户确认流程）
- [ ] 实现完整的 $ask 模式（多轮对话）
- [ ] 添加 DAG 编排支持
- [ ] 添加可视化工作流状态
- [ ] 添加监控和告警

---

**更新日期:** 2026-04-05
**作者:** OpenClaw Team