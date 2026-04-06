"""
omxcc 基础功能测试
"""
import asyncio
import os
import sys

# 设置 API Key
os.environ['OMX_API_KEY'] = '01237589-30f0-42dd-9bb7-da82f593515b'
os.environ['OMX_MODEL'] = 'minimax-m2.5'

async def test_basic():
    """测试基础功能"""
    print("=" * 50)
    print("omxcc 基础功能测试")
    print("=" * 50)
    
    # 1. 测试导入
    print("\n[1] 测试模块导入...")
    try:
        from omx_controller import OmXController
        print("✅ OmXController 导入成功")
    except Exception as e:
        print(f"❌ 导入失败: {e}")
        return
    
    # 2. 测试初始化
    print("\n[2] 测试初始化...")
    try:
        controller = OmXController()
        print(f"✅ Controller 初始化成功")
        print(f"   - API 已在环境中设置")
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        return
    
    # 3. 测试 API 调用（简单 prompt）
    print("\n[3] 测试 API 调用...")
    print("   (这步可能需要一些时间)")
    try:
        result = await controller.execute_single_task(
            role="助手",
            task="说 hello，然后用一句话介绍自己"
        )
        
        if result.success:
            print("✅ API 调用成功!")
            print(f"   输出: {result.output[:200]}")
        else:
            print(f"❌ API 调用失败: {result.error}")
    except Exception as e:
        print(f"❌ 调用异常: {e}")
        return
    
    print("\n" + "=" * 50)
    print("测试完成!")
    print("=" * 50)

if __name__ == "__main__":
    asyncio.run(test_basic())