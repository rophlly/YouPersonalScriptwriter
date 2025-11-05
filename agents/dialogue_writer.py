# -*- coding: utf-8 -*-
"""
对话编剧智能体
Dialogue Writer Agent
"""

import json
from typing import Dict, Any

from .base_agent import BaseAgent
from .prompts import get_prompt


class DialogueWriterAgent(BaseAgent):
    """对话编剧智能体"""
    
    def __init__(self):
        system_prompt = get_prompt("dialogue_writer")
        super().__init__("AI对话编剧", "AI Dialogue Writer", system_prompt)
    
    async def enhance_scene_dialogue(self, scene_data: Dict[str, Any], scene_context: Dict[str, Any]) -> Dict[str, Any]:
        """优化单个场景的对话"""
        scene_number = scene_data.get("scene_number", 1)
        dialogue = scene_data.get("dialogue", [])
        
        print(f"💬 {self.name} 开始优化第{scene_number}场对话")
        print(f"📝 原始对话数量: {len(dialogue)}")
        
        user_prompt = f"""请优化以下场景的对话内容：

场景信息: {json.dumps(scene_data, ensure_ascii=False, indent=2)}

场景上下文: {json.dumps(scene_context, ensure_ascii=False, indent=2)}

请优化对话的自然度、表演性和情感表达，返回JSON格式的优化结果。"""
        
        try:
            # AI调用
            ai_response = await self.call_ai(user_prompt, {
                "scene_data": scene_data,
                "scene_context": scene_context
            })
            
            # 解析JSON响应
            try:
                dialogue_result = json.loads(self._clean_json_response(ai_response))
                print(f"✅ {self.name} JSON解析成功")
                enhanced_lines = dialogue_result.get("enhanced_dialogues", [{}])[0].get("enhanced_lines", [])
                print(f"💬 优化对话数量: {len(enhanced_lines)}")
            except json.JSONDecodeError as e:
                error_msg = f"AI返回的JSON格式无效: {str(e)}"
                print(f"❌ {self.name} JSON解析失败: {error_msg}")
                print(f"📝 原始响应: {ai_response}")
                raise ValueError(f"对话编剧AI生成失败 - {error_msg}")
            
            print(f"💬 {self.name} 第{scene_number}场对话优化完成\n")
            return dialogue_result
            
        except Exception as e:
            error_msg = f"对话编剧AI调用失败: {str(e)}"
            print(f"❌ {self.name} 处理失败: {error_msg}")
            self.add_memory({"input": scene_data, "error": str(e)})
            raise RuntimeError(error_msg)
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理对话优化请求 - 兼容旧版本调用"""
        error_msg = "批量对话优化已废弃，请使用逐场景对话优化方法 enhance_scene_dialogue"
        print(f"❌ {self.name} {error_msg}")
        raise NotImplementedError(error_msg)