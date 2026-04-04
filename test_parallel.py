#!/usr/bin/env python3
"""
测试 OmX Controller 并行执行功能
"""

import asyncio
import sys
sys.path.insert(0, 'src')

from omx_controller import OmXController, team, list_roles

async def test_parallel_execution():
    """测试并行执行"""
    print("🧪 开始测试并行执行...")
    
    controller = OmXController(
        max_parallel_agents=5,
        max_iterations=10,
        timeout_per_task=30
    )
    
    # 测试任务
    test_task = "分析这段代码的性能问题：\ndef slow_function():\n    result = 0\n    for i in range(1000000):\n        result += i\n    return result"
    
    # 测试角色
    test_roles = [
        "Code Reviewer",
        "Backend Architect", 
        "Security Engineer",
        "Senior Developer"
    ]
    
    print(f"📋 任务: {test_task[:50]}...")
    print(f"👥 角色: {', '.join(test_roles)}")
    
    # 执行并行任务
    print("🚀 开始并行执行...")
    result = await controller.execute_team_mode(
        task=test_task,
        roles=test_roles
    )
    
    # 输出结果
    print(f"\n📊 执行结果:")
    print(f"   模式: {result.mode}")
    print(f"   总耗时: {result.total_duration_ms}ms")
    print(f"   任务数: {len(result.results)}")
    
    success_count = sum(1 for r in result.results if r.success)
    print(f"   成功: {success_count}/{len(result.results)}")
    
    # 显示每个角色的结果
    print(f"\n📋 详细结果:")
    for i, task_result in enumerate(result.results, 1):
        status = "✅" if task_result.success else "❌"
        print(f"   {i}. {task_result.agent_role} {status}")
        if task_result.success:
            print(f"      耗时: {task_result.duration_ms}ms")
            print(f"      输出: {task_result.output[:50]}...")
        else:
            print(f"      错误: {task_result.error}")
    
    # 显示汇总输出
    print(f"\n📄 汇总输出:")
    print(result.final_output[:300] + "..." if len(result.final_output) > 300 else result.final_output)
    
    return result

async def test_api_functions():
    """测试 API 函数"""
    print("\n🧪 测试 API 函数...")
    
    # 测试 list_roles
    roles = list_roles()
    print(f"📋 可用角色 ({len(roles)} 个):")
    for i, role in enumerate(roles[:10], 1):
        print(f"   {i}. {role}")
    if len(roles) > 10:
        print(f"   ... 还有 {len(roles)-10} 个角色")
    
    # 测试 team 函数
    print("\n🧪 测试 team() 函数...")
    team_result = await team(
        task="优化数据库查询性能",
        roles=["Database Optimizer", "Backend Architect"]
    )
    print(f"   ✅ team() 函数执行成功")
    print(f"   结果数: {len(team_result.results)}")
    
    return True

async def main():
    """主测试函数"""
    print("=" * 60)
    print("OmX Controller 并行执行测试")
    print("=" * 60)
    
    try:
        # 测试并行执行
        await test_parallel_execution()
        
        # 测试 API 函数
        await test_api_functions()
        
        print("\n" + "=" * 60)
        print("✅ 所有测试通过！")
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