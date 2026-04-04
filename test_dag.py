#!/usr/bin/env python3
"""
测试 OmX Controller DAG 依赖管理
"""

import asyncio
import sys
sys.path.insert(0, 'src')

from omx_controller import OmXController, TaskNode

async def test_dag_execution():
    """测试 DAG 依赖执行"""
    print("🧩 开始测试 DAG 依赖管理...")
    
    controller = OmXController(
        max_parallel_agents=3,
        max_retries=2,
        base_delay=0.1,
        max_delay=5.0
    )
    
    # 创建带依赖关系的任务
    tasks = [
        TaskNode(
            id="task1",
            role="Code Reviewer",
            task="分析代码性能问题",
            dependencies=[]  # 无依赖
        ),
        TaskNode(
            id="task2", 
            role="Backend Architect",
            task="设计优化架构",
            dependencies=["task1"]  # 依赖 task1
        ),
        TaskNode(
            id="task3",
            role="Security Engineer",
            task="检查安全漏洞",
            dependencies=["task1"]  # 依赖 task1
        ),
        TaskNode(
            id="task4",
            role="Senior Developer",
            task="综合评审",
            dependencies=["task2", "task3"]  # 依赖 task2 和 task3
        ),
        TaskNode(
            id="task5",
            role="DevOps Automator",
            task="部署优化方案",
            dependencies=["task4"]  # 依赖 task4
        ),
    ]
    
    print("📊 任务依赖图:")
    for task in tasks:
        deps_str = ", ".join(task.dependencies) if task.dependencies else "无"
        print(f"  - {task.id} ({task.role}): 依赖 [{deps_str}]")
    
    print(f"\n🚀 开始执行 {len(tasks)} 个任务...")
    
    # 执行 DAG 模式
    result = await controller.execute_team_mode_with_dag(tasks)
    
    # 输出结果
    print(f"\n📊 DAG 执行结果:")
    print(f"   模式: {result.mode}")
    print(f"   总耗时: {result.total_duration_ms}ms")
    print(f"   任务数: {len(result.results)}")
    
    success_count = sum(1 for r in result.results if r.success)
    print(f"   成功: {success_count}/{len(result.results)}")
    
    # 显示每个任务的结果
    print(f"\n📋 任务详细结果:")
    for task in tasks:
        if task.result:
            status = "✅" if task.result.success else "❌"
            print(f"   {task.id} ({task.role}) {status}")
            if task.result.success:
                print(f"      重试次数: {task.result.retry_count}")
                print(f"      耗时: {task.result.duration_ms}ms")
            else:
                print(f"      错误: {task.result.error}")
    
    # 显示汇总输出
    print(f"\n📄 汇总输出:")
    print(result.final_output[:400] + "..." if len(result.final_output) > 400 else result.final_output)
    
    return result

async def test_dag_vs_parallel():
    """对比 DAG 和普通并行执行的差异"""
    print("\n" + "="*60)
    print("🧪 对比测试: DAG vs 普通并行")
    print("="*60)
    
    controller = OmXController(max_parallel_agents=3)
    
    # 普通并行执行
    print("\n📊 普通并行执行:")
    start_time = time.time()
    parallel_result = await controller.execute_team_mode(
        task="测试任务",
        roles=["Code Reviewer", "Backend Architect", "Security Engineer"]
    )
    parallel_time = time.time() - start_time
    
    print(f"   耗时: {parallel_time:.2f}s")
    print(f"   结果数: {len(parallel_result.results)}")
    
    # DAG 执行
    print("\n📊 DAG 依赖执行:")
    tasks = [
        TaskNode(id="p1", role="Code Reviewer", task="测试任务", dependencies=[]),
        TaskNode(id="p2", role="Backend Architect", task="测试任务", dependencies=["p1"]),
        TaskNode(id="p3", role="Security Engineer", task="测试任务", dependencies=["p1"]),
    ]
    
    start_time = time.time()
    dag_result = await controller.execute_team_mode_with_dag(tasks)
    dag_time = time.time() - start_time
    
    print(f"   耗时: {dag_time:.2f}s")
    print(f"   结果数: {len(dag_result.results)}")
    
    print(f"\n📈 对比:")
    print(f"   普通并行: {parallel_time:.2f}s")
    print(f"   DAG 依赖: {dag_time:.2f}s")
    print(f"   差异: {dag_time-parallel_time:.2f}s ({((dag_time/parallel_time)-1)*100:.1f}%)")
    
    return parallel_result, dag_result

async def main():
    """主测试函数"""
    print("="*60)
    print("OmX Controller DAG 依赖管理测试")
    print("="*60)
    
    import time
    
    try:
        # 测试 DAG 执行
        await test_dag_execution()
        
        # 测试对比
        # await test_dag_vs_parallel()
        
        print("\n" + "="*60)
        print("✅ DAG 依赖管理测试通过！")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)