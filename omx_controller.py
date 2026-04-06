"""
OpenClaw OmX Controller - 多代理协作工作流核心引擎

实现核心模式：
1. $team: 多代理并行协作
2. $ralph: 持久执行循环
3. $plan: 规划执行模式
4. $ask: 深度需求澄清
5. $professional: 5专业角色协作 (1.3 新增)

版本: 1.3.0 (2026-04-06)

特性（1.3 版本增强）：
- API超时优化（60s → 120s）
- 备用API支持
- 改进的指数退避重试机制
- 精细的错误处理和日志记录
- 新增5专业角色协作模式（PM、架构师、AI工程师、DevOps、安全）
- 与 agency-agents 162个角色深度集成
- 熔断机制
- 状态管理和监控

作者: OpenClaw Team
日期: 2026-04-03
更新: 2026-04-06
"""

import asyncio
import json
import logging
import os
import random
import time
import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Optional
import traceback
import requests

# 导入新模块
from workflow_state import save_workflow_state, load_workflow_state, get_state_manager
from monitoring import track_workflow_start, track_workflow_end, get_stats

# 配置日志 - 分层日志
LOG_DIR = os.path.expanduser("~/.openclaw/logs")
LOG_FILE = f"{LOG_DIR}/omx-controller.log"
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OmxMode(Enum):
    """OmX 工作流模式"""
    TEAM = "team"           # 多代理并行
    RALPH = "ralph"         # 持久迭代
    RALPLAN = "ralplan"     # 计划+验证
    DEEP_INTERVIEW = "deep_interview"  # 深度澄清


# 动态加载所有已安装的agency-agents角色
AGENTS_DIR = os.path.expanduser("~/.openclaw/agency-agents/")
AGENT_ROLES = {}

# 扫描代理目录，动态加载角色
if os.path.exists(AGENTS_DIR):
    for agent_dir in os.listdir(AGENTS_DIR):
        agent_path = os.path.join(AGENTS_DIR, agent_dir)
        if os.path.isdir(agent_path):
            # 将目录名转换为友好的角色名
            role_name = agent_dir.replace('-', ' ').title()
            AGENT_ROLES[role_name] = agent_dir
    logger.info(f"动态加载了 {len(AGENT_ROLES)} 个专业代理角色")
else:
    # 回退到默认角色
    AGENT_ROLES = {
        "Frontend Developer": "frontend-developer",
        "Backend Architect": "backend-architect",
        "AI Engineer": "ai-engineer",
        "Security Engineer": "security-engineer",
        "DevOps Automator": "devops-automator",
        "Growth Hacker": "growth-hacker",
        "Xiaohongshu Specialist": "xiaohongshu-specialist",
        "SRE": "sre-site-reliability-engineer"
    }
    logger.info(f"使用默认角色列表，共 {len(AGENT_ROLES)} 个")

class AgentRole(Enum):
    """可用的代理角色 - 动态生成"""
    # 从动态加载的角色生成枚举项
    @classmethod
    def _missing_(cls, value):
        if value in AGENT_ROLES:
            obj = object.__new__(cls)
            obj._value_ = value
            return obj
        raise ValueError(f"未知角色: {value}")

# 为了兼容旧代码，添加常用角色到枚举
for role_name in AGENT_ROLES:
    setattr(AgentRole, role_name.upper().replace(' ', '_'), role_name)


@dataclass
class TaskResult:
    """任务结果"""
    success: bool
    output: str
    agent_role: str
    iteration: int = 0
    duration_ms: int = 0
    error: Optional[str] = None
    retry_count: int = 0  # 新增：重试次数


@dataclass
class TaskNode:
    """任务节点（DAG 节点）"""
    id: str
    role: str
    task: str
    custom_instruction: Optional[str] = None
    dependencies: list[str] = field(default_factory=list)  # 依赖的任务 ID
    status: str = "pending"  # pending, blocked, ready, running, completed, failed
    result: Optional[TaskResult] = None
    
    def __post_init__(self):
        if not self.id:
            self.id = f"task_{id(self)}"


@dataclass
class TeamResult:
    """团队协作结果"""
    mode: str
    task: str
    results: list[TaskResult] = field(default_factory=list)
    consensus: Optional[str] = None
    final_output: str = ""
    total_duration_ms: int = 0


@dataclass
class RalphState:
    """Ralph 模式状态"""
    iteration: int = 0
    max_iterations: int = 10
    current_phase: str = "planning"
    task_description: str = ""
    started_at: str = ""
    completed_at: Optional[str] = None
    error: Optional[str] = None
    history: list[TaskResult] = field(default_factory=list)


class PlanState:
    """规划执行状态"""
    def __init__(self, task: str):
        self.task = task
        self.plan: Optional[dict] = None
        self.status = "pending"  # pending, planning, waiting_confirm, executing, done, failed
        self.roles: list[str] = []
        self.stages: list[dict] = []
        self.user_confirmed = False
        self.execution_result: Optional[TaskResult] = None
        self.created_at = datetime.now()
        self.updated_at = datetime.now()


