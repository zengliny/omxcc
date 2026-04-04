"""
OpenClaw OmXCC Controller - Skill 入口 v1.1

提供 @team, @ralph, @plan, @ask 命令的 Skill 封装

触发词: omx, team, ralph, plan, ask, 多代理, 并行, 循环迭代, 规划, 澄清
"""

import asyncio
import json
import logging
import re
from typing import Optional

from omx_controller import (
    OmXController, get_controller, 
    TeamResult, TaskResult, 
    PlanResult, AskResult  # 新增
)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OmXCCSkill:
    """OmXCC Controller Skill - 多代理协作工作流 v1.1"""
    
    def __init__(self):
        self.controller = get_controller()
        self.name = "OmXCC Controller"
        self.trigger_words = [
            "omx", "team", "ralph", "plan", "ask",
            "多代理", "并行分析", "循环迭代", "规划", "澄清",
            "@team", "@ralph", "@plan", "@ask",
            "team模式", "ralph模式", "plan模式", "ask模式",
        ]
    
    async def handle(self, message: str, context: dict = None) -> str:
        """
        处理用户消息
        
        Args:
            message: 用户输入
            context: 上下文信息
        
        Returns:
            str: 处理结果
        """
        message = message.strip()
        
        # 解析命令类型
        if message.startswith("@team") or "team" in message.lower():
            return await self._handle_team(message)
        elif message.startswith("@ralph") or "ralph" in message.lower():
            return await self._handle_ralph(message)
        elif message.startswith("@plan") or "plan" in message.lower():
            return await self._handle_plan(message)
        elif message.startswith("@ask") or "ask" in message.lower():
            return await self._handle_ask(message)
        elif "角色列表" in message or "list roles" in message.lower():
            return self._handle_list_roles()
        else:
            return self._handle_help()
    
    async def _handle_team(self, message: str) -> str:
        """处理 @team 命令"""
        # 解析命令
        controller = get_controller()
        roles, task = controller.parse_team_command(message)
        
        if not roles:
            return "❌ 请指定代理角色，例如: @team [CodeReviewer,SecurityEngineer] 审查这段代码"
        
        if not task:
            return "❌ 请提供任务描述，例如: @team [CodeReviewer] 审查这段代码"
        
        logger.info(f"🔄 执行 $team 模式: roles={roles}, task={task[:30]}...")
        
        # 执行 team 模式
        result: TeamResult = await controller.execute_team_mode(task, roles)
        
        # 格式化输出
        output = f"""
🎯 **$team 模式 - 多代理并行分析**

**任务:** {task}

**参与角色 ({len(roles)}个):**
{chr(10).join([f"  • {r}" for r in roles])}

**分析结果:**
{result.final_output}

---
⏱️ 耗时: {result.total_duration_ms}ms
"""
        return output
    
    async def _handle_ralph(self, message: str) -> str:
        """处理 @ralph 命令"""
        controller = get_controller()
        task = controller.parse_ralph_command(message)
        
        if not task:
            return "❌ 请提供任务描述，例如: @ralph 修复这个Bug"
        
        logger.info(f"🔄 执行 $ralph 模式: task={task[:30]}...")
        
        # 执行 ralph 模式
        result: TaskResult = await controller.execute_ralph_mode(task)
        
        # 格式化输出
        output = f"""
🎯 **$ralph 模式 - 持久迭代执行**

**任务:** {task}

**执行结果:**
"""
        if result.success:
            output += f"✅ 成功! (迭代 {result.iteration} 次)\n\n{result.output}"
        else:
            output += f"❌ 失败: {result.error}"
        
        return output
    
    async def _handle_plan(self, message: str) -> str:
        """处理 @plan 命令 - 规划执行模式"""
        controller = get_controller()
        roles, task = controller.parse_team_command(message.replace("@plan", "@team"))
        
        if not task:
            return "❌ 请提供任务描述，例如: @plan 设计一个用户登录系统"
        
        logger.info(f"📋 执行 $plan 模式: task={task[:30]}...")
        
        # 执行 plan 模式
        roles = roles or ["Product Manager", "Backend Architect"]
        result: PlanResult = await controller.execute_plan_mode(task, roles)
        
        # 格式化输出
        output = f"""
🎯 **$plan 模式 - 规划执行**

**任务:** {task}

**参与角色 ({len(roles)}个):**
{chr(10).join([f"  • {r}" for r in roles])}

---

### 📋 需求分析
{result.plan.get('analysis', {}).final_output[:200] if result.plan else 'N/A'}...

### 🏗️ 架构设计
{result.plan.get('design', {}).final_output[:200] if result.plan else 'N/A'}...

### 📅 执行计划
{result.plan.get('plan', {}).final_output[:200] if result.plan else 'N/A'}...

---

**用户确认:** {'✅ 已确认' if result.user_confirmed else '❌ 待确认'}
**执行状态:** {'✅ 已执行' if result.execution_result else '⏳ 待执行'}
"""
        return output
    
    async def _handle_ask(self, message: str) -> str:
        """处理 @ask 命令 - 深度澄清模式"""
        controller = get_controller()
        task = message.replace("@ask", "").strip()
        
        if not task:
            return "❌ 请提供需要澄清的内容，例如: @ask 用户登录系统的需求细节"
        
        logger.info(f"❓ 执行 $ask 模式: task={task[:30]}...")
        
        # 执行 ask 模式
        result: AskResult = await controller.execute_ask_mode(task)
        
        # 格式化输出
        output = f"""
🎯 **$ask 模式 - 深度需求澄清**

**原始任务:** {task}

### 🤔 澄清的问题 ({len(result.questions_asked)}个)
{chr(10).join([f"{i}. {q}" for i, q in enumerate(result.questions_asked, 1)])}

### 💬 回答
{chr(10).join([f"{i}. {a}" for i, a in enumerate(result.answers_given, 1)])}

### ✅ 关键点确认 ({len(result.key_points)}个)
{chr(10).join([f"  • {p}" for p in result.key_points])}

---

**需求文档:**
{result.requirements_doc[:300]}...

---

💡 建议: 使用 @plan 制定详细执行计划
"""
        return output
    
    def _handle_list_roles(self) -> str:
        """处理角色列表请求"""
        controller = get_controller()
        roles = controller.get_available_roles()
        
        output = "📋 **可用代理角色列表**\n\n"
        
        # 按类别分组
        engineering = [r for r in roles if "Developer" in r or "Engineer" in r or "Architect" in r or "SRE" in r]
        marketing = [r for r in roles if "Specialist" in r or "Strategist" in r or "Hacker" in r or "Account" in r]
        
        output += "### 🔧 Engineering 角色\n"
        for role in engineering:
            output += f"  • {role}\n"
        
        output += "\n### 📈 Marketing 角色\n"
        for role in marketing:
            output += f"  • {role}\n"
        
        output += f"\n**共 {len(roles)} 个角色**\n"
        output += "使用方式: @team [Role1,Role2] 任务描述"
        
        return output
    
    def _handle_help(self) -> str:
        """处理帮助请求"""
        return """
🤖 **OmXCC Controller v1.1 - 多代理协作工作流**

**四种模式：**

### $team - 多代理并行
```
@team [CodeReviewer,SecurityEngineer] 审查这段代码
@team Backend Architect,DevOps 设计这个系统
```

### $ralph - 持久迭代
```
@ralph 修复这个Bug
@ralph 重构这个函数为async
```

### $plan - 规划执行 (NEW)
```
@plan 设计一个用户登录系统
@plan [ProductManager,Architect] 制定项目计划
```

### $ask - 深度澄清 (NEW)
```
@ask 用户登录系统的需求细节
@ask 这个功能的具体约束条件
```

### 其他命令
- `角色列表` - 查看所有可用角色
- `帮助` - 显示此帮助信息

**使用示例:**
```
@team [CodeReviewer,Backend Architect,SecurityEngineer] 审查这个Python项目

@ralph 修复这个编译错误，尝试最多5次

@plan 设计一个完整的电商系统架构

@ask 用户权限管理的具体需求
```
"""


