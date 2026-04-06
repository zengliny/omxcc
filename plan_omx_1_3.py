#!/usr/bin/env python3
"""
omxcc 1.3 规划示例 - 使用多代理团队规划版本升级
"""
import asyncio
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from omx_controller import OmXController, TaskNode


async def plan_omx_1_3():
    """使用 omxcc 规划 omxcc 1.3"""
    
    # 检查 API Key
    api_key = os.environ.get("OMX_API_KEY", "")
    if not api_key:
        print("❌ 请先设置环境变量: export OMX_API_KEY='your-api-key'")
        print("\n示例:")
        print("  export OMX_API_KEY='your-volcengine-key'")
        print("  python3 plan_omx_1_3.py")
        return
    
    controller = OmXController(max_parallel_agents=5)
    
    print("=" * 70)
    print("🚀 omxcc 1.3 规划启动")
    print("=" * 70)
    
    # ========== 方式一: $plan 模式 ==========
    print("\n📋 方式一: $plan 规划模式")
    print("-" * 40)
    
    result = await controller.execute_plan_mode(
        task="规划 omxcc 1.3 版本的功能升级方案",
        roles=["Product Manager", "Backend Architect", "AI Engineer"]
    )
    
    print(f"✅ 规划完成 - 确认状态: {result.user_confirmed}")
    if result.plan:
        # TeamResult 对象，转换为可读格式
        if hasattr(result.plan, 'final_output'):
            print(f"\n📝 规划摘要:\n{result.plan.final_output[:800]}")
        else:
            print(f"\n📝 规划对象类型: {type(result.plan)}")
    
    # ========== 方式二: DAG 工作流 ==========
    print("\n\n📋 方式二: DAG 团队协作")
    print("-" * 40)
    
    tasks = [
        # PM 分析需求
        TaskNode(
            id="pm", 
            role="Product Manager", 
            task="分析当前 omxcc 1.2 用户痛点，规划 1.3 核心功能优先级",
            dependencies=[]
        ),
        # 架构师设计
        TaskNode(
            id="arch", 
            role="Backend Architect", 
            task="基于 PM 规划，设计 omxcc 1.3 架构升级方案",
            dependencies=["pm"]
        ),
        # AI 工程师智能化功能
        TaskNode(
            id="ai", 
            role="AI Engineer", 
            task="规划 omxcc 1.3 智能化功能：代码理解、自动化测试、文档生成",
            dependencies=["arch"]
        ),
        # DevOps 自动化部署
        TaskNode(
            id="devops", 
            role="DevOps Automator", 
            task="设计 omxcc 1.3 自动化部署和监控升级方案",
            dependencies=["arch"]
        ),
        # 安全工程师
        TaskNode(
            id="sec", 
            role="Security Engineer", 
            task="评估 omxcc 1.3 安全需求，设计安全加固方案",
            dependencies=["ai", "arch"]
        ),
    ]
    
    result = await controller.execute_team_mode_with_dag(tasks)
    
    completed = len([r for r in result.results if r.success])
    print(f"✅ DAG 完成: {completed}/{len(result.results)}")
    
    print("\n" + "=" * 70)
    print("📝 各角色规划输出")
    print("=" * 70)
    
    for r in result.results:
        print(f"\n【{r.agent_role}】")
        print("-" * 40)
        output = r.output if r.output else "无输出"
        print(output[:600] + "..." if len(output) > 600 else output)


if __name__ == "__main__":
    print("💡 使用前请设置环境变量:")
    print("   export OMX_API_KEY='你的API Key'")
    print()
    asyncio.run(plan_omx_1_3())