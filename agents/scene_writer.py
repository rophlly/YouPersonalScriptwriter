# -*- coding: utf-8 -*-
"""
场景编剧智能体
Scene Writer Agent
"""

import json
from typing import Dict, Any

from .base_agent import BaseAgent
from .prompts import get_prompt


class SceneWriterAgent(BaseAgent):
    """场景编剧智能体"""
    
    def __init__(self):
        system_prompt = get_prompt("scene_writer")
        super().__init__("AI场景编剧", "AI Scene Writer", system_prompt)
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """实现抽象方法 - 兼容旧版本调用"""
        return await self.generate_scene(input_data)
    
    async def generate_scene(self, scene_context: Dict[str, Any]) -> Dict[str, Any]:
        """生成单个场景的详细内容"""
        scene_number = scene_context.get("scene_number", 1)
        scene_outline = scene_context.get("scene_outline", "")
        creative_analysis = scene_context.get("creative_analysis", {})
        character_design = scene_context.get("character_design", {})
        previous_scenes = scene_context.get("previous_scenes", [])
        
        print(f"📝 {self.name} 开始生成第{scene_number}场")
        print(f"📋 场景大纲: {scene_outline}")
        
        # 构建上下文信息
        characters = character_design.get("characters", [])
        main_characters = characters[:2] if len(characters) >= 2 else characters
        
        # 构建前序场景摘要
        previous_summary = ""
        if previous_scenes:
            recent_scenes = previous_scenes[-2:] if len(previous_scenes) > 2 else previous_scenes
            previous_summary = "前序场景摘要:\n"
            for prev_scene in recent_scenes:
                previous_summary += f"第{prev_scene.get('scene_number', 0)}场: {prev_scene.get('scene_purpose', '剧情发展')}\n"
        
        user_prompt = f"""请为以下场景创作详细内容：

场景编号: 第{scene_number}场
场景大纲: {scene_outline}

角色信息: {json.dumps(main_characters, ensure_ascii=False, indent=2)}

整体创意分析: {json.dumps(creative_analysis, ensure_ascii=False, indent=2)}

{previous_summary}

请创作这个场景的详细内容，包括具体的地点描述、自然的对话、生动的动作描述等。
确保场景内容丰富、对话自然、与整体剧情连贯。

返回JSON格式的场景内容。"""
        
        try:
            # AI调用
            response_content = await self.call_ai(
                user_prompt=user_prompt,
                context={
                    "creative_analysis": creative_analysis,
                    "characters": main_characters,
                    "previous_scenes_count": len(previous_scenes)
                }
            )
            
            # 解析JSON响应
            try:
                scene_result = json.loads(self._clean_json_response(response_content))
                print(f"✅ {self.name} JSON解析成功")
                print(f"📍 场景地点: {scene_result.get('location', '未知')}")
                print(f"💬 对话数量: {len(scene_result.get('dialogue', []))}")
            except json.JSONDecodeError as e:
                error_msg = f"AI返回的JSON格式无效: {str(e)}"
                print(f"❌ {self.name} JSON解析失败: {error_msg}")
                print(f"📝 原始响应: {response_content}")
                raise ValueError(f"场景编剧AI生成失败 - {error_msg}")
            
            print(f"📝 {self.name} 第{scene_number}场生成完成\n")
            return scene_result
            
        except Exception as e:
            error_msg = f"场景编剧AI调用失败: {str(e)}"
            print(f"❌ {self.name} 处理失败: {error_msg}")
            self.add_memory({"input": scene_context, "error": str(e)})
            raise RuntimeError(error_msg)