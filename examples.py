# -*- coding: utf-8 -*-
"""
AI多智能体剧本生成系统 - 代码示例
AI Multi-Agent Script Generation System - Code Examples

这个文件包含了各种使用场景的代码示例，供开发者参考集成。
实际运行请使用: python run.py --web 或 python run.py --framework
"""

import asyncio
import json
from core.ai_agents import AIMultiAgentOrchestrator


async def basic_usage_example():
    """基础使用示例"""
    # 创建AI协调器
    orchestrator = AIMultiAgentOrchestrator()
    
    # 生成剧本 (推荐使用并行版本)
    script = await orchestrator.generate_script_parallel(
        topic="咖啡厅里的浪漫邂逅",
        progress_callback=lambda msg, agent, detail: print(f"{agent}: {msg}")
    )
    
    # 输出基本信息
    print(f"剧本标题: {script.title}")
    print(f"总时长: {script.total_duration}秒")
    print(f"场景数量: {len(script.scenes)}")
    
    # 导出文件
    json_output = orchestrator.export_script(script, "json")
    markdown_output = orchestrator.export_script(script, "markdown")
    
    return script


async def batch_generation_example():
    """批量生成示例"""
    orchestrator = AIMultiAgentOrchestrator()
    
    topics = [
        "深夜便利店的温暖相遇",
        "办公室新人的成长故事", 
        "图书馆里的安静邂逅"
    ]
    
    results = []
    for topic in topics:
        try:
            script = await orchestrator.generate_script_parallel(topic)
            results.append({"topic": topic, "script": script, "success": True})
        except Exception as e:
            results.append({"topic": topic, "error": str(e), "success": False})
    
    return results


async def with_progress_callback_example():
    """带进度回调的示例"""
    def progress_handler(message, agent_name, detail):
        """自定义进度处理函数"""
        print(f"[{agent_name}] {message}")
        if detail:
            print(f"  详情: {detail}")
    
    orchestrator = AIMultiAgentOrchestrator()
    
    script = await orchestrator.generate_script_parallel(
        topic="校园食堂的友谊故事",
        progress_callback=progress_handler
    )
    
    return script


async def error_handling_example():
    """错误处理示例"""
    orchestrator = AIMultiAgentOrchestrator()
    
    try:
        script = await orchestrator.generate_script_parallel("测试题材")
        return script
    
    except ValueError as e:
        # JSON解析错误
        print(f"AI返回格式错误: {e}")
        
    except RuntimeError as e:
        # AI调用失败
        print(f"AI调用失败: {e}")
        
    except Exception as e:
        # 其他错误
        print(f"未知错误: {e}")
    
    return None


def analyze_script_structure(script):
    """分析剧本结构的示例"""
    print(f"剧本分析:")
    print(f"- 标题: {script.title}")
    print(f"- 主题: {script.theme}")
    print(f"- 类型: {script.genre}")
    print(f"- 总时长: {script.total_duration}秒")
    print(f"- 角色数: {len(script.characters)}")
    print(f"- 场景数: {len(script.scenes)}")
    
    # 角色分析
    print(f"\n角色列表:")
    for char in script.characters:
        print(f"- {char['name']}: {char.get('occupation', '未知职业')}")
    
    # 场景分析
    print(f"\n场景概览:")
    for scene in script.scenes:
        print(f"- 第{scene.scene_number}场: {scene.location} ({scene.duration_seconds}秒)")


def extract_for_ai_tools(script):
    """提取内容用于AI工具的示例"""
    
    # 提取视觉描述用于文生图
    visual_prompts = []
    for scene in script.scenes:
        prompt = f"{scene.visual_description}, {scene.mood}风格, 电影级画质"
        visual_prompts.append({
            "scene_number": scene.scene_number,
            "prompt": prompt,
            "location": scene.location
        })
    
    # 提取对话用于语音合成
    dialogue_data = []
    for scene in script.scenes:
        for dialogue in scene.dialogue:
            dialogue_data.append({
                "scene_number": scene.scene_number,
                "character": dialogue["character"],
                "text": dialogue["line"],
                "emotion": dialogue.get("emotion", scene.mood),
                "action": dialogue.get("action", "")
            })
    
    # 提取场景信息用于文生视频
    video_scenes = []
    for scene in script.scenes:
        video_scenes.append({
            "scene_number": scene.scene_number,
            "visual_description": scene.visual_description,
            "duration": scene.duration_seconds,
            "mood": scene.mood,
            "location": scene.location,
            "characters": scene.characters,
            "dialogue_count": len(scene.dialogue)
        })
    
    return {
        "visual_prompts": visual_prompts,
        "dialogue_data": dialogue_data,
        "video_scenes": video_scenes
    }


async def custom_export_example():
    """自定义导出格式示例"""
    orchestrator = AIMultiAgentOrchestrator()
    script = await orchestrator.generate_script_parallel("测试题材")
    
    # 导出为标准格式
    json_content = orchestrator.export_script(script, "json")
    markdown_content = orchestrator.export_script(script, "markdown")
    
    # 自定义导出格式
    custom_format = {
        "metadata": {
            "title": script.title,
            "theme": script.theme,
            "duration": script.total_duration,
            "created_at": script.created_at
        },
        "characters": [
            {
                "name": char["name"],
                "description": f"{char.get('age', '未知')}岁 {char.get('occupation', '未知职业')}"
            }
            for char in script.characters
        ],
        "scenes": [
            {
                "id": scene.scene_number,
                "setting": f"{scene.location} - {scene.time}",
                "duration": scene.duration_seconds,
                "dialogue": [d["line"] for d in scene.dialogue],
                "visual": scene.visual_description
            }
            for scene in script.scenes
        ]
    }
    
    return custom_format


# 使用示例 (如果直接运行此文件)
if __name__ == "__main__":
    print("这是代码示例文件，不建议直接运行。")
    print("请使用以下命令启动系统:")
    print("- Web界面: python run.py --web")
    print("- 命令行: python run.py --framework") 
    print("- API服务: python run.py --api")
    
    # 如果确实要运行示例
    choice = input("\n是否运行基础示例? (y/n): ")
    if choice.lower() in ['y', 'yes']:
        asyncio.run(basic_usage_example())