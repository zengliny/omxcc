"""
OmXCC DAG 工作流编排器

支持复杂的多阶段任务依赖编排
"""

import asyncio
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Optional
import uuid


class StageStatus(Enum):
    """阶段状态"""
    PENDING = "pending"
    READY = "ready"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class WorkflowStage:
    """工作流阶段"""
    id: str
    name: str
    description: str
    roles: list[str]
    task_template: str
    dependencies: list[str] = field(default_factory=list)
    status: StageStatus = StageStatus.PENDING
    result: Any = None
    error: Optional[str] = None
    
    def __post_init__(self):
        if not self.id:
            self.id = f"stage_{uuid.uuid4().hex[:8]}"


@dataclass 
class WorkflowDefinition:
    """工作流定义"""
    id: str
    name: str
    description: str
    stages: list[WorkflowStage]
    on_complete: Optional[Callable] = None
    on_failure: Optional[Callable] = None


class DAGWorkflowExecutor:
    """DAG 工作流执行器"""
    
    def __init__(self, controller):
        self.controller = controller
        self.workflow: Optional[WorkflowDefinition] = None
        self.stage_results: dict[str, Any] = {}
    
    def define_workflow(
        self,
        name: str,
        description: str,
        stages: list[dict]
    ) -> WorkflowDefinition:
        """
        定义工作流
        
        Args:
            name: 工作流名称
            description: 工作流描述
            stages: 阶段列表，每个阶段包含:
                - name: 阶段名称
                - description: 阶段描述
                - roles: 参与角色
                - task_template: 任务模板
                - dependencies: 依赖阶段 ID 列表
        
        Returns:
            WorkflowDefinition: 工作流定义
        """
        workflow_id = f"wf_{uuid.uuid4().hex[:8]}"
        
        # 创建阶段
        stage_objects = []
        for i, stage in enumerate(stages):
            stage_obj = WorkflowStage(
                id=stage.get("id", f"stage_{i}"),
                name=stage["name"],
                description=stage.get("description", ""),
                roles=stage.get("roles", []),
                task_template=stage["task"],
                dependencies=stage.get("dependencies", [])
            )
            stage_objects.append(stage_obj)
        
        workflow = WorkflowDefinition(
            id=workflow_id,
            name=name,
            description=description,
            stages=stage_objects
        )
        
        self.workflow = workflow
        return workflow
    
    async def execute(self, context: dict = None) -> dict:
        """
        执行工作流
        
        Args:
            context: 上下文变量，用于替换任务模板中的占位符
        
        Returns:
            dict: 执行结果
        """
        if not self.workflow:
            raise ValueError("请先定义工作流")
        
        context = context or {}
        results = {}
        
        # 构建依赖图
        stage_map = {s.id: s for s in self.workflow.stages}
        
        # 执行每个阶段
        for stage in self.workflow.stages:
            # 检查依赖是否满足
            deps_satisfied = True
            for dep_id in stage.dependencies:
                if dep_id not in stage_map:
                    stage.status = StageStatus.FAILED
                    stage.error = f"依赖阶段 {dep_id} 不存在"
                    deps_satisfied = False
                    break
                if stage_map[dep_id].status != StageStatus.COMPLETED:
                    deps_satisfied = False
                    break
            
            if not deps_satisfied:
                stage.status = StageStatus.SKIPPED
                continue
            
            # 执行阶段
            stage.status = StageStatus.RUNNING
            
            try:
                # 替换任务模板中的变量
                task = stage.task_template
                for key, value in context.items():
                    task = task.replace(f"{{{key}}}", str(value))
                for key, value in self.stage_results.items():
                    task = task.replace(f"{{{key}}}", str(value))
                
                # 执行任务
                result = await self.controller.execute_team_mode(
                    task=task,
                    roles=stage.roles
                )
                
                stage.result = result
                stage.status = StageStatus.COMPLETED
                self.stage_results[stage.id] = result.final_output
                results[stage.id] = result
                
            except Exception as e:
                stage.status = StageStatus.FAILED
                stage.error = str(e)
                results[stage.id] = {"error": str(e)}
                
                # 如果有失败回调，执行它
                if self.workflow.on_failure:
                    self.workflow.on_failure(stage, e)
                
                # 停止执行后续阶段
                break
        
        # 完成回调
        if self.workflow.on_complete and all(
            s.status == StageStatus.COMPLETED for s in self.workflow.stages
        ):
            self.workflow.on_complete(results)
        
        return results
    
    def get_status(self) -> dict:
        """获取工作流状态"""
        if not self.workflow:
            return {"status": "not_initialized"}
        
        return {
            "workflow_id": self.workflow.id,
            "workflow_name": self.workflow.name,
            "stages": [
                {
                    "id": s.id,
                    "name": s.name,
                    "status": s.status.value,
                    "error": s.error
                }
                for s in self.workflow.stages
            ],
            "completed": sum(1 for s in self.workflow.stages if s.status == StageStatus.COMPLETED),
            "failed": sum(1 for s in self.workflow.stages if s.status == StageStatus.FAILED),
            "total": len(self.workflow.stages)
        }


# === 便捷函数 ===

async def execute_workflow(
    controller,
    name: str,
    description: str,
    stages: list[dict],
    context: dict = None
) -> dict:
    """
    执行工作流的便捷函数
    
    Example:
        stages = [
            {
                "id": "stage1",
                "name": "需求分析",
                "roles": ["Product Manager"],
                "task": "分析需求: {task}",
                "dependencies": []
            },
            {
                "id": "stage2", 
                "name": "架构设计",
                "roles": ["Backend Architect"],
                "task": "基于需求设计架构: {stage1}",
                "dependencies": ["stage1"]
            }
        ]
        
        result = await execute_workflow(
            controller, "用户系统", "设计用户系统", stages,
            {"task": "设计一个用户登录系统"}
        )
    """
    executor = DAGWorkflowExecutor(controller)
    executor.define_workflow(name, description, stages)
    return await executor.execute(context)


if __name__ == "__main__":
    # 测试
    import asyncio
    from omx_controller import OmXController
    
    async def test():
        controller = OmXController()
        executor = DAGWorkflowExecutor(controller)
        
        # 定义工作流
        executor.define_workflow(
            name="用户系统设计",
            description="设计完整的用户系统",
            stages=[
                {
                    "id": "analysis",
                    "name": "需求分析",
                    "roles": ["Product Manager"],
                    "task": "分析这个项目的需求: {project}",
                },
                {
                    "id": "architecture",
                    "name": "架构设计", 
                    "roles": ["Backend Architect"],
                    "task": "基于需求设计架构: {analysis}",
                    "dependencies": ["analysis"]
                },
                {
                    "id": "implementation",
                    "name": "实现计划",
                    "roles": ["Senior Developer"],
                    "task": "制定实现计划: {architecture}",
                    "dependencies": ["architecture"]
                }
            ]
        )
        
        # 执行工作流
        results = await executor.execute({"project": "电商系统"})
        
        # 获取状态
        status = executor.get_status()
        print(f"工作流状态: {status}")
        
    asyncio.run(test())