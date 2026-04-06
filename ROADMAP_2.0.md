# omxcc 2.x 发展规划

## 当前版本状况

### omxcc 1.2 已实现
- ✅ 多代理并行协作（$team 模式）
- ✅ DAG 工作流编排
- ✅ 状态管理和监控
- ✅ 真实 LLM 接入
- ✅ 错误处理和熔断机制

### omxcc 1.3 规划中
- 🔄 功能升级方案规划
- 🔄 5个专业角色协作（PM, 架构师, AI, DevOps, 安全）

---

## omxcc 2.0 核心愿景

**定位：企业级 AI 软件开发工作流引擎**

### 主要目标

1. **可视化交互** - 从命令行升级到 Web UI
2. **插件生态** - 支持自定义扩展和集成
3. **多模型支持** - 火山引擎、OpenAI、Claude、本地模型
4. **企业功能** - 权限管理、审计日志、团队协作

---

## 2.0 功能路线图

### Phase 1: 可视化界面（优先级：高）

**目标：** 提供 Web 界面，替代命令行操作

**功能：**
- [ ] 工作流可视化编辑器（拖拽式 DAG 编辑）
- [ ] 实时任务监控面板（进度、日志、性能指标）
- [ ] 角色配置界面（创建/编辑自定义角色）
- [ ] 历史记录查看（可追溯、可对比）

**技术栈：**
- Frontend: React + TypeScript + TailwindCSS
- Backend: FastAPI（Python）
- Visualization: ReactFlow / D3.js
- Real-time: WebSocket / Server-Sent Events

### Phase 2: 插件系统（优先级：高）

**目标：** 支持第三方扩展和自定义插件

**功能：**
- [ ] 插件管理器（安装、启用、禁用、卸载）
- [ ] Hook 系统（before_task, after_task, on_error）
- [ ] 自定义 LLM 提供商插件
- [ ] 任务结果处理器插件
- [ ] 插件市场（可选，官方插件库）

**技术设计：**
```python
class PluginBase:
    def on_init(self, controller):
        pass
    
    def before_task(self, task):
        pass
    
    def after_task(self, task, result):
        pass
    
    def on_error(self, task, error):
        pass

# LLM 提供商插件
class LLMProviderBase:
    async def chat(self, messages, **kwargs):
        pass
    
    def get_models(self):
        pass
```

### Phase 3: 多模型支持（优先级：中）

**目标：** 支持切换不同的 LLM 提供商

**功能：**
- [ ] 火山引擎（已支持，增强稳定性）
- [ ] OpenAI API
- [ ] Anthropic Claude
- [ ] 本地模型（Ollama, vLLM）
- [ ] 模型路由策略（负载均衡、成本优化、按任务类型）

**配置示例：**
```yaml
model_providers:
  - name: volcengine
    type: volcengine
    api_key: ${VOLCENGINE_API_KEY}
    models:
      - minimax-m2.5
      - volc-gpt4
  
  - name: openai
    type: openai
    api_key: ${OPENAI_API_KEY}
    models:
      - gpt-4
      - gpt-3.5-turbo
  
  - name: claude
    type: anthropic
    api_key: ${ANTHROPIC_API_KEY}
    models:
      - claude-3-opus
      - claude-3-sonnet

routing_strategy: cost_optimized  # cost_optimized | quality_first | load_balance
```

### Phase 4: 企业功能（优先级：中）

**目标：** 面向团队协作和企业管理

**功能：**
- [ ] 用户认证和权限管理（RBAC）
- [ ] 团队工作空间（隔离、共享）
- [ ] 审计日志（谁在什么时候做了什么）
- [ ] 版本控制（工作流版本、回滚）
- [ ] Webhook 支持（任务完成通知、集成 CI/CD）

**权限模型：**
```yaml
roles:
  admin:
    - all
  developer:
    - create_workflow
    - execute_workflow
    - view_own_workflows
  
  reviewer:
    - view_all_workflows
    - approve_workflow
  
  viewer:
    - view_shared_workflows
```

### Phase 5: 高级特性（优先级：低）

**目标：** 提升工作流的智能化和自动化