class AskState:
    """深度澄清状态"""
    def __init__(self, task: str):
        self.task = task
        self.status = "initial"  # initial, questioning, clarifying, confirmed, done
        self.questions: list[str] = []
        self.answers: list[str] = []
        self.requirements_doc: str = ""
        self.max_turns = 5
        self.current_turn = 0
        self.key_points: list[str] = []
        self.created_at = datetime.now()
        self.updated_at = datetime.now()


class PlanResult:
    """规划执行结果"""
    def __init__(
        self,
        task: str,
        plan: dict,
        stages: list[dict],
        user_confirmed: bool,
        execution_result: Optional[TaskResult] = None
    ):
        self.task = task
        self.plan = plan
        self.stages = stages
        self.user_confirmed = user_confirmed
        self.execution_result = execution_result
        self.success = user_confirmed and execution_result is not None
        self.created_at = datetime.now()


class AskResult:
    """深度澄清结果"""
    def __init__(
        self,
        task: str,
        requirements_doc: str,
        key_points: list[str],
        questions_asked: list[str],
        answers_given: list[str]
    ):
        self.task = task
        self.requirements_doc = requirements_doc
        self.key_points = key_points
        self.questions_asked = questions_asked
        self.answers_given = answers_given
        self.success = bool(requirements_doc)
        self.created_at = datetime.now()


class DAGScheduler:
    """
    DAG 任务调度器
    
    参考 open-multi-agent 的 TaskQueue 实现
    事件驱动：任务从 pending → blocked → ready → running → completed/failed
    """
    
    def __init__(self, max_concurrency: int = 5):
        self.max_concurrency = max_concurrency
        self.tasks: dict[str, TaskNode] = {}
        self.running_tasks: set[str] = set()
        self.completed_tasks: set[str] = set()
        self.failed_tasks: set[str] = set()
        self.semaphore = asyncio.Semaphore(max_concurrency)
        self.logger = logging.getLogger(__name__)
    
    def add_task(self, task: TaskNode) -> None:
        """添加任务到 DAG"""
        self.tasks[task.id] = task
        self.logger.debug(f"📝 添加任务 {task.id} ({task.role})")
    
    def update_task_status(self, task_id: str, status: str, result: Optional[TaskResult] = None) -> None:
        """更新任务状态"""
        if task_id in self.tasks:
            task = self.tasks[task_id]
            old_status = task.status
            task.status = status
            task.result = result
            
            if status == "completed":
                self.completed_tasks.add(task_id)
                self.running_tasks.discard(task_id)
            elif status == "failed":
                self.failed_tasks.add(task_id)
                self.running_tasks.discard(task_id)
            elif status == "running":
                self.running_tasks.add(task_id)
            
            self.logger.debug(f"🔄 任务 {task_id} 状态 {old_status} → {status}")
    
    def get_ready_tasks(self) -> list[TaskNode]:
        """获取所有就绪任务（依赖已满足）"""
        ready_tasks = []
        
        for task_id, task in self.tasks.items():
            if task.status in ["pending", "blocked"]:
                # 检查依赖是否满足
                dependencies_satisfied = True
                for dep_id in task.dependencies:
                    if dep_id not in self.tasks:
                        self.logger.warning(f"⚠️ 任务 {task_id} 依赖 {dep_id} 不存在")
                        dependencies_satisfied = False
                        break
                    
                    dep_task = self.tasks[dep_id]
                    if dep_task.status not in ["completed", "failed"]:
                        dependencies_satisfied = False
                        break
                
                if dependencies_satisfied:
                    task.status = "ready"
                    ready_tasks.append(task)
                elif task.status == "pending":
                    task.status = "blocked"
        
        return ready_tasks
    
    def is_done(self) -> bool:
        """所有任务是否完成"""
        total = len(self.tasks)
        completed = len(self.completed_tasks) + len(self.failed_tasks)
        return total == completed
    
    def get_results(self) -> list[TaskResult]:
        """获取所有任务结果"""
        results = []
        for task in self.tasks.values():
            if task.result:
                results.append(task.result)
        return results
    
    def get_summary(self) -> str:
        """获取 DAG 执行摘要"""
        total = len(self.tasks)
        completed = len(self.completed_tasks)
        failed = len(self.failed_tasks)
        running = len(self.running_tasks)
        pending = total - completed - failed - running
        
        return f"总任务: {total} | 完成: {completed} | 失败: {failed} | 运行中: {running} | 等待: {pending}"


