"""
OmXCC 监控和统计模块

提供工作流执行监控、性能统计和告警功能
"""

import os
import time
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional
import threading


@dataclass
class WorkflowMetrics:
    """工作流指标"""
    workflow_id: str
    workflow_type: str
    task: str
    start_time: float
    end_time: Optional[float] = None
    status: str = "running"  # running, completed, failed
    iterations: int = 0
    error: Optional[str] = None
    
    @property
    def duration_ms(self) -> int:
        """执行时长（毫秒）"""
        if self.end_time:
            return int((self.end_time - self.start_time) * 1000)
        return int((time.time() - self.start_time) * 1000)
    
    @property
    def duration_seconds(self) -> float:
        """执行时长（秒）"""
        if self.end_time:
            return self.end_time - self.start_time
        return time.time() - self.start_time


class MetricsCollector:
    """指标收集器"""
    
    def __init__(self):
        self._metrics: dict[str, WorkflowMetrics] = {}
        self._lock = threading.Lock()
    
    def start_workflow(
        self,
        workflow_id: str,
        workflow_type: str,
        task: str
    ) -> WorkflowMetrics:
        """开始记录工作流"""
        with self._lock:
            metrics = WorkflowMetrics(
                workflow_id=workflow_id,
                workflow_type=workflow_type,
                task=task,
                start_time=time.time()
            )
            self._metrics[workflow_id] = metrics
            return metrics
    
    def end_workflow(
        self,
        workflow_id: str,
        status: str,
        error: Optional[str] = None
    ) -> Optional[WorkflowMetrics]:
        """结束记录工作流"""
        with self._lock:
            if workflow_id not in self._metrics:
                return None
            
            metrics = self._metrics[workflow_id]
            metrics.end_time = time.time()
            metrics.status = status
            metrics.error = error
            return metrics
    
    def increment_iteration(self, workflow_id: str):
        """增加迭代次数"""
        with self._lock:
            if workflow_id in self._metrics:
                self._metrics[workflow_id].iterations += 1
    
    def get_metrics(self, workflow_id: str) -> Optional[WorkflowMetrics]:
        """获取工作流指标"""
        with self._lock:
            return self._metrics.get(workflow_id)
    
    def get_all_metrics(self) -> list[WorkflowMetrics]:
        """获取所有指标"""
        with self._lock:
            return list(self._metrics.values())
    
    def get_statistics(
        self,
        workflow_type: Optional[str] = None,
        time_range: Optional[timedelta] = None
    ) -> dict:
        """
        获取统计信息
        
        Args:
            workflow_type: 按工作流类型过滤
            time_range: 时间范围
        
        Returns:
            dict: 统计信息
        """
        with self._lock:
            metrics = list(self._metrics.values())
        
        # 过滤
        if workflow_type:
            metrics = [m for m in metrics if m.workflow_type == workflow_type]
        
        if time_range:
            cutoff = time.time() - time_range.total_seconds()
            metrics = [m for m in metrics if m.start_time >= cutoff]
        
        if not metrics:
            return {
                "total": 0,
                "completed": 0,
                "failed": 0,
                "running": 0,
                "avg_duration_ms": 0,
                "by_type": {}
            }
        
        # 统计
        completed = [m for m in metrics if m.status == "completed"]
        failed = [m for m in metrics if m.status == "failed"]
        running = [m for m in metrics if m.status == "running"]
        
        # 按类型统计
        by_type = defaultdict(lambda: {"total": 0, "completed": 0, "failed": 0})
        for m in metrics:
            by_type[m.workflow_type]["total"] += 1
            if m.status == "completed":
                by_type[m.workflow_type]["completed"] += 1
            elif m.status == "failed":
                by_type[m.workflow_type]["failed"] += 1
        
        # 计算平均执行时间
        avg_duration = 0
        if completed:
            total_duration = sum(m.duration_ms for m in completed)
            avg_duration = total_duration // len(completed)
        
        return {
            "total": len(metrics),
            "completed": len(completed),
            "failed": len(failed),
            "running": len(running),
            "avg_duration_ms": avg_duration,
            "by_type": dict(by_type)
        }
    
    def clear_old_metrics(self, older_than: timedelta = timedelta(hours=24)):
        """清理旧的指标"""
        cutoff = time.time() - older_than.total_seconds()
        
        with self._lock:
            old_ids = [
                mid for mid, m in self._metrics.items()
                if m.start_time < cutoff and m.status != "running"
            ]
            for mid in old_ids:
                del self._metrics[mid]


class AlertManager:
    """告警管理器"""
    
    def __init__(self):
        self._alerts: list[dict] = []
        self._thresholds = {
            "max_duration_seconds": 300,  # 5分钟
            "max_retries": 5,
            "error_rate_threshold": 0.5,  # 50%
        }
    
    def set_threshold(self, key: str, value: float):
        """设置告警阈值"""
        self._thresholds[key] = value
    
    def check_alerts(self, metrics: MetricsCollector) -> list[dict]:
        """检查是否触发告警"""
        stats = metrics.get_statistics()
        alerts = []
        
        # 检查平均执行时间
        if stats["avg_duration_ms"] > self._thresholds["max_duration_seconds"] * 1000:
            alerts.append({
                "type": "slow_execution",
                "severity": "warning",
                "message": f"平均执行时间过长: {stats['avg_duration_ms']}ms"
            })
        
        # 检查错误率
        if stats["total"] > 0:
            error_rate = stats["failed"] / stats["total"]
            if error_rate > self._thresholds["error_rate_threshold"]:
                alerts.append({
                    "type": "high_error_rate",
                    "severity": "critical",
                    "message": f"错误率过高: {error_rate*100:.1f}%"
                })
        
        return alerts


# 全局指标收集器和告警管理器
_metrics_collector: Optional[MetricsCollector] = None
_alert_manager: Optional[AlertManager] = None


def get_metrics_collector() -> MetricsCollector:
    """获取全局指标收集器"""
    global _metrics_collector
    if _metrics_collector is None:
        _metrics_collector = MetricsCollector()
    return _metrics_collector


def get_alert_manager() -> AlertManager:
    """获取全局告警管理器"""
    global _alert_manager
    if _alert_manager is None:
        _alert_manager = AlertManager()
    return _alert_manager


# === 便捷函数 ===

def track_workflow_start(workflow_id: str, workflow_type: str, task: str) -> WorkflowMetrics:
    """开始跟踪工作流"""
    return get_metrics_collector().start_workflow(workflow_id, workflow_type, task)


def track_workflow_end(workflow_id: str, status: str, error: str = None):
    """结束跟踪工作流"""
    get_metrics_collector().end_workflow(workflow_id, status, error)


def get_stats(workflow_type: str = None) -> dict:
    """获取统计信息"""
    return get_metrics_collector().get_statistics(workflow_type)


def check_alerts() -> list[dict]:
    """检查告警"""
    return get_alert_manager().check_alerts(get_metrics_collector())


if __name__ == "__main__":
    # 测试
    print("测试监控模块...")
    
    collector = get_metrics_collector()
    
    # 模拟工作流
    m = collector.start_workflow("wf-001", "team", "分析代码")
    time.sleep(0.1)
    collector.end_workflow("wf-001", "completed")
    
    m = collector.start_workflow("wf-002", "ralph", "修复Bug")
    time.sleep(0.1)
    collector.end_workflow("wf-002", "failed", "超时")
    
    # 获取统计
    stats = collector.get_statistics()
    print(f"统计: {stats}")
    
    # 按类型统计
    stats = collector.get_statistics(workflow_type="team")
    print(f"team 统计: {stats}")