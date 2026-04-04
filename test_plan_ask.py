#!/usr/bin/env python3
"""
测试 OmXCC 1.1 新增的 $plan 和 $ask 模式
"""

import asyncio
import sys
sys.path.insert(0, '.')

from omx_controller import OmXController, plan, ask, list_roles


async def test_plan_mode():
    """测试 $plan 模式"""
    print("=" * 60)
    print("🧪 测试 $plan 模式 - 规划执行")
    print("=" * 60)
    
    controller = OmXController(max_parallel_agents=3)
    
    # 测试 plan 模式
    test_task = "设计一个用户登录系统"
    roles = ["Product Manager", "Backend Architect"]
    
    print(f"\n📋 任务: {test_task}")
    print(f"👥 角色: {', '.join(roles)}")
    print("\n🚀 开始执行...\n")
    
    result = await controller.execute_plan_mode(
        task=test_task,
        roles=roles
    )
    
    print(f"\n📊 执行结果:")
    print(f"   用户确认: {result.user_confirmed}")
    print(f"   阶段数: {len(result.stages)}")
    print(f"   执行结果: {result.execution_result is not None}")
    
    return result


async def test_ask_mode():
    """测试 $ask 模式"""
    print("\n" + "=" * 60)
    print("🧪 测试 $ask 模式 - 深度澄清")
    print("=" * 60)
    
    controller = OmXController(max_parallel_agents=3)
    
    # 测试 ask 模式
    test_task = "设计一个电商系统的用户模块"
    
    print(f"\n❓ 原始任务: {test_task}")
    print("\n🚀 开始澄清...\n")
    
    result = await controller.execute_ask_mode(
        task=test_task,
        max_turns=3
    )
    
    print(f"\n📊 澄清结果:")
    print(f"   成功: {result.success}")
    print(f"   提问数: {len(result.questions_asked)}")
    print(f"   关键点数: {len(result.key_points)}")
    print(f"   需求文档长度: {len(result.requirements_doc)} 字符")
    
    print(f"\n❓ 澄清的问题:")
    for i, q in enumerate(result.questions_asked, 1):
        print(f"   {i}. {q}")
    
    print(f"\n✅ 关键点:")
    for p in result.key_points:
        print(f"   • {p}")
    
    return result


async def test_api_functions():
    """测试便捷 API 函数"""
    print("\n" + "=" * 60)
    print("🧪 测试便捷 API 函数 (plan, ask)")
    print("=" * 60)
    
    # 测试 plan() 函数
    print("\n📋 测试 plan() 函数...")
    plan_result = await plan(
        task="优化数据库查询性能",
        roles=["Database Optimizer", "Backend Architect"]
    )
    print(f"   ✅ plan() 执行成功")
    print(f"   用户确认: {plan_result.user_confirmed}")
    
    # 测试 ask() 函数
    print("\n❓ 测试 ask() 函数...")
    ask_result = await ask(
        task="用户权限管理功能",
        max_turns=3
    )
    print(f"   ✅ ask() 执行成功")
    print(f"   关键点数: {len(ask_result.key_points)}")
    
    return True


async def main():
    """主测试函数"""
    print("=" * 60)
    print("OmXCC 1.1 新功能测试")
    print("=" * 60)
    
    try:
        # 测试 $plan 模式
        await test_plan_mode()
        
        # 测试 $ask 模式
        await test_ask_mode()
        
        # 测试 API 函数
        # await test_api_functions()  # 可选，取消注释运行
        
        print("\n" + "=" * 60)
        print("✅ $plan 和 $ask 模式测试通过!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)