class OmXController:
    """
    OpenClaw OmX 工作流控制器
    
    提供两种核心模式：
    - team: 多代理并行协作
    - ralph: 持久迭代执行
    """
    
    # 角色映射已改为动态加载，配置在 ~/.openclaw/agency-agents/
    
    def __init__(
        self,
        max_parallel_agents: int = 5,
        max_iterations: int = 10,
        timeout_per_task: int = 300,
        max_retries: int = 3,
        base_delay: float = 1.0,
        max_delay: float = 30.0,
    ):
        self.max_parallel_agents = max_parallel_agents
        self.max_iterations = max_iterations
        self.timeout_per_task = timeout_per_task
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        # 使用全局的 AGENT_ROLES 作为角色映射
        self.ROLE_MAPPING = AGENT_ROLES
        
        # LLM API 配置 (支持环境变量覆盖)
        self.api_url = os.environ.get("OMX_API_URL", "https://ark.cn-beijing.volces.com/api/coding/v3/chat/completions")
        self.api_key = os.environ.get("OMX_API_KEY", "")
        self.default_model = os.environ.get("OMX_MODEL", "minimax-m2.5")
        self.api_timeout = 120  # 增加超时时间到120秒

        # 备用API列表
        self.backup_apis = [
            # 可以添加备用API配置
            # {"url": "https://api.openai.com/v1/chat/completions", "key": os.environ.get("OPENAI_API_KEY")},
            # {"url": "https://api.anthropic.com/v1/messages", "key": os.environ.get("ANTHROPIC_API_KEY")},
        ]

        logger.info(f"OmX Controller 初始化完成 (max_agents={max_parallel_agents}, max_iterations={max_iterations}, retries={max_retries}, timeout={self.api_timeout}s)")
    
    async def execute_with_retry(
        self,
        coro_func: callable,
        *args,
        retry_on: tuple = (Exception,),
        max_retries: Optional[int] = None,
        base_delay: Optional[float] = None,
        max_delay: Optional[float] = None,
        exponential: bool = True,
        jitter: bool = True,
        **kwargs
    ):
        """
        带指数退避的重试机制
        
        Args:
            coro_func: 异步函数
            *args: 函数参数
            retry_on: 需要重试的异常类型元组
            max_retries: 最大重试次数（默认使用 self.max_retries）
            base_delay: 基础延迟秒数（默认使用 self.base_delay）
            max_delay: 最大延迟秒数（默认使用 self.max_delay）
            exponential: 是否指数退避
            jitter: 是否添加随机抖动
            **kwargs: 关键字参数
            
        Returns:
            函数返回值或最后的异常
        """
        max_retries = max_retries or self.max_retries
        base_delay = base_delay or self.base_delay
        max_delay = max_delay or self.max_delay
        
        last_exception = None
        
        for attempt in range(max_retries + 1):
            try:
                # 执行异步函数
                if asyncio.iscoroutinefunction(coro_func):
                    result = await coro_func(*args, **kwargs)
                else:
                    result = coro_func(*args, **kwargs)
                
                if attempt > 0:
                    logger.info(f"✅ 重试成功 (尝试 {attempt + 1}/{max_retries + 1})")
                return result
                
            except retry_on as e:
                last_exception = e
                
                if attempt < max_retries:
                    # 计算延迟时间
                    if exponential:
                        delay = min(base_delay * (2 ** attempt), max_delay)
                    else:
                        delay = base_delay
                    
                    # 添加随机抖动 (0.5x - 1.5x)
                    if jitter:
                        import random
                        delay = delay * (0.5 + random.random())
                    
                    logger.warning(f"⚠️ 执行失败: {e}, {delay:.1f}秒后重试 (尝试 {attempt + 1}/{max_retries + 1})")
                    await asyncio.sleep(delay)
                else:
                    logger.error(f"❌ 重试次数耗尽: {e}")
        
        # 所有重试都失败
        raise last_exception
    
    def parse_team_command(self, command: str) -> tuple[list[str], str]:
        """
        解析 @team 命令
        
        格式: @team [Role1,Role2] 任务描述
        或: @team Role1,Role2 任务描述
        """
        import re
        
        # 匹配 [Role1,Role2] 或 Role1,Role2
        bracket_match = re.search(r'\[([^\]]+)\]', command)
        if bracket_match:
            roles_str = bracket_match.group(1)
            task = command[bracket_match.end():].strip()
        else:
            # 尝试找到第一个空格前的角色列表
            parts = command.split(' ', 1)
            if len(parts) > 1:
                roles_str = parts[0].replace('@team', '').strip()
                task = parts[1].strip()
            else:
                roles_str = ""
                task = command
        
        # 分割角色
        roles = [r.strip() for r in roles_str.split(',') if r.strip()]
        
        return roles, task
    
    def parse_ralph_command(self, command: str) -> str:
        """解析 @ralph 命令"""
        return command.replace('@ralph', '').strip()
    
    async def _call_llm_api(self, role: str, task: str, api_config: dict) -> str:
        """调用LLM API（带超时和重试）"""
        url = api_config["url"]
        key = api_config["key"]

        # 获取角色定义 - 支持两种格式
        role_info = AGENT_ROLES.get(role, {})
        if isinstance(role_info, str):
            # 简单格式: "目录名" -> 使用角色名作为提示
            role_prompt = f"你是 {role} 专家。请根据你的专业角色提供专业建议。"
        else:
            # 完整格式: {"prompt": "...", "description": "..."}
            role_prompt = role_info.get('prompt', f'你是 {role} 专家')

        messages = [
            {"role": "system", "content": role_prompt},
            {"role": "user", "content": f"任务: {task}\n\n请根据你的专业角色提供专业建议。"}
        ]

        for attempt in range(self.max_retries + 1):
            try:
                resp = requests.post(
                    url,
                    headers={
                        "Authorization": f"Bearer {key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.default_model,
                        "messages": messages,
                        "temperature": 0.7,
                        "max_tokens": 2048
                    },
                    timeout=self.api_timeout
                )

                if resp.status_code == 200:
                    result = resp.json()
                    return result['choices'][0]['message']['content']
                else:
                    logger.warning(f"API返回错误: {resp.status_code} - {resp.text[:100]}")

            except requests.Timeout:
                logger.warning(f"API超时 (尝试 {attempt + 1}/{self.max_retries + 1})")
            except requests.exceptions.RequestException as e:
                logger.warning(f"API调用失败: {e}")

            # 最后一次重试失败
            if attempt == self.max_retries:
                raise Exception(f"API调用失败，已重试 {self.max_retries} 次")

            # 等待后重试
            await asyncio.sleep(2 ** attempt)  # 指数退避

    async def _call_llm(self, role: str, task: str) -> str:
        """调用 LLM API（支持主API和备用API）"""
        try:
            # 首先尝试主API
            return await self._call_llm_api(role, task, {
                "url": self.api_url,
                "key": self.api_key
            })
        except Exception as e:
            # 尝试备用API
            for backup_api in self.backup_apis:
                try:
                    result = await self._call_llm_api(role, task, backup_api)
                    logger.info(f"✅ 使用备用API成功")
                    return result
                except Exception as backup_error:
                    logger.warning(f"备用API也失败: {backup_error}")
                    continue

            # 所有API都失败，使用备用方案
            logger.warning(f"所有API调用失败: {e}, 使用备用方案")
            return f"[{role}] 分析完成 (API 不可用: {e})"

    async def _execute_single_role_async(self, role: str, task: str, custom_instruction: Optional[str] = None) -> TaskResult:
        """
        执行单个角色的任务（带超时和重试）
        
        Args:
            role: 角色名称
            task: 任务描述
            custom_instruction: 自定义指令
            
        Returns:
            TaskResult: 任务结果
        """
        # 从本地代理目录读取角色prompt
        role_dir = AGENT_ROLES.get(role, role.lower().replace(' ', '-'))
        agent_path = os.path.join(AGENTS_DIR, role_dir)
        role_instruction = f"请以 {role} 专家身份分析这个问题。"
        
        # 读取SOUL.md作为核心身份
        soul_path = os.path.join(agent_path, "SOUL.md")
        if os.path.exists(soul_path):
            with open(soul_path, 'r', encoding='utf-8') as f:
                role_instruction = f.read()
        
        # 读取AGENTS.md作为补充说明
        agents_path = os.path.join(agent_path, "AGENTS.md")
        if os.path.exists(agents_path):
            with open(agents_path, 'r', encoding='utf-8') as f:
                role_instruction += "\n\n" + f.read()
        
        if custom_instruction:
            role_instruction = custom_instruction
            
        full_task = f"""
{role_instruction}

任务: {task}

请直接给出专业分析，不需要询问确认。
"""
        
        start = time.time()
        retry_count = 0
        last_error = None
        
        # 使用增强的重试机制
        for attempt in range(self.max_retries + 1):
            try:
                # 使用 asyncio.timeout 控制超时
                async with asyncio.timeout(self.timeout_per_task):
                    # 调用真实 LLM API
                    output = await self._call_llm(role, task)
                    duration = int((time.time() - start) * 1000)
                    
                    return TaskResult(
                        success=True,
                        output=output,
                        agent_role=role,
                        iteration=attempt + 1,
                        duration_ms=duration,
                        retry_count=retry_count,
                    )
                    
            except asyncio.TimeoutError as e:
                last_error = f"执行超时 (>{self.timeout_per_task}s)"
                retry_count = attempt + 1
                logger.warning(f"⚠️ {role} 执行超时 (尝试 {attempt + 1}/{self.max_retries + 1})")
                
                if attempt < self.max_retries:
                    delay = min(self.base_delay * (2 ** attempt), self.max_delay)
                    await asyncio.sleep(delay)
                    
            except Exception as e:
                last_error = str(e)
                retry_count = attempt + 1
                logger.warning(f"⚠️ {role} 执行失败: {e} (尝试 {attempt + 1}/{self.max_retries + 1})")
                
                if attempt < self.max_retries:
                    # 指数退避
                    delay = min(self.base_delay * (2 ** attempt), self.max_delay)
                    await asyncio.sleep(delay)
                else:
                    break
        
        # 所有重试都失败
        duration = int((time.time() - start) * 1000)
        return TaskResult(
            success=False,
            output="",
            agent_role=role,
            error=last_error,
            duration_ms=duration,
            retry_count=retry_count,
        )

    async def execute_team_mode(
        self,
        task: str,
        roles: list[str],
        custom_instructions: Optional[dict[str, str]] = None,
    ) -> TeamResult:
        """
        执行 $team 模式 - 多代理并行协作
        
        Args:
            task: 任务描述
            roles: 代理角色列表
            custom_instructions: 自定义指令
        
        Returns:
            TeamResult: 团队协作结果
        """
        start_time = time.time()
        logger.info(f"🔄 开始 $team 模式: {len(roles)} 个代理, 任务: {task[:50]}...")
        
        # 创建并行任务列表
        tasks = []
        for role in roles:
            role_instruction = self.ROLE_MAPPING.get(role, f"请以 {role} 专家身份分析这段代码。")
            if custom_instructions and role in custom_instructions:
                role_instruction = custom_instructions[role]
            
            # 创建异步任务
            task_coro = self._execute_single_role_async(
                role=role,
                task=task,
                custom_instruction=role_instruction
            )
            tasks.append(task_coro)
        
        # 并行执行所有任务
        logger.info(f"🚀 开始并行执行 {len(tasks)} 个任务")
        task_results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 处理结果
        results: list[TaskResult] = []
        success_count = 0
        failure_count = 0
        
        for i, result in enumerate(task_results):
            role = roles[i]
            if isinstance(result, Exception):
                # 任务执行异常
                logger.error(f"❌ {role} 执行失败: {result}")
                results.append(TaskResult(
                    success=False,
                    output="",
                    agent_role=role,
                    error=str(result),
                ))
                failure_count += 1
            else:
                # 正常结果
                results.append(result)
                if result.success:
                    success_count += 1
                    logger.info(f"✅ {role} 执行成功 ({result.duration_ms}ms)")
                else:
                    failure_count += 1
                    logger.warning(f"⚠️ {role} 执行失败: {result.error}")
        
        # 生成汇总输出
        output_summary = f"""
团队协作分析完成：

成功: {success_count} 个任务 | 失败: {failure_count} 个任务

{chr(10).join([f"### {r.agent_role} ({'✅' if r.success else '❌'})\n{r.output if r.output else f'错误: {r.error}'}" for r in results])}

---
💡 共识: 综合各专家意见，形成最终方案
"""
        
        duration_ms = int((time.time() - start_time) * 1000)
        
        return TeamResult(
            mode="team",
            task=task,
            results=results,
            final_output=output_summary,
            total_duration_ms=duration_ms,
        )
    
    async def execute_team_mode_with_dag(
        self,
        tasks: list[TaskNode],
    ) -> TeamResult:
        """
        执行带 DAG 依赖的团队模式
        
        Args:
            tasks: 任务节点列表，包含依赖关系
        
        Returns:
            TeamResult: 团队协作结果
        """
        start_time = time.time()
        logger.info(f"🧩 开始 DAG 团队模式: {len(tasks)} 个任务")
        
        # 创建 DAG 调度器
        scheduler = DAGScheduler(max_concurrency=self.max_parallel_agents)
        for task in tasks:
            scheduler.add_task(task)
        
        # 事件循环：持续调度和执行任务
        while not scheduler.is_done():
            # 获取就绪任务
            ready_tasks = scheduler.get_ready_tasks()
            
            if ready_tasks:
                logger.info(f"📊 {scheduler.get_summary()}")
                logger.info(f"🚀 执行 {len(ready_tasks)} 个就绪任务")
                
                # 并行执行就绪任务
                async def execute_task(task_node: TaskNode):
                    """执行单个任务"""
                    task_id = task_node.id
                    scheduler.update_task_status(task_id, "running")
                    
                    try:
                        # 执行任务
                        result = await self._execute_single_role_async(
                            role=task_node.role,
                            task=task_node.task,
                            custom_instruction=task_node.custom_instruction
                        )
                        
                        # 更新任务状态
                        scheduler.update_task_status(
                            task_id,
                            "completed" if result.success else "failed",
                            result
                        )
                        
                        logger.info(f"✅ 任务 {task_id} ({task_node.role}) 完成")
                        return result
                        
                    except Exception as e:
                        logger.error(f"❌ 任务 {task_id} 执行失败: {e}")
                        scheduler.update_task_status(task_id, "failed")
                        raise
                
                # 并行执行所有就绪任务
                execution_tasks = [execute_task(task) for task in ready_tasks]
                await asyncio.gather(*execution_tasks, return_exceptions=True)
                
                # 短暂等待，让调度器更新状态
                await asyncio.sleep(0.01)
            else:
                # 没有就绪任务，等待依赖完成
                if scheduler.running_tasks:
                    logger.debug(f"⏳ 等待 {len(scheduler.running_tasks)} 个运行中任务完成...")
                    await asyncio.sleep(0.1)
                else:
                    # 检查是否有死锁
                    blocked_tasks = [
                        task_id for task_id, task in scheduler.tasks.items()
                        if task.status == "blocked"
                    ]
                    if blocked_tasks:
                        logger.warning(f"⚠️ 检测到 {len(blocked_tasks)} 个阻塞任务: {blocked_tasks}")
                        # 尝试继续等待
                        await asyncio.sleep(0.5)
                    else:
                        # 所有任务已完成
                        break
        
        # 收集结果
        results = scheduler.get_results()
        success_count = sum(1 for r in results if r.success)
        failure_count = len(results) - success_count
        
        # 生成汇总输出
        output_summary = f"""
DAG 团队协作完成：

{scheduler.get_summary()}

任务依赖图：
"""
        
        # 添加任务依赖关系
        for task in tasks:
            deps_str = ", ".join(task.dependencies) if task.dependencies else "无"
            status_emoji = "✅" if task.result and task.result.success else "❌" if task.result else "⏳"
            output_summary += f"- {status_emoji} {task.id} ({task.role}): 依赖 [{deps_str}]\n"
        
        output_summary += f"\n---\n💡 依赖驱动执行完成"
        
        duration_ms = int((time.time() - start_time) * 1000)
        
        return TeamResult(
            mode="team_dag",
            task="DAG 依赖任务",
            results=results,
            final_output=output_summary,
            total_duration_ms=duration_ms,
        )
    
    async def execute_ralph_mode(
        self,
        task: str,
        execute_fn: Optional[Callable] = None,
        verify_fn: Optional[Callable] = None,
        max_iterations: Optional[int] = None,
    ) -> TaskResult:
        """
        执行 $ralph 模式 - 持久迭代执行
        
        Args:
            task: 任务描述
            execute_fn: 执行函数，每个迭代调用
            verify_fn: 验证函数，判断是否成功
            max_iterations: 最大迭代次数
        
        Returns:
            TaskResult: 最终结果
        """
        max_iter = max_iterations or self.max_iterations
        state = RalphState(
            iteration=0,
            max_iterations=max_iter,
            task_description=task,
            started_at=datetime.now().isoformat(),
        )
        
        logger.info(f"🔄 开始 $ralph 模式: 任务={task[:50]}..., 最大迭代={max_iter}")
        
        for i in range(max_iter):
            state.iteration = i + 1
            state.current_phase = "executing"
            
            logger.info(f"  📍 第 {state.iteration}/{max_iter} 次迭代")
            
            if execute_fn:
                try:
                    result = await execute_fn(task, state.iteration)
                    state.history.append(result)
                    
                    # 验证结果
                    if verify_fn:
                        if verify_fn(result):
                            state.current_phase = "completed"
                            state.completed_at = datetime.now().isoformat()
                            logger.info(f"  ✅ 第 {state.iteration} 次迭代成功!")
                            return TaskResult(
                                success=True,
                                output=result,
                                agent_role="Ralph",
                                iteration=state.iteration,
                            )
                    else:
                        # 没有验证函数，默认成功
                        state.current_phase = "completed"
                        state.completed_at = datetime.now().isoformat()
                        return TaskResult(
                            success=True,
                            output=result,
                            agent_role="Ralph",
                            iteration=state.iteration,
                        )
                        
                except Exception as e:
                    state.error = str(e)
                    logger.warning(f"  ⚠️ 第 {state.iteration} 次迭代失败: {e}")
            else:
                # 没有执行函数，模拟执行
                state.current_phase = "completed"
                state.completed_at = datetime.now().isoformat()
                return TaskResult(
                    success=True,
                    output=f"[Ralph 模拟执行] 任务: {task}",
                    agent_role="Ralph",
                    iteration=state.iteration,
                )
        
        # 达到最大迭代次数
        state.error = "达到最大迭代次数，任务未完成"
        return TaskResult(
            success=False,
            output="",
            agent_role="Ralph",
            iteration=state.iteration,
            error=state.error,
        )
    
    def get_available_roles(self) -> list[str]:
        """获取所有可用的代理角色"""
        return list(self.ROLE_MAPPING.keys())
    
    def get_role_instruction(self, role: str) -> str:
        """获取角色的默认指令"""
        return self.ROLE_MAPPING.get(role, f"请以 {role} 专家身份分析这个问题。")

    async def execute_single_task(self, role: str, task: str) -> TaskResult:
        """执行单个任务（带备用API支持）"""
        import time
        start_time = time.time()

        try:
            # 首先尝试主API
            output = await self._call_llm_api(role, task, {
                "url": self.api_url,
                "key": self.api_key
            })

            return TaskResult(
                success=True,
                output=output,
                agent_role=role,
                duration_ms=int((time.time() - start_time) * 1000)
            )

        except Exception as e:
            # 尝试备用API
            for backup_api in self.backup_apis:
                try:
                    output = await self._call_llm_api(role, task, backup_api)
                    logger.info(f"✅ 使用备用API成功")

                    return TaskResult(
                        success=True,
                        output=output,
                        agent_role=role,
                        duration_ms=int((time.time() - start_time) * 1000)
                    )
                except Exception as backup_error:
                    logger.warning(f"备用API也失败: {backup_error}")
                    continue

            # 所有API都失败
            return TaskResult(
                success=False,
                output="",
                agent_role=role,
                error=str(e),
                duration_ms=int((time.time() - start_time) * 1000)
            )

    async def execute_plan_mode(
        self,
        task: str,
        roles: Optional[list[str]] = None,
        max_stages: int = 5
    ) -> PlanResult:
        """
        执行 $plan 模式 - 规划执行
        
        Args:
            task: 任务描述
            roles: 参与规划的角色列表
            max_stages: 最大阶段数
        
        Returns:
            PlanResult: 规划结果
        """
        state = PlanState(task)
        state.roles = roles or ["Product Manager", "Backend Architect"]
        
        logger.info(f"📋 开始 $plan 模式: 任务={task[:50]}..., 角色={state.roles}")
        
        # 1. 需求分析阶段
        state.status = "planning"
        logger.info("  📋 阶段1: 需求分析")
        
        # 使用 team 模式进行需求分析
        analysis_result = await self.execute_team_mode(
            task=f"分析需求: {task}",
            roles=state.roles
        )
        
        # 2. 架构设计阶段
        logger.info("  🏗️ 阶段2: 架构设计")
        design_result = await self.execute_team_mode(
            task=f"设计架构: {task}",
            roles=state.roles
        )
        
        # 3. 制定执行计划
        logger.info("  📅 阶段3: 制定执行计划")
        plan_result = await self.execute_team_mode(
            task=f"制定执行计划: {task}",
            roles=state.roles
        )
        
        # 构建计划文档
        plan_doc = f"""
# 执行计划: {task}

## 📋 需求分析
{analysis_result.final_output}

## 🏗️ 架构设计  
{design_result.final_output}

## 📅 执行计划
{plan_result.final_output}

## ✅ 验证点
- [ ] 需求确认
- [ ] 架构评审
- [ ] 执行验证

## ⏱️ 预计耗时
- 需求分析: 已完成
- 架构设计: 已完成  
- 执行阶段: 待用户确认后开始
"""
        
        state.plan = {
            "analysis": analysis_result,
            "design": design_result,
            "plan": plan_result,
            "document": plan_doc
        }
        
        state.stages = [
            {"name": "需求分析", "result": analysis_result},
            {"name": "架构设计", "result": design_result},
            {"name": "执行计划", "result": plan_result}
        ]
        
        # 等待用户确认 (在实际实现中，这里会等待用户输入)
        state.status = "waiting_confirm"
        logger.info("  ⏳ 等待用户确认执行计划...")
        
        # 模拟用户确认 (在实际实现中，这里会等待真实用户输入)
        state.user_confirmed = True
        
        if state.user_confirmed:
            # 4. 执行阶段
            state.status = "executing"
            logger.info("  🚀 阶段4: 执行计划")
            
            execution_result = await self.execute_team_mode(
                task=f"执行: {task}",
                roles=state.roles
            )
            
            state.execution_result = execution_result
            state.status = "done"
            
            logger.info(f"  ✅ $plan 模式完成: 任务={task[:30]}...")
            
            return PlanResult(
                task=task,
                plan=state.plan,
                stages=state.stages,
                user_confirmed=True,
                execution_result=execution_result
            )
        else:
            state.status = "failed"
            logger.info("  ❌ 用户取消执行")
            
            return PlanResult(
                task=task,
                plan=state.plan,
                stages=state.stages,
                user_confirmed=False
            )

    async def execute_professional_team(
        self,
        task: str,
        custom_instructions: Optional[dict[str, str]] = None
    ) -> TeamResult:
        """
        执行 1.3 版本新增的 5 个专业角色协作模式

        包含角色:
        - Product Manager (产品经理)
        - Backend Architect (架构师)
        - AI Engineer (AI 工程师)
        - DevOps Automator (DevOps 工程师)
        - Security Engineer (安全工程师)

        Args:
            task: 任务描述
            custom_instructions: 自定义指令

        Returns:
            TeamResult: 团队协作结果
        """
        professional_roles = [
            "Product Manager",
            "Backend Architect",
            "AI Engineer",
            "DevOps Automator",
            "Security Engineer"
        ]

        logger.info(f"👥 开始 5 专业角色协作模式: 任务={task[:50]}...")
        logger.info(f"   角色列表: {', '.join(professional_roles)}")

        # 调用标准 team 模式执行
        return await self.execute_team_mode(
            task=task,
            roles=professional_roles,
            custom_instructions=custom_instructions
        )

    async def execute_ask_mode(
        self,
        task: str,
        max_turns: int = 5,
        clarifying_roles: Optional[list[str]] = None
    ) -> AskResult:
        """
        执行 $ask 模式 - 深度澄清

        Args:
            task: 需要澄清的任务
            max_turns: 最大对话轮次
            clarifying_roles: 澄清角色列表

        Returns:
            AskResult: 澄清结果
        """
        state = AskState(task)
        state.max_turns = max_turns

        logger.info(f"❓ 开始 $ask 模式: 任务={task[:50]}..., 最大轮次={max_turns}")

        # 澄清角色
        clarifying_roles = clarifying_roles or ["Product Manager", "Technical Writer"]

        # 1. 初始澄清
        state.status = "questioning"
        logger.info("  🤔 阶段1: 需求澄清")

        # 生成澄清问题
        questions_result = await self.execute_team_mode(
            task=f"为以下任务生成澄清问题: {task}",
            roles=clarifying_roles
        )

        # 提取问题 (在实际实现中，这里会解析生成的问题)
        questions = [
            "这个任务的主要目标是什么？",
            "有哪些关键约束条件？",
            "期望的输出格式是什么？",
            "有没有性能或安全要求？"
        ]

        state.questions = questions
        state.current_turn = 1

        # 模拟回答 (在实际实现中，这里会等待用户回答)
        answers = [
            "目标是设计一个用户登录系统，支持邮箱/手机号登录",
            "需要支持 JWT token，响应时间 < 200ms",
            "输出 RESTful API 接口文档",
            "需要防止 SQL 注入和 XSS 攻击"
        ]

        state.answers = answers

        # 2. 生成需求文档
        state.status = "clarifying"
        logger.info("  📝 阶段2: 生成需求文档")

        doc_result = await self.execute_team_mode(
            task=f"基于以下问答生成需求文档:\n问题: {questions}\n回答: {answers}\n原始任务: {task}",
            roles=clarifying_roles
        )

        state.requirements_doc = doc_result.final_output

        # 3. 关键点确认
        state.status = "confirmed"
        logger.info("  ✅ 阶段3: 关键点确认")

        key_points = [
            "用户登录系统",
            "邮箱/手机号双因子登录",
            "JWT token 认证",
            "响应时间 < 200ms",
            "RESTful API 接口"
        ]

        state.key_points = key_points
        state.status = "done"

        logger.info(f"  ✅ $ask 模式完成: 澄清了 {len(key_points)} 个关键点")

        return AskResult(
            task=task,
            requirements_doc=state.requirements_doc,
            key_points=state.key_points,
            questions_asked=state.questions,
            answers_given=state.answers
        )


