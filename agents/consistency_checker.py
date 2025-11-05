# -*- coding: utf-8 -*-
"""
一致性检查智能体
Consistency Checker Agent
"""

import json
from typing import Dict, Any, List

from .base_agent import BaseAgent
from .prompts import get_prompt


class ConsistencyCheckerAgent(BaseAgent):
    """一致性检查智能体"""
    
    def __init__(self):
        system_prompt = get_prompt("consistency_checker")
        super().__init__("AI一致性检查", "AI Consistency Checker", system_prompt)
    
    async def check_consistency(self, all_scenes: List[Dict[str, Any]], 
                              creative_analysis: Dict[str, Any], 
                              character_design: Dict[str, Any]) -> Dict[str, Any]:
        """检查剧本一致性"""
        print(f"🔍 {self.name} 开始检查剧本一致性")
        print(f"📋 检查场景数量: {len(all_scenes)}")
        
        user_prompt = f"""请检查以下短剧的一致性：

创意分析: {json.dumps(creative_analysis, ensure_ascii=False, indent=2)}

角色设计: {json.dumps(character_design, ensure_ascii=False, indent=2)}

所有场景: {json.dumps(all_scenes, ensure_ascii=False, indent=2)}

请检查以下方面的一致性：
1. 剧情逻辑：前后场景的因果关系是否合理
2. 角色一致性：角色的性格、动机、行为是否前后一致
3. 视觉连贯：场景描述、视觉风格是否统一
4. 对话风格：各角色的语言特色是否保持一致
5. 情感发展：情感变化是否自然流畅

请指出具体的问题并提供改进建议。"""
        
        try:
            # AI调用
            response_content = await self.call_ai(
                user_prompt=user_prompt,
                context={
                    "scenes_count": len(all_scenes),
                    "characters_count": len(character_design.get('characters', [])),
                    "theme": creative_analysis.get('theme', '')
                }
            )
            
            # 解析JSON响应
            try:
                consistency_result = json.loads(self._clean_json_response(response_content))
                print(f"✅ {self.name} JSON解析成功")
                overall_score = consistency_result.get("consistency_analysis", {}).get("overall_score", 0)
                print(f"📊 整体一致性评分: {overall_score}/100")
                
                # 显示主要问题
                adjustments = consistency_result.get("recommended_adjustments", [])
                if adjustments:
                    print(f"⚠️ 发现 {len(adjustments)} 个需要调整的地方")
                    for adj in adjustments[:3]:  # 显示前3个
                        print(f"   第{adj.get('scene_number', 0)}场: {adj.get('issue', '')[:50]}...")
                else:
                    print(f"✅ 未发现明显的一致性问题")
                    
            except json.JSONDecodeError as e:
                error_msg = f"AI返回的JSON格式无效: {str(e)}"
                print(f"❌ {self.name} JSON解析失败: {error_msg}")
                print(f"📝 原始响应: {response_content}")
                raise ValueError(f"一致性检查AI生成失败 - {error_msg}")
            
            print(f"🔍 {self.name} 一致性检查完成\n")
            return consistency_result
            
        except Exception as e:
            error_msg = f"一致性检查AI调用失败: {str(e)}"
            print(f"❌ {self.name} 处理失败: {error_msg}")
            self.add_memory({"input": {"scenes_count": len(all_scenes)}, "error": str(e)})
            raise RuntimeError(error_msg)
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """实现抽象方法 - 兼容旧版本调用"""
        return await self.check_consistency(
            input_data.get("scenes", []),
            input_data.get("creative_analysis", {}),
            input_data.get("character_design", {})
        )