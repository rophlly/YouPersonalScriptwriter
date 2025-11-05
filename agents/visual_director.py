# -*- coding: utf-8 -*-
"""
视觉导演智能体
Visual Director Agent
"""

import json
from typing import Dict, Any, List

from .base_agent import BaseAgent
from .prompts import get_prompt


class VisualDirectorAgent(BaseAgent):
    """视觉导演智能体"""
    
    def __init__(self):
        system_prompt = get_prompt("visual_director")
        super().__init__("AI视觉导演", "AI Visual Director", system_prompt)
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理视觉指导请求"""
        scenes = input_data.get("scenes", [])
        creative_analysis = input_data.get("creative_analysis", {})
        character_design = input_data.get("character_design", {})
        
        print(f"🎥 {self.name} 开始设计视觉指导")
        print(f"🎬 场景数量: {len(scenes)}")
        
        user_prompt = f"""请为以下短剧场景提供专业的视觉指导：

创意分析: {json.dumps(creative_analysis, ensure_ascii=False, indent=2)}

角色设计: {json.dumps(character_design, ensure_ascii=False, indent=2)}

场景列表: {json.dumps(scenes, ensure_ascii=False, indent=2)}

请为每个场景提供详细的视觉指导，包括镜头设计、灯光、色彩、构图等。
返回JSON格式的视觉指导结果。"""
        
        try:
            # AI调用
            ai_response = await self.call_ai(user_prompt, {
                "scenes_count": len(scenes),
                "creative_analysis": creative_analysis,
                "character_design": character_design
            })
            
            # 解析JSON响应
            try:
                visual_guidance = json.loads(self._clean_json_response(ai_response))
                print(f"✅ {self.name} JSON解析成功")
                guidance_list = visual_guidance.get("visual_guidance", [])
                print(f"🎥 生成视觉指导数量: {len(guidance_list)}")
            except json.JSONDecodeError as e:
                error_msg = f"AI返回的JSON格式无效: {str(e)}"
                print(f"❌ {self.name} JSON解析失败: {error_msg}")
                print(f"📝 原始响应: {ai_response}")
                raise ValueError(f"视觉导演AI生成失败 - {error_msg}")
            
            self.add_memory({"input": input_data, "output": visual_guidance})
            print(f"🎥 {self.name} 视觉指导完成\n")
            return visual_guidance
            
        except Exception as e:
            error_msg = f"视觉导演AI调用失败: {str(e)}"
            print(f"❌ {self.name} 处理失败: {error_msg}")
            self.add_memory({"input": input_data, "error": str(e)})
            raise RuntimeError(error_msg)
    
    async def design_scene_visual(self, scene_data: Dict[str, Any], scene_context: Dict[str, Any]) -> Dict[str, Any]:
        """为单个场景设计视觉指导"""
        scene_number = scene_data.get("scene_number", 1)
        
        print(f"🎥 {self.name} 开始设计第{scene_number}场视觉")
        
        user_prompt = f"""请为以下场景提供专业的视觉指导：

场景信息: {json.dumps(scene_data, ensure_ascii=False, indent=2)}

场景上下文: {json.dumps(scene_context, ensure_ascii=False, indent=2)}

请提供详细的视觉指导，包括镜头设计、灯光、色彩、构图等。
返回JSON格式的视觉指导结果。"""
        
        try:
            # AI调用
            ai_response = await self.call_ai(user_prompt, {
                "scene_data": scene_data,
                "scene_context": scene_context
            })
            
            # 解析JSON响应
            try:
                visual_result = json.loads(self._clean_json_response(ai_response))
                print(f"✅ {self.name} JSON解析成功")
                print(f"🎥 第{scene_number}场视觉指导完成")
            except json.JSONDecodeError as e:
                error_msg = f"AI返回的JSON格式无效: {str(e)}"
                print(f"❌ {self.name} JSON解析失败: {error_msg}")
                print(f"📝 原始响应: {ai_response}")
                raise ValueError(f"视觉导演AI生成失败 - {error_msg}")
            
            print(f"🎥 {self.name} 第{scene_number}场视觉设计完成\n")
            return visual_result
            
        except Exception as e:
            error_msg = f"视觉导演AI调用失败: {str(e)}"
            print(f"❌ {self.name} 处理失败: {error_msg}")
            self.add_memory({"input": scene_data, "error": str(e)})
            raise RuntimeError(error_msg)