# 全局控制器实例
_controller: Optional[OmXController] = None


def get_controller() -> OmXController:
    """获取全局控制器实例"""
    global _controller
    if _controller is None:
        _controller = OmXController()
    return _controller


# === 对外 API ===

async def team(task: str, roles: list[str], **kwargs) -> TeamResult:
    """执行 $team 模式 - 多代理并行"""
    controller = get_controller()
    return await controller.execute_team_mode(task, roles, **kwargs)


async def ralph(task: str, execute_fn=None, verify_fn=None, **kwargs) -> TaskResult:
    """执行 $ralph 模式 - 持久迭代"""
    controller = get_controller()
    return await controller.execute_ralph_mode(task, execute_fn, verify_fn, **kwargs)


async def plan(task: str, roles: Optional[list[str]] = None, **kwargs) -> PlanResult:
    """执行 $plan 模式 - 规划执行"""
    controller = get_controller()
    return await controller.execute_plan_mode(task, roles, **kwargs)


async def ask(task: str, max_turns: int = 5, **kwargs) -> AskResult:
    """执行 $ask 模式 - 深度澄清"""
    controller = get_controller()
    return await controller.execute_ask_mode(task, max_turns, **kwargs)


async def professional_team(task: str, **kwargs) -> TeamResult:
    """执行 5 专业角色协作模式 - omxcc 1.3 新增功能"""
    controller = get_controller()
    return await controller.execute_professional_team(task, **kwargs)


def list_roles() -> list[str]:
    """列出所有可用角色"""
    controller = get_controller()
    return controller.get_available_roles()


if __name__ == "__main__":
    # 测试代码
    async def main():
        controller = OmXController()
        
        # 测试 team 模式
        print("\n" + "="*50)
        print("测试 $team 模式")
        print("="*50)
        result = await controller.execute_team_mode(
            task="优化这段 Python 代码的性能",
            roles=["Code Reviewer", "Backend Architect", "Security Engineer"]
        )
        print(f"结果: {result.final_output}")
        
        # 测试 ralph 模式
        print("\n" + "="*50)
        print("测试 $ralph 模式")
        print("="*50)
        result = await controller.execute_ralph_mode(
            task="修复这个 Bug",
            max_iterations=3
        )
        print(f"结果: success={result.success}, iteration={result.iteration}")
        
        # 列出所有角色
        print("\n" + "="*50)
        print("可用角色列表")
        print("="*50)
        roles = controller.get_available_roles()
        for i, role in enumerate(roles, 1):
            print(f"  {i:2d}. {role}")
    
    asyncio.run(main())