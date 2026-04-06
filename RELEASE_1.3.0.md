# omxcc 1.3.0 版本发布说明

## 🎉 版本亮点
omxcc 1.3.0 是一个重要的功能升级版本，新增了 5 个专业角色协作模式，并优化了 API 稳定性和错误处理机制。

## 🚀 新功能

### 1. 5 专业角色协作模式 (⭐ 核心功能)
新增 `execute_professional_team()` 方法，支持 5 个专业角色自动协作完成复杂任务：
- 📋 **Product Manager** (产品经理) - 需求分析、产品规划
- 🏗️ **Backend Architect** (架构师) - 系统设计、架构选型
- 🤖 **AI Engineer** (AI 工程师) - 智能功能设计、算法实现
- 🚀 **DevOps Automator** (DevOps 工程师) - 部署运维、CI/CD 优化
- 🔒 **Security Engineer** (安全工程师) - 安全审计、风险评估

### 2. API 稳定性优化
- ⏱️ API 超时时间从 60 秒增加到 120 秒
- 🔄 改进指数退避重试机制，支持最多 3 次重试
- 🛡️ 新增备用 API 支持，主 API 失败时自动切换
- 📊 更精细的错误类型处理和日志记录

### 3. 新增便捷 API
新增 `execute_single_task()` 方法，支持单个角色任务快速执行

## 🔧 功能使用示例

### 5 专业角色协作
```python
from omx_controller import professional_team

# 只需一行代码，自动调用 5 个专业角色协作
result = await professional_team("设计一个 AI 驱动的用户反馈分析系统")
print(result.final_output)
```

### 单个角色任务执行
```python
from omx_controller import OmXController

controller = OmXController()
result = await controller.execute_single_task(
    role="Backend Architect",
    task="设计微服务架构的用户登录系统"
)
print(result.output)
```

## ✅ 兼容性
- 完全向后兼容 1.2 版本的所有 API
- 原有功能不受影响，可以平滑升级

## 📝 升级说明
1. 替换 `omx_controller.py` 文件
2. 环境变量配置保持不变
3. 可选：配置备用 API 密钥

## 🎯 下一步计划
- 2.0 版本将推出 Web UI 可视化界面
- 插件生态系统
- 多模型支持（OpenAI、Claude、本地模型）
- 企业级权限和审计功能

---
**发布日期：2026-04-06**
**版本状态：正式发布**