# Skill 实例
_skill: Optional[OmXCCSkill] = None


def get_skill() -> OmXCCSkill:
    """获取 Skill 实例"""
    global _skill
    if _skill is None:
        _skill = OmXCCSkill()
    return _skill


async def handle_message(message: str, context: dict = None) -> str:
    """处理用户消息的入口函数"""
    skill = get_skill()
    return await skill.handle(message, context)


# === OpenClaw Skill 兼容接口 ===

SKILL_NAME = "omxcc-controller"
SKILL_VERSION = "1.1.0"
SKILL_DESCRIPTION = "OmXCC 多代理协作工作流 - $team + $ralph + $plan + $ask 模式"

TRIGGER_WORDS = [
    "omx", "team", "ralph", "plan", "ask",
    "多代理", "并行分析", "循环迭代", "规划", "澄清",
    "@team", "@ralph", "@plan", "@ask",
]

CAPABILITIES = {
    "team_mode": True,
    "ralph_mode": True,
    "plan_mode": True,    # 新增
    "ask_mode": True,     # 新增
    "max_parallel_agents": 10,
    "max_iterations": 10,
    "roles_count": 15,
}


if __name__ == "__main__":
    # 测试
    import sys
    
    async def test():
        skill = get_skill()
        
        # 测试帮助
        print("=== 测试帮助 ===")
        print(await skill.handle("帮助"))
        
        # 测试角色列表
        print("\n=== 测试角色列表 ===")
        print(await skill.handle("角色列表"))
        
        # 测试 team
        print("\n=== 测试 team ===")
        print(await skill.handle("@team [CodeReviewer,SecurityEngineer] 审查这段代码"))
        
        # 测试 ralph
        print("\n=== 测试 ralph ===")
        print(await skill.handle("@ralph 修复这个Bug"))
        
        # 测试 plan
        print("\n=== 测试 plan ===")
        print(await skill.handle("@plan 设计一个用户登录系统"))
        
        # 测试 ask
        print("\n=== 测试 ask ===")
        print(await skill.handle("@ask 用户权限管理的具体需求"))
    
    asyncio.run(test())