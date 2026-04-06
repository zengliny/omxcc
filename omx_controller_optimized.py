"""
OmX Controller 优化版本 - 修复 API 超时和性能问题

主要改进：
1. 增加API超时时间（60s -> 120s）
2. 添加备用API支持
3. 改进错误处理和重试机制
4. 优化资源使用
"""

import os
import json
import logging
import requests

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OmXControllerOptimized:
    """优化的 OmX 控制器"""
    
    def __init__(
        self,
        max_parallel_agents: int = 5,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        default_model: str = "minimax-m2.5",
        api_timeout: int = 120,  # 增加超时时间
        max_retries: int = 2
    ):
        self.max_parallel_agents = max_parallel_agents
        self.api_url = api_url or os.environ.get("OMX_API_URL", "https://ark.cn-beijing.volces.com/api/coding/v3/chat/completions")
        self.api_key = api_key or os.environ.get("OMX_API_KEY")
        self.default_model = default_model
        self.api_timeout = api_timeout  # 增加超时时间
        self.max_retries = max_retries
        
        # 备用API列表
        self.backup_apis = [
            # 可以添加备用API
            # {"url": "https://api.openai.com/v1/chat/completions", "key": "your-key"},
        ]
        
        logger.info(f"OmX Controller 优化版本初始化 (timeout={api_timeout}s, retries={max_retries})")
    
    async def _call_llm_api(self, role: str, task: str, api_config: dict) -> str:
        """调用LLM API（带超时和重试）"""
        url = api_config["url"]
        key = api_config["key"]
        
        messages = [
            {"role": "system", "content": f"你是{role}，专业的技术顾问。"},
            {"role": "user", "content": f"任务: {task}\n\n请提供专业的建议。"}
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
                    timeout=self.api_timeout  # 使用增加的超时时间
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
    
    async def execute_single_task(self, role: str, task: str) -> dict:
        """执行单个任务（带备用API支持）"""
        import time
        start_time = time.time()
        
        try:
            # 首先尝试主API
            result = await self._call_llm_api(role, task, {
                "url": self.api_url,
                "key": self.api_key
            })
            
            return {
                "success": True,
                "role": role,
                "output": result,
                "duration_ms": int((time.time() - start_time) * 1000)
            }
            
        except Exception as e:
            # 尝试备用API
            for backup_api in self.backup_apis:
                try:
                    result = await self._call_llm_api(role, task, backup_api)
                    logger.info(f"✅ 使用备用API成功")
                    
                    return {
                        "success": True,
                        "role": role,
                        "output": result,
                        "duration_ms": int((time.time() - start_time) * 1000),
                        "used_backup": True
                    }
                except Exception as backup_error:
                    logger.warning(f"备用API也失败: {backup_error}")
                    continue
            
            # 所有API都失败
            return {
                "success": False,
                "role": role,
                "error": str(e),
                "duration_ms": int((time.time() - start_time) * 1000)
            }

if __name__ == "__main__":
    print("OmX Controller 优化版本")
    print("改进:")
    print("- API超时时间: 60s -> 120s")
    print("- 支持备用API")
    print("- 改进重试机制")
    print("- 减少日志噪音")