**功能：**
- [ ] 智能任务分解（AI 自动生成 DAG）
- [ ] 自适应重试策略（根据错误类型调整）
- [ ] 成本追踪和优化建议
- [ ] A/B 测试支持（对比不同模型的效果）
- [ ] 模板市场（预置行业最佳实践）

---

## 技术架构升级

### 当前架构（1.2）
```
CLI → OmXController → LLM API
  ↓         ↓
DAG     Monitoring
```

### 目标架构（2.0）
```
┌─────────────────────────────────────────┐
│           Web UI (React)            │
│  - 工作流编辑器                    │
│  - 实时监控                       │
└─────────────────────────────────────────┘
              ↕ WebSocket
┌─────────────────────────────────────────┐
│         API Server (FastAPI)         │
│  - 工作流 CRUD                   │
│  - 实时任务执行                   │
│  - 插件管理                       │
└─────────────────────────────────────────┘
              ↕
┌─────────────────────────────────────────┐
│      OmXController Core             │
│  - DAG 调度（增强）                │
│  - 插件系统                        │
│  - 多模型路由                      │
└─────────────────────────────────────────┘
  ↕              ↕              ↕
Plugin1      LLM Router      Monitoring
```

---

## 开发里程碑

| 里程碑 | 预计时间 | 主要交付 |
|--------|----------|----------|
| M1: Web UI MVP | 2周 | 基础界面、任务监控 |
| M2: 插件系统 | 3周 | 插件框架、示例插件 |
| M3: 多模型支持 | 2周 | OpenAI、Claude、本地模型 |
| M4: 企业功能 | 3周 | 权限、审计、协作 |
| M5: 高级特性 | 4周 | 智能分解、成本优化 |

**总计：** ~14 周（3.5 个月）

---

## 兼容性策略

### 升级路径
1. **1.2 → 2.0 迁移工具**
   - 导出现有工作流配置
   - 转换为新格式
   - 验证和测试

2. **向后兼容**
   - 保留 CLI 接口（通过 API 调用）
   - 支持旧版工作流文件

3. **渐进式升级**
   - 允许 1.2 和 2.0 共存
   - 提供逐步迁移指南

---

## 技术债务清理

### 1.2 需要改进的地方
- [ ] API 超时和重试机制不稳定
- [ ] 错误处理不够精细
- [ ] 缺少详细的性能监控
- [ ] 测试覆盖率低

### 2.0 改进计划
- [ ] 完善单元测试（覆盖率 >80%）
- [ ] 添加集成测试
- [ ] 性能基准测试
- [ ] 文档自动生成

---

## 开源和社区

### 发布计划
- **Phase 1:** 发布到 GitHub（MIT License）
- **Phase 2:** 发布到 PyPI
- **Phase 3:** 创建官方文档网站
- **Phase 4:** 建立社区贡献指南

### 贡献类型
- 插件开发
- Bug 修复
- 文档改进
- 示例和教程
- 国际化（i18n）

---

## 风险和挑战

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| LLM 成本过高 | 高 | 多模型对比、成本优化 |
| 复杂度管理 | 中 | 渐进式开发、清晰文档 |
| 依赖更新维护 | 中 | 锁定版本、定期升级 |
| 社区活跃度 | 低 | 早期核心贡献者激励 |

---

## 下一步行动

### 立即执行（本周）
1. ✅ 优化 API 超时问题（已完成）
2. ✅ 修复代码 bug（已完成）
3. [ ] 创建 2.0 分支
4. [ ] 设计 Web UI 原型（Figma/Mockup）
5. [ ] 设计插件系统架构

### 短期（2-4 周）
1. [ ] 实现 FastAPI 后端基础
2. [ ] 实现 WebSocket 实时通信
3. [ ] 开发插件系统核心
4. [ ] 实现 OpenAI 提供商

### 中期（1-3 个月）
1. [ ] 完成 Web React UI
2. [ ] 实现多模型路由
3. [ ] 开发企业功能（权限、审计）
4. [ ] 编写完整的测试套件

---

**文档创建时间：** 2026-04-05
**创建者：** OpenClaw Team
**状态：** 规划阶段
