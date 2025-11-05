#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试DeepSeek API连接
Test DeepSeek API Connection
"""

import os
import asyncio
from ai_agents import DeepSeekClient


async def test_deepseek_connection():
    """测试DeepSeek API连接"""
    print("🧪 测试DeepSeek API连接...")
    
    try:
        # 检查API密钥
        api_key = os.getenv("DEEPSEEK_API_KEY")
        if not api_key:
            print("❌ 未找到DEEPSEEK_API_KEY环境变量")
            print("请设置环境变量: export DEEPSEEK_API_KEY='your-api-key'")
            return False
        
        print(f"✅ 找到API密钥: {api_key[:8]}...")
        
        # 创建客户端
        client = DeepSeekClient()
        print("✅ DeepSeek客户端创建成功")
        
        # 测试简单对话
        test_messages = [
            {"role": "system", "content": "你是一个测试助手。"},
            {"role": "user", "content": "请回复'连接成功'"}
        ]
        
        print("🔄 发送测试请求...")
        response = await client.chat_completion(test_messages)
        
        print(f"✅ API调用成功!")
        print(f"📝 响应内容: {response}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        return False


async def test_creative_director():
    """测试创意总监智能体"""
    print("\n🎭 测试创意总监智能体...")
    
    try:
        from ai_agents import AICreativeDirectorAgent
        
        agent = AICreativeDirectorAgent()
        print("✅ 创意总监智能体创建成功")
        
        # 测试创意分析
        result = await agent.process({"topic": "测试题材：咖啡厅邂逅"})
        
        print("✅ 创意分析完成!")
        print(f"📋 主题: {result.get('theme', '未知')}")
        print(f"🎬 类型: {result.get('genre', '未知')}")
        print(f"🎯 受众: {result.get('target_audience', '未知')}")
        
        return True
        
    except Exception as e:
        print(f"❌ 创意总监测试失败: {str(e)}")
        return False


async def test_full_pipeline():
    """测试完整的剧本生成流程"""
    print("\n🚀 测试完整剧本生成流程...")
    
    try:
        from ai_agents import AIMultiAgentOrchestrator
        
        orchestrator = AIMultiAgentOrchestrator()
        print("✅ 多智能体协调器创建成功")
        
        # 生成测试剧本
        topic = "测试：深夜便利店的温暖故事"
        print(f"🎬 生成剧本: {topic}")
        
        script = await orchestrator.generate_script(topic)
        
        print("✅ 剧本生成完成!")
        print(f"📋 标题: {script.title}")
        print(f"🎭 主题: {script.theme}")
        print(f"⏱️ 时长: {script.total_duration}秒")
        print(f"👥 角色数: {len(script.characters)}")
        print(f"🎬 场景数: {len(script.scenes)}")
        
        # 保存测试结果
        json_output = orchestrator.export_script(script, "json")
        with open("test_script.json", "w", encoding="utf-8") as f:
            f.write(json_output)
        
        print("💾 测试剧本已保存为: test_script.json")
        
        return True
        
    except Exception as e:
        print(f"❌ 完整流程测试失败: {str(e)}")
        return False


async def main():
    """主测试函数"""
    print("🧪 DeepSeek API 集成测试")
    print("=" * 50)
    
    # 测试1: 基础连接
    test1_result = await test_deepseek_connection()
    
    # 测试2: 智能体功能
    test2_result = await test_creative_director()
    
    # 测试3: 完整流程
    test3_result = await test_full_pipeline()
    
    # 总结
    print("\n📊 测试结果总结:")
    print(f"- 基础连接: {'✅ 通过' if test1_result else '❌ 失败'}")
    print(f"- 智能体功能: {'✅ 通过' if test2_result else '❌ 失败'}")
    print(f"- 完整流程: {'✅ 通过' if test3_result else '❌ 失败'}")
    
    if all([test1_result, test2_result, test3_result]):
        print("\n🎉 所有测试通过! DeepSeek API集成成功!")
    else:
        print("\n⚠️ 部分测试失败，请检查配置和网络连接")


if __name__ == "__main__":
    asyncio.run(main())