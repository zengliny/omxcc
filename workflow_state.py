"""
OmXCC 工作流状态管理器

提供工作流状态的持久化、恢复和监控功能
"""

import json
import os
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

# 状态存储目录
WORKFLOW_STATE_DIR = os.path.expanduser("~/.openclaw/workflow_states")


class WorkflowStateManager:
    """工作流状态管理器"""
    
    def __init__(self, state_dir: str = None):
        self.state_dir = state_dir or WORKFLOW_STATE_DIR
        os.makedirs(self.state_dir, exist_ok=True)
    
    def _get_state_file(self, workflow_id: str) -> str:
        """获取工作流状态文件路径"""
        return os.path.join(self.state_dir, f"{workflow_id}.json")
    
    def save_state(
        self,
        workflow_id: str,
        workflow_type: str,
        task: str,
        status: str,
        state_data: dict,
        metadata: Optional[dict] = None
    ) -> bool:
        """
        保存工作流状态
        
        Args:
            workflow_id: 工作流 ID
            workflow_type: 工作流类型 (team/ralph/plan/ask)
            task: 任务描述
            status: 状态 (pending/running/completed/failed)
            state_data: 状态数据
            metadata: 元数据
        
        Returns:
            bool: 是否保存成功
        """
        state = {
            "workflow_id": workflow_id,
            "workflow_type": workflow_type,
            "task": task,
            "status": status,
            "state_data": state_data,
            "metadata": metadata or {},
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
        }
        
        try:
            with open(self._get_state_file(workflow_id), 'w', encoding='utf-8') as f:
                json.dump(state, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存工作流状态失败: {e}")
            return False
    
    def load_state(self, workflow_id: str) -> Optional[dict]:
        """
        加载工作流状态
        
        Args:
            workflow_id: 工作流 ID
        
        Returns:
            dict: 工作流状态，如果不存在则返回 None
        """
        state_file = self._get_state_file(workflow_id)
        
        if not os.path.exists(state_file):
            return None
        
        try:
            with open(state_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载工作流状态失败: {e}")
            return None
    
    def delete_state(self, workflow_id: str) -> bool:
        """删除工作流状态"""
        try:
            state_file = self._get_state_file(workflow_id)
            if os.path.exists(state_file):
                os.remove(state_file)
            return True
        except Exception:
            return False
    
    def list_states(
        self,
        workflow_type: Optional[str] = None,
        status: Optional[str] = None
    ) -> list[dict]:
        """
        列出工作流状态
        
        Args:
            workflow_type: 按工作流类型过滤
            status: 按状态过滤
        
        Returns:
            list[dict]: 工作流状态列表
        """
        states = []
        
        for filename in os.listdir(self.state_dir):
            if not filename.endswith('.json'):
                continue
            
            try:
                with open(os.path.join(self.state_dir, filename), 'r', encoding='utf-8') as f:
                    state = json.load(f)
                    
                    # 过滤
                    if workflow_type and state.get('workflow_type') != workflow_type:
                        continue
                    if status and state.get('status') != status:
                        continue
                    
                    states.append(state)
            except Exception:
                continue
        
        # 按更新时间排序
        states.sort(key=lambda x: x.get('updated_at', ''), reverse=True)
        return states
    
    def get_statistics(self) -> dict:
        """获取工作流统计信息"""
        all_states = self.list_states()
        
        # 按类型统计
        by_type = {}
        for state in all_states:
            wf_type = state.get('workflow_type', 'unknown')
            by_type[wf_type] = by_type.get(wf_type, 0) + 1
        
        # 按状态统计
        by_status = {}
        for state in all_states:
            status = state.get('status', 'unknown')
            by_status[status] = by_status.get(status, 0) + 1
        
        return {
            "total_workflows": len(all_states),
            "by_type": by_type,
            "by_status": by_status,
            "last_updated": all_states[0]['updated_at'] if all_states else None
        }


# 全局状态管理器实例
_state_manager: Optional[WorkflowStateManager] = None


def get_state_manager() -> WorkflowStateManager:
    """获取全局状态管理器实例"""
    global _state_manager
    if _state_manager is None:
        _state_manager = WorkflowStateManager()
    return _state_manager


# === 便捷函数 ===

def save_workflow_state(
    workflow_id: str,
    workflow_type: str,
    task: str,
    status: str,
    **kwargs
) -> bool:
    """保存工作流状态的便捷函数"""
    return get_state_manager().save_state(
        workflow_id=workflow_id,
        workflow_type=workflow_type,
        task=task,
        status=status,
        state_data=kwargs
    )


def load_workflow_state(workflow_id: str) -> Optional[dict]:
    """加载工作流状态的便捷函数"""
    return get_state_manager().load_state(workflow_id)


def list_workflows(workflow_type: str = None, status: str = None) -> list[dict]:
    """列出工作流的便捷函数"""
    return get_state_manager().list_states(workflow_type, status)


def get_workflow_stats() -> dict:
    """获取工作流统计的便捷函数"""
    return get_state_manager().get_statistics()


if __name__ == "__main__":
    # 测试
    print("测试状态管理器...")
    
    # 保存一个测试状态
    save_workflow_state(
        workflow_id="test-001",
        workflow_type="plan",
        task="设计一个用户系统",
        status="completed",
        user_confirmed=True,
        execution_result={"success": True}
    )
    
    # 加载状态
    state = load_workflow_state("test-001")
    print(f"加载状态: {state is not None}")
    
    # 获取统计
    stats = get_workflow_stats()
    print(f"统计: {stats}")
    
    # 清理
    get_state_manager().delete_state("test-001")
    print("测试完成")