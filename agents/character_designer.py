# -*- coding: utf-8 -*-
"""
角色设计师智能体
Character Designer Agent
"""

import json
from typing import Dict, Any

from .base_agent import BaseAgent
from .prompts import get_prompt


class CharacterDesignerAgent(BaseAgent):
    """角色设计师智能体"""
    
    def __init__(self):
        system_prompt = get_prompt("character_designer")
        super().__init__("AI角色设计师", "AI Character Designer", system_prompt)
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理角色设计请求"""
        creative_analysis = input_data.get("creative_analysis", {})
        theme = creative_analysis.get("theme", "未知主题")
        genre = creative_analysis.get("genre", "drama")
        target_audience = creative_analysis.get("target_audience", "18-35岁观众")
        
        print(f"👥 {self.name} 开始设计角色")
        print(f"📋 基于主题: {theme}")
        
        user_prompt = f"""请为以下短剧创意设计角色群像：

创意分析: {json.dumps(creative_analysis, ensure_ascii=False, indent=2)}

请创建3-5个主要角色，确保角色之间有丰富的关系网络和戏剧冲突。
返回JSON格式的角色设计结果。"""
        
        try:
            # AI调用
            ai_response = await self.call_ai(user_prompt, {"creative_analysis": creative_analysis})
            
            # 解析JSON响应
            try:
                character_design = json.loads(self._clean_json_response(ai_response))
                print(f"✅ {self.name} JSON解析成功")
                characters = character_design.get("characters", [])
                print(f"👤 创建角色数量: {len(characters)}")
                for char in characters:  # 显示所有角色
                    name = char.get('name', '未知')
                    age = char.get('age', '未知')
                    occupation = char.get('occupation', '未知职业')
                    print(f"   - {name} ({age}岁): {occupation}")
            except json.JSONDecodeError as e:
                error_msg = f"AI返回的JSON格式无效: {str(e)}"
                print(f"❌ {self.name} JSON解析失败: {error_msg}")
                print(f"📝 原始响应: {ai_response}")
                raise ValueError(f"角色设计师AI生成失败 - {error_msg}")
            
            self.add_memory({"input": creative_analysis, "output": character_design})
            print(f"🎭 {self.name} 角色设计完成\n")
            return character_design
            
        except Exception as e:
            error_msg = f"角色设计师AI调用失败: {str(e)}"
            print(f"❌ {self.name} 处理失败: {error_msg}")
            self.add_memory({"input": creative_analysis, "error": str(e)})
            raise RuntimeError(error_msg)