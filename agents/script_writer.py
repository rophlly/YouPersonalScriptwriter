# -*- coding: utf-8 -*-
"""
编剧智能体
Script Writer Agent
"""

import json
from typing import Dict, Any, List

from .base_agent import BaseAgent
from .prompts import get_prompt


class ScriptWriterAgent(BaseAgent):
    """编剧智能体"""
    
    def __init__(self):
        system_prompt = get_prompt("script_writer")
        super().__init__("AI编剧", "AI Script Writer", system_prompt)
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理剧本创作请求"""
        creative_analysis = input_data.get("creative_analysis", {})
        character_design = input_data.get("character_design", {})
        
        theme = creative_analysis.get("theme", "未知主题")
        characters = character_design.get("characters", [])
        scenes_outline = creative_analysis.get("story_structure", {}).get("scenes_outline", [])
        
        print(f"📝 {self.name} 开始创作剧本")
        print(f"📋 主题: {theme}")
        print(f"👥 角色数量: {len(characters)}")
        print(f"🎬 场景数量: {len(scenes_outline)}")
        
        user_prompt = f"""请为以下短剧创作详细的剧本：

创意分析: {json.dumps(creative_analysis, ensure_ascii=False, indent=2)}

角色设计: {json.dumps(character_design, ensure_ascii=False, indent=2)}

请创作完整的剧本，包含所有场景的详细内容。返回JSON格式的剧本结果。"""
        
        try:
            # AI调用
            ai_response = await self.call_ai(user_prompt, {
                "creative_analysis": creative_analysis,
                "character_design": character_design
            })
            
            # 清理响应
            cleaned_response = self._clean_json_response(ai_response)
            
            # 解析JSON响应
            try:
                script_data = json.loads(cleaned_response)
                scenes = script_data.get("scenes", [])
                total_duration = script_data.get("total_duration", 0)
                print(f"✅ {self.name} JSON解析成功")
                print(f"🎬 生成场景数量: {len(scenes)}")
                print(f"⏱️ 总时长: {total_duration} 秒")
            except json.JSONDecodeError as e:
                error_msg = f"AI返回的JSON格式无效: {str(e)}"
                print(f"❌ {self.name} JSON解析失败: {error_msg}")
                print(f"📝 原始响应: {ai_response}")
                raise ValueError(f"编剧AI生成失败 - {error_msg}")
            
            self.add_memory({"input": input_data, "output": script_data})
            print(f"📝 {self.name} 剧本创作完成\n")
            return script_data
            
        except Exception as e:
            error_msg = f"编剧AI调用失败: {str(e)}"
            print(f"❌ {self.name} 处理失败: {error_msg}")
            self.add_memory({"input": input_data, "error": str(e)})
            raise RuntimeError(error_msg)