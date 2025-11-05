# -*- coding: utf-8 -*-
"""
创意总监智能体
Creative Director Agent
"""

import json
from typing import Dict, Any

from .base_agent import BaseAgent
from .prompts import get_prompt


class CreativeDirectorAgent(BaseAgent):
    """创意总监智能体"""
    
    def __init__(self):
        system_prompt = get_prompt("creative_director")
        super().__init__("AI创意总监", "AI Creative Director", system_prompt)
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理创意分析请求"""
        topic = input_data.get("topic", "")
        
        print(f"🎭 {self.name} 开始处理题材: {topic}")
        
        user_prompt = f"""请分析以下短剧题材，提供完整的创意分析：

题材: {topic}

请提供详细的创意分析，包括主题提取、类型确定、结构规划等。返回JSON格式的分析结果。"""
        
        try:
            # AI调用
            ai_response = await self.call_ai(user_prompt, {"topic": topic})
            
            # 解析JSON响应
            try:
                creative_analysis = json.loads(self._clean_json_response(ai_response))
                print(f"✅ {self.name} JSON解析成功")
                print(f"📊 分析结果: 主题={creative_analysis.get('theme', '未知')}, 类型={creative_analysis.get('genre', '未知')}")
            except json.JSONDecodeError as e:
                error_msg = f"AI返回的JSON格式无效: {str(e)}"
                print(f"❌ {self.name} JSON解析失败: {error_msg}")
                print(f"📝 原始响应: {ai_response}")
                raise ValueError(f"创意总监AI生成失败 - {error_msg}")
            
            self.add_memory({"input": topic, "analysis": creative_analysis})
            print(f"🎯 {self.name} 处理完成\n")
            return creative_analysis
            
        except Exception as e:
            error_msg = f"创意总监AI调用失败: {str(e)}"
            print(f"❌ {self.name} 处理失败: {error_msg}")
            self.add_memory({"input": topic, "error": str(e)})
            raise RuntimeError(error_msg)