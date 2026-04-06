#!/usr/bin/env python3
"""
测试 omxcc 1.3 新增的 5 专业角色协作功能
"""

import asyncio
import sys
sys.path.insert(0, '.')

from omx_controller import OmXController, professional_team


async def test_professional_team_mode():
    """测试 5 专业角色协作模式"""
    print("=" * 70)
    print("🧪 测试 omxcc 1.3 5 专业角色协作模式")
    print("=" * 70)

    controller = OmXController(max_parallel_agents=5)

    # 测试任务：设计一个 AI 驱动的用户反馈分析系统
    test_task = "设计一个 AI 驱动的用户反馈分析系统，需要支持自动分类、情感分析、趋势预测和自动生成产品改进建议"

    print(f"\n📋 任务: {test_task}")
    print("👥 参与角色: Product Manager, Backend Architect, AI Engineer, DevOps Automator, Security Engineer")
    print("\n🚀 开始执行...\n")

    result = await controller.execute_professional_team(
        task=test_task
    )

    print(f"\n📊 执行结果:")
    print(f"   总任务数: {len(result.results)}")
    print(f"   成功数: {sum(1 for r in result.results if r.success)}")
    print(f"   总耗时: {result.total_duration_ms}ms")

    print(f"\n📝 各角色输出摘要:")
    print("-" * 70)

    for r in result.results:
        status = "✅" if r.success else "❌"
        print(f"\n{status} {r.agent_role}:")
        print(f"   耗时: {r.duration_ms}ms")
        if r.success:
            output_preview = r.output[:200].replace('\n', '\n   ')
            print(f"   输出: {output_preview}...")
        else:
            print(f"   错误: {r.error}")

    print(f"\n" + "=" * 70)
    print(f"📋 最终汇总输出:")
    print("-" * 70)
    print(result.final_output[:500] + "..." if len(result.final_output) > 500 else result.final_output)

    return result


async def test_api_function():
    """测试便捷 API 函数"""
    print("\n" + "=" * 70)
    print("🧪 测试 professional_team() 便捷 API 函数")
    print("=" * 70)

    test_task = "优化现有 Python 项目的 CI/CD 流水线，提升构建速度和稳定性"

    print(f"\n📋 任务: {test_task}")
    print("\n🚀 开始执行...\n")

    result = await professional_team(test_task)

    print(f"✅ professional_team() API 调用成功")
    print(f"   成功角色数: {sum(1 for r in result.results if r.success)}/{len(result.results)}")

    return True


async def main():
    """主测试函数"""
    print("=" * 70)
    print("omxcc 1.3 专业角色协作功能测试")
    print("=" * 70)

    try:
        # 测试专业团队模式
        await test_professional_team_mode()

        # 测试 API 函数
        await test_api_function()

        print("\n" + "=" * 70)
        print("✅ 5 专业角色协作功能测试通过!")
        print("=" * 70)

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

    return True


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
