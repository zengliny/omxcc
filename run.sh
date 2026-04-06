#!/bin/bash
export OMX_API_KEY="01237589-30f0-42dd-9bb7-da82f593515b"
python3 << 'EOF'
import asyncio
from omx_controller import OmXController, TaskNode

async def main():
    c = OmXController(max_parallel_agents=5)
    
    tasks = [
        TaskNode(id='pm', role='Product Manager', 
                 task='分析 omxcc 1.2 用户痛点，规划 1.3 核心功能', dependencies=[]),
        TaskNode(id='arch', role='Backend Architect', 
                 task='设计 1.3 架构升级方案', dependencies=['pm']),
        TaskNode(id='ai', role='AI Engineer', 
                 task='规划 1.3 智能化功能', dependencies=['arch']),
    ]
    
    print('🚀 omxcc 1.3 规划启动...\n')
    result = await c.execute_team_mode_with_dag(tasks)
    
    for r in result.results:
        print(f"\n【{r.agent_role}】")
        print(r.output[:600] if r.output else '无')

asyncio.run(main())
EOF
