"""
基于DeepSeek大模型的多智能体协作短剧剧本生成系统
AI-Powered Multi-Agent Script Generation System with DeepSeek Integration
"""

import asyncio
import json
import os
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from abc import ABC, abstractmethod
from datetime import datetime
from openai import OpenAI
from token_usage_log import TokenUsageLogger
from config import Config


@dataclass
class ScriptScene:
    """剧本场景数据结构"""
    scene_number: int
    location: str
    time: str
    characters: List[str]
    dialogue: List[Dict[str, str]]  # [{"character": "角色名", "line": "台词", "action": "动作描述"}]
    visual_description: str
    mood: str
    duration_seconds: int
    # 新增字段
    scene_purpose: str = ""  # 场景在剧情中的作用
    emotional_arc: str = ""  # 情感变化弧线
    continuity_notes: str = ""  # 连贯性说明
    dialogue_analysis: str = ""  # 对话分析


@dataclass
class ScriptOutput:
    """完整剧本输出结构"""
    title: str
    theme: str
    genre: str
    total_duration: int
    characters: List[Dict[str, str]]  # [{"name": "角色名", "description": "角色描述"}]
    scenes: List[ScriptScene]
    visual_style: str
    created_at: str


class DeepSeekClient:
    """DeepSeek API 客户端 - 使用OpenAI SDK"""
    
    def __init__(self, api_key: str = None, base_url: str = "https://api.deepseek.com"):
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        self.base_url = base_url
        
        if not self.api_key:
            raise ValueError("DeepSeek API key is required. Set DEEPSEEK_API_KEY environment variable or pass api_key parameter.")
        
        # 初始化OpenAI客户端，指向DeepSeek API
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
    
    async def chat_completion(self, messages: List[Dict[str, str]], model: str = "deepseek-chat", **kwargs) -> str:
        """调用 DeepSeek Chat API"""
        print(f"🔄 开始调用DeepSeek API...")
        print(f"📋 模型: {model}")
        print(f"🌡️ 温度: {kwargs.get('temperature', 0.7)}")
        print(f"📏 最大Token: {kwargs.get('max_tokens', Config.MAX_TOKENS)}")
        print(f"💬 消息数量: {len(messages)}")
        
        # 打印消息内容（截断过长的内容）
        for i, msg in enumerate(messages):
            role = msg.get("role", "unknown")
            content = msg.get("content", "")
            if len(content) > 200:
                content_preview = content[:200] + "..."
            else:
                content_preview = content
            print(f"   消息{i+1} [{role}]: {content_preview}")
        
        try:
            print("⏳ 发送请求到DeepSeek API...")
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=kwargs.get("temperature", 0.7),
                max_tokens=kwargs.get("max_tokens", Config.MAX_TOKENS),
                stream=False
            )
            
            response_content = response.choices[0].message.content
            response_length = len(response_content)
            
            print(f"✅ API调用成功!")
            print(f"📊 响应长度: {response_length} 字符")
            
            # 安全地获取token使用量
            try:
                usage = getattr(response, 'usage', None)
                if usage:
                    total_tokens = getattr(usage, 'total_tokens', 0)
                    prompt_tokens = getattr(usage, 'prompt_tokens', 0)
                    completion_tokens = getattr(usage, 'completion_tokens', 0)
                    print(f"💰 Token使用: {total_tokens} (输入:{prompt_tokens}, 输出:{completion_tokens})")
                    
                    # 返回token使用信息供上层记录
                    return response_content, {
                        "total_tokens": total_tokens,
                        "prompt_tokens": prompt_tokens,
                        "completion_tokens": completion_tokens
                    }
                else:
                    print(f"💰 Token使用: 未知")
                    return response_content, None
            except Exception as e:
                print(f"💰 Token使用: 获取失败 ({str(e)})")
                return response_content, None
            
            # 打印响应内容预览
            if response_length > 300:
                response_preview = response_content[:300] + "..."
            else:
                response_preview = response_content
            print(f"📝 响应预览: {response_preview}")
            
            # 如果没有usage信息，只返回内容
            return response_content, None
            
        except Exception as e:
            print(f"❌ DeepSeek API调用失败: {str(e)}")
            raise Exception(f"DeepSeek API 调用失败: {str(e)}")


class AIBaseAgent(ABC):
    """基于AI的智能体基类"""
    
    def __init__(self, name: str, role: str, system_prompt: str):
        self.name = name
        self.role = role
        self.system_prompt = system_prompt
        self.memory: List[Dict] = []
        self.client = DeepSeekClient()
        print(f"✅ {name} 已连接到 DeepSeek API")
    
    @abstractmethod
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理输入数据并返回结果"""
        pass
    
    async def call_ai(self, user_prompt: str, context: Dict[str, Any] = None) -> str:
        """调用AI模型"""
        print(f"\n🤖 {self.name} 开始AI调用")
        print(f"📝 用户提示长度: {len(user_prompt)} 字符")
        
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        # 添加上下文信息
        if context:
            context_str = f"上下文信息: {json.dumps(context, ensure_ascii=False, indent=2)}"
            messages.append({"role": "user", "content": context_str})
            print(f"📋 上下文信息长度: {len(context_str)} 字符")
        
        print(f"📨 总消息数: {len(messages)}")
        
        try:
            start_time = time.time()
            
            response_data = await self.client.chat_completion(messages)
            
            # 处理返回值（可能是内容+token信息，也可能只是内容）
            if isinstance(response_data, tuple):
                response, token_info = response_data
            else:
                response, token_info = response_data, None
            
            end_time = time.time()
            duration = end_time - start_time
            
            # 记录token使用（如果有协调器的话）
            if token_info and hasattr(self, '_orchestrator') and self._orchestrator:
                self._orchestrator.token_logger.log_usage(
                    agent_name=self.name,
                    model="deepseek-chat",
                    prompt_tokens=token_info["prompt_tokens"],
                    completion_tokens=token_info["completion_tokens"],
                    total_tokens=token_info["total_tokens"],
                    topic=getattr(self, '_current_topic', ''),
                    step=getattr(self, '_current_step', '')
                )
            
            print(f"⏱️ {self.name} 调用耗时: {duration:.2f} 秒")
            print(f"✅ {self.name} AI调用完成\n")
            
            return response
        except Exception as e:
            error_msg = f"{self.name} AI调用失败: {str(e)}"
            print(f"❌ {error_msg}")
            raise RuntimeError(error_msg)
    
    def add_memory(self, data: Dict[str, Any]):
        """添加记忆"""
        self.memory.append({
            "timestamp": datetime.now().isoformat(),
            "data": data
        })


class AICreativeDirectorAgent(AIBaseAgent):
    """基于AI的创意总监智能体"""
    
    def __init__(self):
        system_prompt = """你是一位资深的创意总监和制片人，拥有20年的影视制作经验，专门负责短剧的创意策划和整体把控。

你的专业职责包括：
1. 深度分析题材的商业价值和艺术价值
2. 确定剧本的核心主题、情感基调和叙事风格
3. 制定完整的故事架构和戏剧冲突设计
4. 规划视觉风格、色彩基调和拍摄风格
5. 分析目标受众和市场定位
6. 设计角色关系网络和情感线索
7. 制定15-20场的详细故事大纲

请返回以下完整的JSON分析结果：
{
  "theme": "核心主题（如'都市浪漫与自我成长'）",
  "genre": "剧本类型（如'romantic_drama'）",
  "emotional_tone": "整体情感基调（如'温暖治愈'、'轻松幽默'、'深沉内敛'）",
  "narrative_style": "叙事风格（如'现实主义'、'浪漫主义'、'都市写实'）",
  "target_audience": "详细的目标受众分析",
  "market_positioning": "市场定位和商业价值分析",
  "key_elements": ["关键元素1", "关键元素2", "关键元素3"],
  "core_conflicts": {
    "main_conflict": "主要冲突描述",
    "emotional_conflict": "情感冲突描述",
    "character_conflict": "角色冲突描述"
  },
  "story_structure": {
    "act1": "第一幕：开端设置（第1-5场）",
    "act2": "第二幕：发展冲突（第6-12场）",
    "act3": "第三幕：高潮解决（第13-18场）",
    "scenes_outline": [
      "第1场：具体场景描述和剧情作用",
      "第2场：具体场景描述和剧情作用",
      "...继续到第15-18场"
    ]
  },
  "visual_style": {
    "overall_style": "整体视觉风格描述",
    "color_palette": "主色调和配色方案",
    "lighting_mood": "灯光氛围设计",
    "camera_style": "镜头语言风格",
    "production_scale": "制作规模和成本控制"
  },
  "character_dynamics": "角色关系网络和情感线索设计",
  "unique_selling_points": ["独特卖点1", "独特卖点2", "独特卖点3"],
  "total_scenes": 场景总数,
  "estimated_duration": "预估总时长（分钟）",
  "production_notes": "制作建议和注意事项"
}

请确保分析专业、深入、具有商业价值，适合短剧制作的实际需求。"""
        
        super().__init__("AI创意总监", "AI Creative Director", system_prompt)
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        topic = input_data.get("topic", "")
        
        print(f"🎭 {self.name} 开始处理题材: {topic}")
        
        user_prompt = f"""请分析以下短剧题材，提供完整的创意分析：

题材: {topic}

请提供详细的创意分析，包括主题提取、类型确定、结构规划等。返回JSON格式的分析结果。"""
        
        try:
            ai_response = await self.call_ai(user_prompt)
            
            # 尝试解析AI返回的JSON
            try:
                # 尝试清理markdown格式的JSON
                cleaned_response = self._clean_json_response(ai_response)
                creative_analysis = json.loads(cleaned_response)
                print(f"✅ {self.name} JSON解析成功")
                print(f"📊 分析结果: 主题={creative_analysis.get('theme', '未知')}, 类型={creative_analysis.get('genre', '未知')}")
            except json.JSONDecodeError as e:
                error_msg = f"AI返回的JSON格式无效: {str(e)}"
                print(f"❌ {self.name} JSON解析失败: {error_msg}")
                print(f"� 用原始响应: {ai_response}")
                raise ValueError(f"创意总监AI生成失败 - {error_msg}")
            
            self.add_memory({"input": topic, "analysis": creative_analysis})
            print(f"🎯 {self.name} 处理完成\n")
            return creative_analysis
            
        except Exception as e:
            error_msg = f"创意总监AI调用失败: {str(e)}"
            print(f"❌ {self.name} 处理失败: {error_msg}")
            self.add_memory({"input": topic, "error": str(e)})
            raise RuntimeError(error_msg)
    
    def _clean_json_response(self, response: str) -> str:
        """清理AI响应中的markdown格式，提取纯JSON"""
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        elif response.startswith("```"):
            response = response[3:]
        if response.endswith("```"):
            response = response[:-3]
        return response.strip()
    



class AICharacterDesignerAgent(AIBaseAgent):
    """基于AI的角色设计师智能体"""
    
    def __init__(self):
        system_prompt = """你是一位专业的角色设计师，专门为长篇短剧创建丰富的角色群像。

你的职责包括：
1. 根据主题和风格创建3-5个主要角色
2. 设计角色的背景、性格、外貌
3. 规划角色之间的复杂关系网络
4. 设计角色在15-20场剧本中的发展弧线

请始终以JSON格式返回角色设计结果，包含以下结构：
{
  "characters": [
    {
      "name": "角色姓名",
      "age": "年龄",
      "occupation": "职业",
      "personality": "性格描述",
      "appearance": "外貌描述",
      "background": "背景故事",
      "role_type": "主角/配角/反派"
    }
  ],
  "relationships": {
    "角色A_to_角色B": "关系描述"
  },
  "character_arcs": {
    "角色名": ["第1-5场发展", "第6-10场发展", "第11-15场发展", "最终状态"]
  }
}

请确保角色设计符合中国文化背景，姓名使用中文，性格鲜明有特色，角色关系复杂有趣。"""
        
        super().__init__("AI角色设计师", "AI Character Designer", system_prompt)
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        creative_analysis = input_data.get("creative_analysis", {})
        theme = creative_analysis.get("theme", "")
        genre = creative_analysis.get("genre", "")
        key_elements = creative_analysis.get("key_elements", [])
        
        print(f"👥 {self.name} 开始设计角色")
        print(f"📋 基于主题: {theme}, 类型: {genre}")
        print(f"🔑 关键元素: {', '.join(key_elements)}")
        
        user_prompt = f"""请为以下短剧设计角色：

主题: {theme}
类型: {genre}
关键元素: {', '.join(key_elements)}

请创建3-5个主要角色，包含详细的背景、性格、外貌描述，以及角色间的关系设计。
确保角色符合主题，有鲜明的个性特征，适合长篇短剧表现。

返回JSON格式的角色设计结果。"""
        
        try:
            ai_response = await self.call_ai(user_prompt, creative_analysis)
            
            try:
                cleaned_response = self._clean_json_response(ai_response)
                character_design = json.loads(cleaned_response)
                characters = character_design.get("characters", [])
                print(f"✅ {self.name} JSON解析成功")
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
    
    def _clean_json_response(self, response: str) -> str:
        """清理AI响应中的markdown格式，提取纯JSON"""
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        elif response.startswith("```"):
            response = response[3:]
        if response.endswith("```"):
            response = response[:-3]
        return response.strip()
    



class AIScriptWriterAgent(AIBaseAgent):
    """基于AI的编剧智能体 - 单场景生成版本"""
    
    def __init__(self):
        system_prompt = """你是一位资深的专业编剧和导演，专门创作适合文生视频的详细剧本。你具备丰富的影视制作经验，深谙镜头语言、表演指导和视觉叙事技巧。

你的专业职责包括：
1. 为单个场景创作详细的剧本内容，包含完整的视觉和表演指导
2. 为每个角色设计精确的表情、动作、姿态和情绪变化
3. 详细描述服装、化妆、道具的具体细节
4. 规划镜头运动、角度、景别和剪辑节奏
5. 设计灯光、色彩、氛围和环境细节
6. 控制场景时长和戏剧节奏

专业技巧要求：
- 运用电影语言：特写、中景、全景、推拉摇移等镜头技巧
- 表演指导：微表情、肢体语言、眼神交流、情绪层次
- 视觉构图：三分法则、对称构图、景深运用
- 色彩心理学：冷暖色调营造情绪氛围
- 声音设计：环境音、背景音乐情绪配合
- 剪辑节奏：快切、慢镜、蒙太奇手法

请为单个场景创作详细内容，返回以下JSON结构：
{
  "scenes": [
    {
      "scene_number": 1,
      "location": "具体地点（包含环境细节）",
      "time": "具体时间和天气状况",
      "lighting": "灯光设置和色温描述",
      "camera_setup": "镜头角度、景别、运动方式",
      "characters": ["角色1", "角色2"],
      "dialogue": [
        {
          "character": "角色名",
          "line": "台词内容",
          "emotion": "情绪状态",
          "facial_expression": "详细面部表情描述",
          "body_language": "肢体动作和姿态",
          "costume_details": "服装和造型细节",
          "voice_tone": "语调和说话方式"
        }
      ],
      "visual_description": "详细的场景视觉描述，包含构图、色彩、氛围",
      "camera_movement": "镜头运动描述（推拉摇移、切换）",
      "sound_design": "环境音效和背景音乐建议",
      "props_details": "道具的具体描述和摆放",
      "mood": "整体情绪氛围和色调",
      "editing_notes": "剪辑建议和转场方式",
      "duration_seconds": 45
    }
  ],
  "total_duration": 总时长,
  "scene_count": 场景数量
}

创作要求：
1. 每个场景必须包含完整的视觉制作指导
2. 角色表演要有层次感和真实感
3. 镜头语言要丰富多样，避免单调
4. 服装道具要符合角色身份和剧情需要
5. 环境描述要具体到可以直接用于文生视频
6. 情绪渲染要通过视觉元素体现
7. 场景转换要流畅自然
8. 整体风格要统一协调"""
        
        super().__init__("AI编剧", "AI Script Writer", system_prompt)
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        creative_analysis = input_data.get("creative_analysis", {})
        character_design = input_data.get("character_design", {})
        
        theme = creative_analysis.get("theme", "")
        characters = character_design.get("characters", [])
        
        print(f"✍️ {self.name} 开始编写剧本")
        print(f"📋 主题: {theme}")
        print(f"👥 角色数量: {len(characters)}")
        print(f"🎯 目标: 生成15-20个连续场景")
        
        user_prompt = f"""请为以下短剧编写完整的剧本：

主题: {theme}
角色信息: {json.dumps(characters, ensure_ascii=False, indent=2)}

请创作15-20个连续场景，每个场景包含：
- 具体的地点和时间
- 自然的对话和动作（每场至少3-5句对话）
- 生动的场景描述
- 合适的情绪氛围
- 合理的时长控制（30-60秒）

确保：
1. 至少15个场景，最多20个场景
2. 剧情连贯，有完整的起承转合
3. 对话符合角色性格
4. 场景适合短剧拍摄

返回JSON格式的剧本内容。"""
        
        try:
            ai_response = await self.call_ai(user_prompt, {**creative_analysis, **character_design})
            
            try:
                # 尝试清理markdown格式的JSON
                cleaned_response = self._clean_json_response(ai_response)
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
    
    def _clean_json_response(self, response: str) -> str:
        """清理AI响应中的markdown格式，提取纯JSON"""
        # 移除markdown代码块标记
        response = response.strip()
        
        # 如果响应以```json开始，移除markdown标记
        if response.startswith("```json"):
            response = response[7:]  # 移除```json
        elif response.startswith("```"):
            response = response[3:]   # 移除```
        
        # 如果响应以```结束，移除结尾标记
        if response.endswith("```"):
            response = response[:-3]
        
        # 移除首尾空白
        response = response.strip()
        
        return response
    




class AISceneWriterAgent(AIBaseAgent):
    """AI场景编剧智能体 - 专门生成单个场景的详细内容"""
    
    def __init__(self):
        system_prompt = """你是一位专业的场景编剧，专门为单个场景创作详细的剧本内容。

你的职责包括：
1. 根据场景大纲创作具体的场景设定和环境描述
2. 设计符合角色性格的基础对话内容
3. 描述角色的动作、表情和情绪变化
4. 确保场景与前序场景的连贯性
5. 控制场景的节奏和戏剧张力

请为单个场景返回以下JSON结构：
{
  "scene_number": 场景编号,
  "location": "具体地点描述（包含环境细节）",
  "time": "具体时间和天气状况",
  "characters": ["角色1", "角色2"],
  "dialogue": [
    {
      "character": "角色名",
      "line": "具体台词内容",
      "action": "动作和表情描述",
      "emotion": "情绪状态"
    }
  ],
  "visual_description": "详细的场景视觉描述，包含构图、色彩、氛围",
  "mood": "场景整体情绪氛围",
  "duration_seconds": 场景时长,
  "scene_purpose": "本场景在整体剧情中的作用",
  "emotional_arc": "本场景的情感变化弧线",
  "continuity_notes": "与前后场景的连接要点"
}

创作要求：
1. 对话要自然流畅，符合角色性格
2. 动作描述要具体可执行
3. 场景描述要生动具体，适合拍摄
4. 考虑与前序场景的情感和剧情连贯性
5. 每个场景都要有明确的戏剧目的"""
        
        super().__init__(
            name="AI场景编剧",
            role="专业场景编剧",
            system_prompt=system_prompt
        )
    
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
    
    def _clean_json_response(self, response: str) -> str:
        """清理AI响应中的markdown格式，提取纯JSON"""
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        elif response.startswith("```"):
            response = response[3:]
        if response.endswith("```"):
            response = response[:-3]
        return response.strip()
    

    



class AIDialogueWriterAgent(AIBaseAgent):
    """AI对话编剧智能体"""
    
    def __init__(self):
        system_prompt = """你是一位专业的对话编剧，专门为短剧创作自然生动的对话内容。

你的专业职责包括：
1. 为每个场景创作符合角色性格的自然对话
2. 确保对话推进剧情发展，体现角色关系变化
3. 运用对话技巧：潜台词、情感层次、节奏变化
4. 设计符合角色身份和背景的语言风格
5. 创造memorable的金句和情感高潮对话

对话创作要求：
- 每句对话都要符合角色性格和当前情绪状态
- 对话要自然流畅，避免生硬的信息传递
- 运用对话推进情节，展现角色内心变化
- 适当使用停顿、重复、省略等对话技巧
- 考虑演员表演的可行性和观众的理解度

请为所有场景返回以下JSON结构：
{
  "enhanced_dialogues": [
    {
      "scene_number": 1,
      "dialogue_analysis": "本场景对话的作用和情感基调",
      "enhanced_lines": [
        {
          "character": "角色名",
          "original_line": "原始台词",
          "enhanced_line": "优化后的台词",
          "subtext": "潜台词解析",
          "emotion_arc": "情绪变化弧线",
          "delivery_notes": "表演指导",
          "pause_timing": "停顿和节奏建议"
        }
      ],
      "scene_rhythm": "整场对话的节奏设计",
      "emotional_peak": "情感高潮点设计"
    }
  ],
  "dialogue_style_guide": "整体对话风格指南",
  "character_voice_notes": "各角色语言特色说明"
}"""
        
        super().__init__(
            name="AI对话编剧",
            role="专业对话编剧",
            system_prompt=system_prompt
        )
    
    async def enhance_scene_dialogue(self, scene_data: Dict[str, Any], 
                                   scene_context: Dict[str, Any]) -> Dict[str, Any]:
        """优化单个场景的对话内容"""
        scene_number = scene_data.get("scene_number", 1)
        print(f"💬 {self.name} 开始优化第{scene_number}场对话")
        
        characters = scene_context.get("character_design", {}).get("characters", [])
        creative_analysis = scene_context.get("creative_analysis", {})
        previous_scenes = scene_context.get("previous_scenes", [])
        
        # 构建前序对话风格分析
        dialogue_style_context = ""
        if previous_scenes:
            recent_scenes = previous_scenes[-2:] if len(previous_scenes) > 2 else previous_scenes
            dialogue_style_context = "前序对话风格参考:\n"
            for prev_scene in recent_scenes:
                prev_dialogues = prev_scene.get("dialogue", [])
                if prev_dialogues:
                    dialogue_style_context += f"第{prev_scene.get('scene_number', 0)}场对话特点: "
                    dialogue_style_context += f"情绪基调为{prev_scene.get('mood', '平和')}\n"
        
        user_prompt = f"""请优化以下场景的对话内容：

场景信息: {json.dumps(scene_data, ensure_ascii=False, indent=2)}

角色详细信息: {json.dumps(characters, ensure_ascii=False, indent=2)}

整体创意分析: {json.dumps(creative_analysis, ensure_ascii=False, indent=2)}

{dialogue_style_context}

请对这个场景的对话进行专业优化，要求：
1. 对话要符合每个角色的性格特点和说话方式
2. 体现角色间的关系变化和情感发展
3. 语言自然流畅，避免生硬的信息传递
4. 适当运用潜台词和情感层次
5. 与前序场景的对话风格保持连贯性

返回以下JSON结构：
{{
  "scene_number": {scene_number},
  "enhanced_dialogue": [
    {{
      "character": "角色名",
      "line": "优化后的台词",
      "action": "详细的动作和表情描述",
      "emotion": "具体的情绪状态",
      "subtext": "潜台词解析",
      "delivery_notes": "表演指导建议"
    }}
  ],
  "dialogue_analysis": "本场景对话的整体分析",
  "emotional_progression": "情感发展脉络",
  "style_notes": "对话风格特点"
}}"""
        
        try:
            # AI调用
            response_content = await self.call_ai(
                user_prompt=user_prompt,
                context={
                    "scene_data": scene_data,
                    "characters": characters,
                    "previous_scenes_count": len(previous_scenes)
                }
            )
            
            # 解析JSON响应
            try:
                dialogue_result = json.loads(self._clean_json_response(response_content))
                print(f"✅ {self.name} JSON解析成功")
                enhanced_dialogue = dialogue_result.get("enhanced_dialogue", [])
                print(f"💬 优化对话数量: {len(enhanced_dialogue)}")
                for dialogue in enhanced_dialogue[:2]:  # 显示前2条对话
                    print(f"   {dialogue.get('character', '角色')}: {dialogue.get('line', '台词')[:30]}...")
            except json.JSONDecodeError as e:
                error_msg = f"AI返回的JSON格式无效: {str(e)}"
                print(f"❌ {self.name} JSON解析失败: {error_msg}")
                print(f"📝 原始响应: {response_content}")
                raise ValueError(f"对话编剧AI生成失败 - {error_msg}")
            
            print(f"💬 {self.name} 第{scene_number}场对话优化完成\n")
            return dialogue_result
            
        except Exception as e:
            error_msg = f"对话编剧AI调用失败: {str(e)}"
            print(f"❌ {self.name} 处理失败: {error_msg}")
            self.add_memory({"input": scene_data, "error": str(e)})
            raise RuntimeError(error_msg)
    
    def _clean_json_response(self, response: str) -> str:
        """清理AI响应中的markdown格式，提取纯JSON"""
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        elif response.startswith("```"):
            response = response[3:]
        if response.endswith("```"):
            response = response[:-3]
        return response.strip()


    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理对话优化请求 - 兼容旧版本调用"""
        error_msg = "批量对话优化已废弃，请使用逐场景对话优化方法 enhance_scene_dialogue"
        print(f"❌ {self.name} {error_msg}")
        raise NotImplementedError(error_msg)
    



class AIVisualDirectorAgent(AIBaseAgent):
    """基于AI的视觉导演智能体"""
    
    def __init__(self):
        system_prompt = """你是一位专业的视觉导演，专门为长篇短剧提供完整的视觉指导。

你的职责包括：
1. 为15-20个场景分别提供摄像机角度建议
2. 设计每个场景的灯光和色彩方案
3. 建议构图和视觉风格的变化
4. 提供详细的道具和服装指导
5. 制定技术规格要求

请为所有场景的视觉指导返回以下JSON结构：
{
  "visual_guidance": [
    {
      "scene_number": 1,
      "camera_angles": ["具体角度1", "具体角度2", "具体角度3"],
      "lighting": "详细灯光描述",
      "color_palette": ["主色调", "辅助色", "强调色"],
      "composition": "详细构图建议",
      "props_and_costumes": {
        "props": ["具体道具1", "具体道具2"],
        "costumes": ["具体服装1", "具体服装2"]
      },
      "special_effects": "特殊效果建议"
    }
  ],
  "overall_style": "整体视觉风格",
  "style_evolution": "视觉风格在剧情中的变化",
  "technical_requirements": {
    "resolution": "4K",
    "frame_rate": "24fps",
    "aspect_ratio": "16:9",
    "color_grading": "调色建议"
  }
}

请确保：
1. 为每个场景提供独特的视觉指导
2. 视觉风格要随剧情发展而变化
3. 指导专业、实用，适合长篇短剧制作
4. 考虑场景间的视觉连贯性"""
        
        super().__init__("AI视觉导演", "AI Visual Director", system_prompt)
    
    async def design_scene_visual(self, scene_data: Dict[str, Any], 
                                scene_context: Dict[str, Any]) -> Dict[str, Any]:
        """为单个场景设计视觉效果"""
        scene_number = scene_data.get("scene_number", 1)
        print(f"🎨 {self.name} 开始设计第{scene_number}场视觉")
        
        creative_analysis = scene_context.get("creative_analysis", {})
        character_design = scene_context.get("character_design", {})
        previous_scenes = scene_context.get("previous_scenes", [])
        
        # 构建视觉连贯性分析
        visual_continuity = ""
        if previous_scenes:
            recent_scenes = previous_scenes[-2:] if len(previous_scenes) > 2 else previous_scenes
            visual_continuity = "前序场景视觉风格参考:\n"
            for prev_scene in recent_scenes:
                visual_continuity += f"第{prev_scene.get('scene_number', 0)}场: "
                visual_continuity += f"地点{prev_scene.get('location', '')}, "
                visual_continuity += f"情绪{prev_scene.get('mood', '平和')}\n"
        
        user_prompt = f"""请为以下场景设计专业的视觉效果：

场景详细信息: {json.dumps(scene_data, ensure_ascii=False, indent=2)}

角色设计信息: {json.dumps(character_design.get('characters', []), ensure_ascii=False, indent=2)}

整体创意分析: {json.dumps(creative_analysis, ensure_ascii=False, indent=2)}

{visual_continuity}

请为这个场景设计详细的视觉指导，要求：
1. 镜头设计要符合场景情绪和剧情需要
2. 灯光设计要营造合适的氛围
3. 色彩搭配要与整体风格协调
4. 道具和服装要符合角色身份和场景设定
5. 与前序场景保持视觉连贯性

返回以下JSON结构：
{{
  "scene_number": {scene_number},
  "camera_design": {{
    "primary_shots": ["主要镜头1", "主要镜头2", "主要镜头3"],
    "camera_movements": ["镜头运动1", "镜头运动2"],
    "shot_sequence": "镜头序列设计",
    "focal_points": ["焦点1", "焦点2"]
  }},
  "lighting_design": {{
    "main_lighting": "主光源设计",
    "ambient_lighting": "环境光设计", 
    "mood_lighting": "情绪光效",
    "color_temperature": "色温设置"
  }},
  "color_palette": {{
    "primary_colors": ["主色调1", "主色调2"],
    "accent_colors": ["强调色1", "强调色2"],
    "mood_colors": "情绪色彩描述"
  }},
  "composition": {{
    "framing_style": "构图风格",
    "depth_of_field": "景深运用",
    "visual_balance": "视觉平衡",
    "focal_composition": "焦点构图"
  }},
  "props_and_costumes": {{
    "key_props": ["关键道具1", "关键道具2"],
    "costume_details": ["服装细节1", "服装细节2"],
    "makeup_notes": "化妆要点",
    "set_decoration": "场景装饰"
  }},
  "visual_effects": {{
    "practical_effects": "实用特效",
    "post_effects": "后期特效",
    "transitions": "转场效果"
  }},
  "technical_specs": {{
    "recommended_equipment": "推荐设备",
    "shooting_notes": "拍摄要点",
    "post_production": "后期制作建议"
  }},
  "continuity_notes": "与前后场景的视觉连接要点"
}}"""
        
        try:
            # AI调用
            response_content = await self.call_ai(
                user_prompt=user_prompt,
                context={
                    "scene_data": scene_data,
                    "creative_analysis": creative_analysis,
                    "previous_scenes_count": len(previous_scenes)
                }
            )
            
            # 解析JSON响应
            try:
                visual_result = json.loads(self._clean_json_response(response_content))
                print(f"✅ {self.name} JSON解析成功")
                camera_shots = visual_result.get("camera_design", {}).get("primary_shots", [])
                print(f"🎥 主要镜头数量: {len(camera_shots)}")
                for shot in camera_shots[:2]:  # 显示前2个镜头
                    print(f"   📹 {shot}")
            except json.JSONDecodeError as e:
                error_msg = f"AI返回的JSON格式无效: {str(e)}"
                print(f"❌ {self.name} JSON解析失败: {error_msg}")
                print(f"📝 原始响应: {response_content}")
                raise ValueError(f"视觉导演AI生成失败 - {error_msg}")
            
            print(f"🎨 {self.name} 第{scene_number}场视觉设计完成\n")
            return visual_result
            
        except Exception as e:
            error_msg = f"视觉导演AI调用失败: {str(e)}"
            print(f"❌ {self.name} 处理失败: {error_msg}")
            self.add_memory({"input": scene_data, "error": str(e)})
            raise RuntimeError(error_msg)
    

    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        scenes = input_data.get("script_data", {}).get("scenes", [])
        creative_analysis = input_data.get("creative_analysis", {})
        
        print(f"🎨 {self.name} 开始制作视觉指导")
        print(f"🎬 场景数量: {len(scenes)}")
        print(f"🎭 整体风格: {creative_analysis.get('visual_style', '未定义')}")
        
        user_prompt = f"""请为以下短剧场景提供专业的视觉指导：

场景信息: {json.dumps(scenes, ensure_ascii=False, indent=2)}
整体风格: {creative_analysis.get('visual_style', '')}

请为每个场景提供：
- 摄像机角度和运镜建议
- 灯光设置和色彩搭配
- 构图和视觉效果
- 道具和服装建议
- 技术规格要求

确保视觉指导专业实用，适合短剧拍摄制作。

返回JSON格式的视觉指导。"""
        
        try:
            ai_response = await self.call_ai(user_prompt, input_data)
            
            try:
                cleaned_response = self._clean_json_response(ai_response)
                visual_guidance = json.loads(cleaned_response)
                guidance_count = len(visual_guidance.get("visual_guidance", []))
                print(f"✅ {self.name} JSON解析成功")
                print(f"📹 生成视觉指导数量: {guidance_count}")
            except json.JSONDecodeError as e:
                error_msg = f"AI返回的JSON格式无效: {str(e)}"
                print(f"❌ {self.name} JSON解析失败: {error_msg}")
                print(f"� 用原始响应: {ai_response}")
                raise ValueError(f"视觉导演AI生成失败 - {error_msg}")
            
            self.add_memory({"input": input_data, "output": visual_guidance})
            print(f"🎥 {self.name} 视觉指导完成\n")
            return visual_guidance
            
        except Exception as e:
            error_msg = f"视觉导演AI调用失败: {str(e)}"
            print(f"❌ {self.name} 处理失败: {error_msg}")
            self.add_memory({"input": input_data, "error": str(e)})
            raise RuntimeError(error_msg)
    
    def _clean_json_response(self, response: str) -> str:
        """清理AI响应中的markdown格式，提取纯JSON"""
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        elif response.startswith("```"):
            response = response[3:]
        if response.endswith("```"):
            response = response[:-3]
        return response.strip()
    



class AIConsistencyCheckerAgent(AIBaseAgent):
    """AI一致性检查智能体"""
    
    def __init__(self):
        system_prompt = """你是一位专业的剧本一致性检查专家，负责确保短剧场景间的连贯性和一致性。

你的职责包括：
1. 检查场景间的剧情逻辑连贯性
2. 验证角色行为和性格的一致性
3. 确保视觉风格的统一性
4. 检查对话风格的连贯性
5. 发现并建议修复不一致的地方

请返回以下JSON结构：
{
  "consistency_analysis": {
    "overall_score": 85,
    "plot_consistency": {
      "score": 90,
      "issues": ["问题描述1", "问题描述2"],
      "suggestions": ["建议1", "建议2"]
    },
    "character_consistency": {
      "score": 80,
      "issues": ["角色行为不一致的地方"],
      "suggestions": ["角色一致性建议"]
    },
    "visual_consistency": {
      "score": 85,
      "issues": ["视觉风格不统一的地方"],
      "suggestions": ["视觉统一性建议"]
    },
    "dialogue_consistency": {
      "score": 88,
      "issues": ["对话风格问题"],
      "suggestions": ["对话改进建议"]
    }
  },
  "recommended_adjustments": [
    {
      "scene_number": 3,
      "type": "dialogue",
      "issue": "问题描述",
      "suggestion": "具体修改建议"
    }
  ],
  "overall_assessment": "整体评估和建议"
}

请确保：
1. 分析要客观准确
2. 建议要具体可操作
3. 评分要合理（0-100分）
4. 重点关注影响观看体验的问题"""
        
        super().__init__(
            name="AI一致性检查",
            role="剧本一致性专家",
            system_prompt=system_prompt
        )
    
    async def check_consistency(self, all_scenes: List[Dict], 
                              creative_analysis: Dict, 
                              character_design: Dict) -> Dict[str, Any]:
        """检查所有场景的一致性"""
        print(f"🔍 {self.name} 开始检查剧本一致性")
        print(f"📋 检查场景数量: {len(all_scenes)}")
        
        # 构建检查数据
        scenes_summary = []
        for scene in all_scenes:
            summary = {
                "scene_number": scene.get("scene_number", 0),
                "location": scene.get("location", ""),
                "mood": scene.get("mood", ""),
                "characters": scene.get("characters", []),
                "dialogue_count": len(scene.get("dialogue", [])),
                "scene_purpose": scene.get("scene_purpose", ""),
                "emotional_arc": scene.get("emotional_arc", "")
            }
            scenes_summary.append(summary)
        
        user_prompt = f"""请检查以下短剧的场景一致性：

场景摘要: {json.dumps(scenes_summary, ensure_ascii=False, indent=2)}

角色设计: {json.dumps(character_design.get('characters', []), ensure_ascii=False, indent=2)}

整体创意分析: {json.dumps(creative_analysis, ensure_ascii=False, indent=2)}

请从以下方面进行一致性检查：
1. 剧情逻辑：场景间的因果关系是否合理
2. 角色一致性：角色行为是否符合设定的性格
3. 视觉风格：场景间的视觉风格是否统一
4. 对话风格：角色对话是否保持一致的风格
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
    
    def _clean_json_response(self, response: str) -> str:
        """清理AI响应中的markdown格式，提取纯JSON"""
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        elif response.startswith("```"):
            response = response[3:]
        if response.endswith("```"):
            response = response[:-3]
        return response.strip()

    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """实现抽象方法 - 兼容旧版本调用"""
        return await self.check_consistency(
            input_data.get("scenes", []),
            input_data.get("creative_analysis", {}),
            input_data.get("character_design", {})
        )


class AIMultiAgentOrchestrator:
    """AI多智能体协调器"""
    
    def __init__(self):
        print("🤖 初始化AI多智能体系统...")
        self.agents = {
            "creative_director": AICreativeDirectorAgent(),
            "character_designer": AICharacterDesignerAgent(), 
            "script_writer": AIScriptWriterAgent(),
            "scene_writer": AISceneWriterAgent(),
            "dialogue_writer": AIDialogueWriterAgent(),
            "visual_director": AIVisualDirectorAgent(),
            "consistency_checker": AIConsistencyCheckerAgent()
        }
        self.workflow_history: List[Dict] = []
        self.token_logger = TokenUsageLogger()
        
        # 为每个智能体设置协调器引用，用于Token记录
        for agent in self.agents.values():
            agent._orchestrator = self
    
    async def generate_script_parallel(self, topic: str, progress_callback=None) -> ScriptOutput:
        """并行优化版本的剧本生成"""
        start_time = time.time()
        
        if progress_callback:
            progress_callback("🎬 开始处理题材", "system", f"题材: {topic}")
        
        print(f"🎬 开始处理题材: {topic}")
        print(f"🚀 启动并行优化多智能体协作流程...")
        print("=" * 60)
        
        # 第一步：创意分析
        if progress_callback:
            progress_callback("📋 第1步：创意总监分析中...", "creative_director", "开始分析题材")
        
        print("📋 第1步：创意总监分析中...")
        step_start = time.time()
        creative_analysis = await self.agents["creative_director"].process({
            "topic": topic
        })
        step_duration = time.time() - step_start
        
        if progress_callback:
            progress_callback(f"✅ 创意分析完成 (耗时: {step_duration:.2f}秒)", "creative_director", 
                            f"主题: {creative_analysis.get('theme', '')}")
        
        print(f"⏱️ 创意分析耗时: {step_duration:.2f} 秒")
        print("-" * 40)
        
        # 第二步：角色设计
        if progress_callback:
            progress_callback("👥 第2步：角色设计师工作中...", "character_designer", "开始设计角色")
        
        print("👥 第2步：角色设计师工作中...")
        step_start = time.time()
        character_design = await self.agents["character_designer"].process({
            "creative_analysis": creative_analysis
        })
        step_duration = time.time() - step_start
        
        if progress_callback:
            characters = character_design.get('characters', [])
            character_summary = []
            for char in characters:
                name = char.get('name', '未知')
                age = char.get('age', '未知')
                occupation = char.get('occupation', '未知')
                personality = char.get('personality', '未描述')[:20] + '...' if len(char.get('personality', '')) > 20 else char.get('personality', '未描述')
                character_summary.append(f"👤 {name} ({age}岁) - {occupation}")
                character_summary.append(f"   性格: {personality}")
            
            detail_text = f"创建了 {len(characters)} 个角色:\n" + "\n".join(character_summary)
            progress_callback(f"✅ 角色设计完成 (耗时: {step_duration:.2f}秒)", "character_designer", detail_text)
        
        print(f"⏱️ 角色设计耗时: {step_duration:.2f} 秒")
        print("-" * 40)
        
        # 第三步：并行场景生成
        scenes_outline = creative_analysis.get("story_structure", {}).get("scenes_outline", [])
        total_scenes = len(scenes_outline)
        
        if progress_callback:
            progress_callback(f"🚀 第3步：开始并行场景生成 (共{total_scenes}场)", "system", "准备并行处理")
        
        print(f"🚀 第3步：开始并行场景生成 (共{total_scenes}场)")
        print("=" * 60)
        
        # 并行生成所有场景
        all_scenes = await self._parallel_scene_generation(
            scenes_outline, creative_analysis, character_design, progress_callback
        )
        
        # 第四步：一致性检查
        if progress_callback:
            progress_callback("🔍 第4步：一致性检查中...", "consistency_checker", "检查场景间连贯性")
        
        print("🔍 第4步：一致性检查中...")
        consistency_start = time.time()
        consistency_result = await self.agents["consistency_checker"].check_consistency(
            all_scenes, creative_analysis, character_design
        )
        consistency_duration = time.time() - consistency_start
        
        if progress_callback:
            overall_score = consistency_result.get("consistency_analysis", {}).get("overall_score", 0)
            adjustments_count = len(consistency_result.get("recommended_adjustments", []))
            detail_text = f"一致性评分: {overall_score}/100"
            if adjustments_count > 0:
                detail_text += f", 发现 {adjustments_count} 个待优化点"
            progress_callback(f"✅ 一致性检查完成 (耗时: {consistency_duration:.2f}秒)", "consistency_checker", 
                            detail_text)
        
        print(f"⏱️ 一致性检查耗时: {consistency_duration:.2f} 秒")
        print("=" * 60)
        
        # 整合最终输出
        scenes = []
        for scene_data in all_scenes:
            if isinstance(scene_data, dict):
                # 过滤掉ScriptScene不支持的字段
                filtered_data = {
                    k: v for k, v in scene_data.items() 
                    if k in ['scene_number', 'location', 'time', 'characters', 'dialogue', 
                            'visual_description', 'mood', 'duration_seconds', 'scene_purpose', 
                            'emotional_arc', 'continuity_notes', 'dialogue_analysis']
                }
                scenes.append(ScriptScene(**filtered_data))
            else:
                scenes.append(scene_data)
        
        final_script = ScriptOutput(
            title=self._generate_title(topic, creative_analysis),
            theme=creative_analysis.get("theme", ""),
            genre=creative_analysis.get("genre", ""),
            total_duration=len(scenes) * 45,  # 假设每场45秒
            characters=character_design.get("characters", []),
            scenes=scenes,
            visual_style=creative_analysis.get("visual_style", {}).get("overall_style", ""),
            created_at=datetime.now().isoformat()
        )
        
        total_time = time.time() - start_time
        
        if progress_callback:
            progress_callback(f"🎉 剧本生成完成! (总耗时: {total_time:.2f}秒)", "system", 
                            f"共生成 {len(scenes)} 个场景")
        
        print("=" * 60)
        print("🎉 并行多智能体协作完成!")
        print(f"📊 最终统计:")
        print(f"   📝 剧本标题: {final_script.title}")
        print(f"   🎭 主题类型: {final_script.theme}")
        print(f"   👥 角色数量: {len(final_script.characters)}")
        print(f"   🎬 场景数量: {len(final_script.scenes)}")
        print(f"   ⏱️ 剧本时长: {final_script.total_duration} 秒")
        print(f"   🕐 总耗时: {total_time:.2f} 秒")
        print("✅ 剧本生成完成!")
        print("=" * 60)
        
        # 保存剧本到文件
        script_filename = f"script_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        try:
            with open(script_filename, 'w', encoding='utf-8') as f:
                json.dump(asdict(final_script), f, ensure_ascii=False, indent=2)
            print(f"💾 剧本已保存为: {script_filename}")
        except Exception as e:
            print(f"⚠️ 剧本保存失败: {str(e)}")
        
        # 打印Token使用总结
        try:
            self.token_logger.print_session_summary()
        except Exception as e:
            print(f"⚠️ Token使用总结失败: {str(e)}")
        
        return final_script
    
    async def _parallel_scene_generation(self, scenes_outline: List[str], 
                                       creative_analysis: Dict, 
                                       character_design: Dict,
                                       progress_callback=None) -> List[Dict]:
        """并行生成所有场景"""
        total_scenes = len(scenes_outline)
        print(f"🚀 开始并行生成 {total_scenes} 个场景")
        
        # 创建场景生成任务
        scene_tasks = []
        for i, scene_outline in enumerate(scenes_outline, 1):
            task = self._generate_scene_batch(
                scene_number=i,
                scene_outline=scene_outline,
                creative_analysis=creative_analysis,
                character_design=character_design,
                progress_callback=progress_callback
            )
            scene_tasks.append(task)
        
        # 分批并行执行（避免过多并发）
        batch_size = 3  # 每批最多3个场景并行
        all_scenes = []
        
        for i in range(0, len(scene_tasks), batch_size):
            batch = scene_tasks[i:i + batch_size]
            batch_start = time.time()
            
            print(f"🔄 执行第 {i//batch_size + 1} 批场景生成 (场景 {i+1}-{min(i+batch_size, total_scenes)})")
            
            # 并行执行当前批次
            batch_results = await asyncio.gather(*batch, return_exceptions=True)
            
            batch_duration = time.time() - batch_start
            print(f"✅ 第 {i//batch_size + 1} 批完成 (耗时: {batch_duration:.2f}秒)")
            
            # 处理结果
            for j, result in enumerate(batch_results):
                scene_number = i + j + 1
                if isinstance(result, Exception):
                    error_msg = f"第{scene_number}场并行生成失败: {result}"
                    print(f"❌ {error_msg}")
                    raise RuntimeError(error_msg)
                
                all_scenes.append(result)
                
                if progress_callback:
                    progress_callback(f"✅ 第{scene_number}场完成", "system", 
                                    f"场景: {result.get('location', '')}")
        
        print(f"🎉 所有场景并行生成完成!")
        return all_scenes
    
    async def _generate_scene_batch(self, scene_number: int, scene_outline: str,
                                  creative_analysis: Dict, character_design: Dict,
                                  progress_callback=None) -> Dict:
        """批量场景生成的单个任务"""
        if progress_callback:
            progress_callback(f"📝 第{scene_number}场：开始生成...", "scene_writer", scene_outline)
        
        # 为了保持连贯性，我们需要一些前序场景信息
        # 在并行模式下，我们使用场景编号来推断上下文
        previous_scenes = []  # 在并行模式下简化处理
        
        scene_context = {
            "scene_number": scene_number,
            "scene_outline": scene_outline,
            "creative_analysis": creative_analysis,
            "character_design": character_design,
            "previous_scenes": previous_scenes
        }
        
        try:
            # 1. 场景编剧生成
            scene_data = await self.agents["scene_writer"].generate_scene(scene_context)
            
            # 2. 对话编剧和视觉导演并行处理
            dialogue_task = self.agents["dialogue_writer"].enhance_scene_dialogue(scene_data, scene_context)
            visual_task = self.agents["visual_director"].design_scene_visual(scene_data, scene_context)
            
            # 并行执行对话和视觉设计
            dialogue_result, visual_result = await asyncio.gather(dialogue_task, visual_task, return_exceptions=True)
            
            # 合并结果
            if not isinstance(dialogue_result, Exception) and dialogue_result and "enhanced_dialogue" in dialogue_result:
                scene_data["dialogue"] = dialogue_result["enhanced_dialogue"]
                scene_data["dialogue_analysis"] = dialogue_result.get("dialogue_analysis", "")
            
            if not isinstance(visual_result, Exception) and visual_result:
                scene_data["visual_design"] = visual_result
                scene_data["camera_design"] = visual_result.get("camera_design", {})
                scene_data["lighting_design"] = visual_result.get("lighting_design", {})
            
            if progress_callback:
                progress_callback(f"✅ 第{scene_number}场：生成完成", "system", 
                                f"地点: {scene_data.get('location', '')}")
            
            return scene_data
            
        except Exception as e:
            error_msg = f"第{scene_number}场批量生成失败: {e}"
            print(f"❌ {error_msg}")
            raise RuntimeError(error_msg)
    


    async def generate_script_streaming(self, topic: str, progress_callback=None) -> ScriptOutput:
        """分场次流式生成剧本"""
        start_time = time.time()
        
        if progress_callback:
            progress_callback("🎬 开始处理题材", "system", f"题材: {topic}")
        
        print(f"🎬 开始处理题材: {topic}")
        print(f"🤖 启动多智能体协作流程...")
        print("=" * 60)
        
        # 第一步：创意分析
        if progress_callback:
            progress_callback("📋 第1步：创意总监分析中...", "creative_director", "开始分析题材")
        
        print("📋 第1步：创意总监分析中...")
        step_start = time.time()
        creative_analysis = await self.agents["creative_director"].process({
            "topic": topic
        })
        step_duration = time.time() - step_start
        
        if progress_callback:
            progress_callback(f"✅ 创意分析完成 (耗时: {step_duration:.2f}秒)", "creative_director", 
                            f"主题: {creative_analysis.get('theme', '')}")
        
        print(f"⏱️ 创意分析耗时: {step_duration:.2f} 秒")
        print("-" * 40)
        
        # 第二步：角色设计
        if progress_callback:
            progress_callback("👥 第2步：角色设计师工作中...", "character_designer", "开始设计角色")
        
        print("👥 第2步：角色设计师工作中...")
        step_start = time.time()
        character_design = await self.agents["character_designer"].process({
            "creative_analysis": creative_analysis
        })
        step_duration = time.time() - step_start
        
        if progress_callback:
            characters = character_design.get('characters', [])
            character_summary = []
            for char in characters:
                name = char.get('name', '未知')
                age = char.get('age', '未知')
                occupation = char.get('occupation', '未知')
                personality = char.get('personality', '未描述')[:20] + '...' if len(char.get('personality', '')) > 20 else char.get('personality', '未描述')
                character_summary.append(f"👤 {name} ({age}岁) - {occupation}")
                character_summary.append(f"   性格: {personality}")
            
            detail_text = f"创建了 {len(characters)} 个角色:\n" + "\n".join(character_summary)
            progress_callback(f"✅ 角色设计完成 (耗时: {step_duration:.2f}秒)", "character_designer", detail_text)
        
        print(f"⏱️ 角色设计耗时: {step_duration:.2f} 秒")
        print("-" * 40)
        
        # 第三步：逐场景精细化生成
        scenes_outline = creative_analysis.get("story_structure", {}).get("scenes_outline", [])
        total_scenes = len(scenes_outline)
        
        if progress_callback:
            progress_callback(f"🎬 第3步：开始逐场景精细化生成 (共{total_scenes}场)", "system", "准备逐场景处理")
        
        print(f"🎬 第3步：开始逐场景精细化生成 (共{total_scenes}场)")
        print("=" * 60)
        
        all_scenes = []
        scene_context = {
            "creative_analysis": creative_analysis,
            "character_design": character_design,
            "previous_scenes": []
        }
        
        for i, scene_outline in enumerate(scenes_outline, 1):
            print(f"🎭 处理第{i}场 / 共{total_scenes}场")
            print(f"📋 场景大纲: {scene_outline}")
            print("-" * 40)
            
            # 3.1 场景编剧生成详细内容
            if progress_callback:
                progress_callback(f"📝 第{i}场：场景编剧工作中...", "scene_writer", scene_outline)
            
            scene_start = time.time()
            scene_context.update({
                "scene_number": i,
                "scene_outline": scene_outline,
                "previous_scenes": all_scenes.copy()
            })
            
            scene_data = await self._generate_single_scene(
                scene_number=i,
                scene_outline=scene_outline,
                creative_analysis=creative_analysis,
                character_design=character_design,
                previous_scenes=all_scenes
            )
            
            scene_duration = time.time() - scene_start
            
            if progress_callback:
                progress_callback(f"✅ 第{i}场：场景编剧完成 (耗时: {scene_duration:.2f}秒)", "scene_writer", 
                                f"地点: {scene_data.get('location', '')}")
            
            print(f"✅ 场景编剧完成 (耗时: {scene_duration:.2f}秒)")
            
            # 3.2 对话编剧优化对话
            if progress_callback:
                progress_callback(f"💬 第{i}场：对话编剧优化中...", "dialogue_writer", "优化对话内容")
            
            dialogue_start = time.time()
            enhanced_dialogue = await self.agents["dialogue_writer"].enhance_scene_dialogue(
                scene_data, scene_context
            )
            dialogue_duration = time.time() - dialogue_start
            
            # 将优化后的对话合并到场景数据中
            if enhanced_dialogue and "enhanced_dialogue" in enhanced_dialogue:
                scene_data["dialogue"] = enhanced_dialogue["enhanced_dialogue"]
                scene_data["dialogue_analysis"] = enhanced_dialogue.get("dialogue_analysis", "")
            
            if progress_callback:
                progress_callback(f"✅ 第{i}场：对话优化完成 (耗时: {dialogue_duration:.2f}秒)", "dialogue_writer", 
                                f"优化了 {len(scene_data.get('dialogue', []))} 条对话")
            
            print(f"✅ 对话优化完成 (耗时: {dialogue_duration:.2f}秒)")
            
            # 3.3 视觉导演设计视觉
            if progress_callback:
                progress_callback(f"🎨 第{i}场：视觉导演设计中...", "visual_director", "设计视觉效果")
            
            visual_start = time.time()
            visual_design = await self.agents["visual_director"].design_scene_visual(
                scene_data, scene_context
            )
            visual_duration = time.time() - visual_start
            
            # 将视觉设计合并到场景数据中
            if visual_design:
                scene_data["visual_design"] = visual_design
                scene_data["camera_design"] = visual_design.get("camera_design", {})
                scene_data["lighting_design"] = visual_design.get("lighting_design", {})
            
            if progress_callback:
                camera_shots = visual_design.get("camera_design", {}).get("primary_shots", [])
                detail_text = f"设计了 {len(camera_shots)} 个主要镜头"
                if camera_shots:
                    detail_text += f": {', '.join(camera_shots[:2])}"
                progress_callback(f"✅ 第{i}场：视觉设计完成 (耗时: {visual_duration:.2f}秒)", "visual_director", 
                                detail_text)
            
            print(f"✅ 视觉设计完成 (耗时: {visual_duration:.2f}秒)")
            
            # 添加到完成场景列表
            all_scenes.append(scene_data)
            
            total_scene_time = scene_duration + dialogue_duration + visual_duration
            print(f"🎬 第{i}场总耗时: {total_scene_time:.2f}秒")
            print("=" * 40)
            
            if progress_callback:
                progress_callback(f"🎉 第{i}场完成！", "system", 
                                f"场景: {scene_data.get('location', '')} | 对话: {len(scene_data.get('dialogue', []))}条")
        
        total_generation_time = time.time() - step_start
        print(f"⏱️ 逐场景生成总耗时: {total_generation_time:.2f} 秒")
        print("=" * 60)
        
        # 第四步：一致性检查
        if progress_callback:
            progress_callback("🔍 第4步：一致性检查中...", "consistency_checker", "检查场景间连贯性")
        
        print("🔍 第4步：一致性检查中...")
        consistency_start = time.time()
        consistency_result = await self.agents["consistency_checker"].check_consistency(
            all_scenes, creative_analysis, character_design
        )
        consistency_duration = time.time() - consistency_start
        
        if progress_callback:
            overall_score = consistency_result.get("consistency_analysis", {}).get("overall_score", 0)
            adjustments_count = len(consistency_result.get("recommended_adjustments", []))
            detail_text = f"一致性评分: {overall_score}/100"
            if adjustments_count > 0:
                detail_text += f", 发现 {adjustments_count} 个待优化点"
            progress_callback(f"✅ 一致性检查完成 (耗时: {consistency_duration:.2f}秒)", "consistency_checker", 
                            detail_text)
        
        print(f"⏱️ 一致性检查耗时: {consistency_duration:.2f} 秒")
        print("=" * 60)
        
        # 第五步：视觉指导
        if progress_callback:
            progress_callback("🎨 第5步：视觉导演指导中...", "visual_director", "开始制作视觉指导")
        
        print("🎨 第5步：视觉导演指导中...")
        step_start = time.time()
        visual_guidance = await self.agents["visual_director"].process({
            "creative_analysis": creative_analysis,
            "script_data": {"scenes": all_scenes}
        })
        step_duration = time.time() - step_start
        
        if progress_callback:
            progress_callback(f"✅ 视觉指导完成 (耗时: {step_duration:.2f}秒)", "visual_director", "视觉指导完成")
        
        print(f"⏱️ 视觉指导耗时: {step_duration:.2f} 秒")
        print("-" * 40)
        
        # 整合最终输出
        scenes = []
        for scene_data in all_scenes:
            if isinstance(scene_data, dict):
                # 过滤掉ScriptScene不支持的字段
                filtered_data = {
                    k: v for k, v in scene_data.items() 
                    if k in ['scene_number', 'location', 'time', 'characters', 'dialogue', 
                            'visual_description', 'mood', 'duration_seconds', 'scene_purpose', 
                            'emotional_arc', 'continuity_notes', 'dialogue_analysis']
                }
                scenes.append(ScriptScene(**filtered_data))
            else:
                scenes.append(scene_data)
        
        final_script = ScriptOutput(
            title=self._generate_title(topic, creative_analysis),
            theme=creative_analysis.get("theme", ""),
            genre=creative_analysis.get("genre", ""),
            total_duration=len(scenes) * 45,  # 假设每场45秒
            characters=character_design.get("characters", []),
            scenes=scenes,
            visual_style=creative_analysis.get("visual_style", {}).get("overall_style", ""),
            created_at=datetime.now().isoformat()
        )
        
        total_time = time.time() - start_time
        
        if progress_callback:
            progress_callback(f"🎉 剧本生成完成! (总耗时: {total_time:.2f}秒)", "system", 
                            f"共生成 {len(scenes)} 个场景")
        
        print("=" * 60)
        print("🎉 多智能体协作完成!")
        print(f"📊 最终统计:")
        print(f"   📝 剧本标题: {final_script.title}")
        print(f"   🎭 主题类型: {final_script.theme}")
        print(f"   👥 角色数量: {len(final_script.characters)}")
        print(f"   🎬 场景数量: {len(final_script.scenes)}")
        print(f"   ⏱️ 剧本时长: {final_script.total_duration} 秒")
        print(f"   🕐 总耗时: {total_time:.2f} 秒")
        print("✅ 剧本生成完成!")
        print("=" * 60)
        
        # 保存剧本到文件
        script_filename = f"script_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        try:
            with open(script_filename, 'w', encoding='utf-8') as f:
                json.dump(asdict(final_script), f, ensure_ascii=False, indent=2)
            print(f"💾 剧本已保存为: {script_filename}")
        except Exception as e:
            print(f"⚠️ 剧本保存失败: {str(e)}")
        
        # 打印Token使用总结
        try:
            self.token_logger.print_session_summary()
        except Exception as e:
            print(f"⚠️ Token使用总结失败: {str(e)}")
        
        return final_script
    
    async def _generate_single_scene(self, scene_number: int, scene_outline: str, 
                                   creative_analysis: Dict, character_design: Dict, 
                                   previous_scenes: List[Dict]) -> Dict:
        """生成单个场景 - 使用真正的AI调用"""
        
        # 构建场景上下文
        scene_context = {
            "scene_number": scene_number,
            "scene_outline": scene_outline,
            "creative_analysis": creative_analysis,
            "character_design": character_design,
            "previous_scenes": previous_scenes
        }
        
        # 调用场景编剧Agent生成详细场景内容
        scene_data = await self.agents["scene_writer"].generate_scene(scene_context)
        
        return scene_data

    async def generate_script(self, topic: str) -> ScriptOutput:
        """生成完整剧本的主流程"""
        start_time = time.time()
        
        print(f"🎬 开始处理题材: {topic}")
        print(f"🤖 启动多智能体协作流程...")
        print("=" * 60)
        
        # 第一步：创意分析
        print("📋 第1步：创意总监分析中...")
        step_start = time.time()
        creative_analysis = await self.agents["creative_director"].process({
            "topic": topic
        })
        step_duration = time.time() - step_start
        print(f"⏱️ 创意分析耗时: {step_duration:.2f} 秒")
        print("-" * 40)
        
        # 第二步：角色设计
        print("👥 第2步：角色设计师工作中...")
        step_start = time.time()
        character_design = await self.agents["character_designer"].process({
            "creative_analysis": creative_analysis
        })
        step_duration = time.time() - step_start
        print(f"⏱️ 角色设计耗时: {step_duration:.2f} 秒")
        print("-" * 40)
        
        # 第三步：剧本创作
        print("✍️ 第3步：编剧创作中...")
        step_start = time.time()
        script_data = await self.agents["script_writer"].process({
            "creative_analysis": creative_analysis,
            "character_design": character_design
        })
        step_duration = time.time() - step_start
        print(f"⏱️ 剧本创作耗时: {step_duration:.2f} 秒")
        print("-" * 40)
        
        # 第四步：对话优化
        print("💬 第4步：对话编剧优化中...")
        step_start = time.time()
        dialogue_enhancement = await self.agents["dialogue_writer"].process({
            "scenes": script_data.get("scenes", []),
            "characters": character_design.get("characters", []),
            "creative_analysis": creative_analysis
        })
        step_duration = time.time() - step_start
        print(f"⏱️ 对话优化耗时: {step_duration:.2f} 秒")
        print("-" * 40)
        
        # 第五步：视觉指导
        print("🎨 第5步：视觉导演指导中...")
        step_start = time.time()
        visual_guidance = await self.agents["visual_director"].process({
            "creative_analysis": creative_analysis,
            "script_data": script_data
        })
        step_duration = time.time() - step_start
        print(f"⏱️ 视觉指导耗时: {step_duration:.2f} 秒")
        print("-" * 40)
        
        # 转换场景数据
        scenes = []
        for scene_data in script_data.get("scenes", []):
            if isinstance(scene_data, dict):
                # 过滤掉ScriptScene不支持的字段
                filtered_data = {
                    k: v for k, v in scene_data.items() 
                    if k in ['scene_number', 'location', 'time', 'characters', 'dialogue', 
                            'visual_description', 'mood', 'duration_seconds', 'scene_purpose', 
                            'emotional_arc', 'continuity_notes', 'dialogue_analysis']
                }
                scenes.append(ScriptScene(**filtered_data))
            else:
                scenes.append(scene_data)
        
        # 整合最终输出
        final_script = ScriptOutput(
            title=self._generate_title(topic, creative_analysis),
            theme=creative_analysis.get("theme", ""),
            genre=creative_analysis.get("genre", ""),
            total_duration=script_data.get("total_duration", 0),
            characters=character_design.get("characters", []),
            scenes=scenes,
            visual_style=creative_analysis.get("visual_style", ""),
            created_at=datetime.now().isoformat()
        )
        
        # 记录工作流程
        self.workflow_history.append({
            "topic": topic,
            "timestamp": datetime.now().isoformat(),
            "agents_used": list(self.agents.keys()),
            "output": asdict(final_script)
        })
        
        total_duration = time.time() - start_time
        
        print("=" * 60)
        print("🎉 多智能体协作完成!")
        print(f"📊 最终统计:")
        print(f"   📝 剧本标题: {final_script.title}")
        print(f"   🎭 主题类型: {final_script.theme}")
        print(f"   👥 角色数量: {len(final_script.characters)}")
        print(f"   🎬 场景数量: {len(final_script.scenes)}")
        print(f"   ⏱️ 剧本时长: {final_script.total_duration} 秒")
        print(f"   🕐 总耗时: {total_duration:.2f} 秒")
        print("✅ 剧本生成完成!")
        print("=" * 60)
        
        # 打印Token使用总结
        try:
            self.token_logger.print_session_summary()
        except Exception as e:
            print(f"⚠️ Token使用总结失败: {str(e)}")
        
        return final_script
    
    async def generate_script_adaptive_parallel(self, topic: str, progress_callback=None) -> ScriptOutput:
        """自适应并行剧本生成 - 根据系统负载动态调整"""
        import psutil
        
        start_time = time.time()
        
        if progress_callback:
            progress_callback("🎬 开始处理题材", "system", f"题材: {topic}")
        
        print(f"🎬 开始处理题材: {topic}")
        print(f"🧠 启动自适应并行多智能体协作流程...")
        
        # 检测系统资源
        cpu_count = psutil.cpu_count()
        memory_percent = psutil.virtual_memory().percent
        
        # 动态调整并行度
        if memory_percent < 50:
            max_parallel = min(cpu_count, 5)  # 最多5个并行
        elif memory_percent < 70:
            max_parallel = min(cpu_count, 3)  # 最多3个并行
        else:
            max_parallel = 2  # 保守并行
        
        print(f"🔧 系统资源检测: CPU核心数={cpu_count}, 内存使用={memory_percent:.1f}%")
        print(f"🚀 动态并行度设置: {max_parallel}")
        print("=" * 60)
        
        # 前两步保持串行（需要结果作为后续输入）
        creative_analysis = await self._execute_creative_analysis(topic, progress_callback)
        character_design = await self._execute_character_design(creative_analysis, progress_callback)
        
        # 场景生成使用自适应并行
        scenes_outline = creative_analysis.get("story_structure", {}).get("scenes_outline", [])
        total_scenes = len(scenes_outline)
        
        if progress_callback:
            progress_callback(f"🧠 第3步：自适应并行场景生成 (共{total_scenes}场)", "system", 
                            f"并行度: {max_parallel}")
        
        print(f"🧠 第3步：自适应并行场景生成 (共{total_scenes}场)")
        print(f"🔄 使用 {max_parallel} 路并行处理")
        print("=" * 60)
        
        # 自适应并行生成
        all_scenes = await self._adaptive_parallel_generation(
            scenes_outline, creative_analysis, character_design, 
            max_parallel, progress_callback
        )
        
        # 后续步骤
        consistency_result = await self._execute_consistency_check(
            all_scenes, creative_analysis, character_design, progress_callback
        )
        
        # 生成最终剧本
        final_script = self._build_final_script(
            topic, creative_analysis, character_design, all_scenes
        )
        
        total_time = time.time() - start_time
        
        if progress_callback:
            progress_callback(f"🎉 自适应并行生成完成! (总耗时: {total_time:.2f}秒)", "system", 
                            f"效率提升: 预计节省 {(total_scenes * 3 - total_time):.1f}秒")
        
        print("=" * 60)
        print("🎉 自适应并行协作完成!")
        print(f"📊 性能统计:")
        print(f"   🚀 并行度: {max_parallel}")
        print(f"   ⏱️ 总耗时: {total_time:.2f} 秒")
        print(f"   📈 预计效率提升: {((total_scenes * 3) / total_time):.1f}x")
        print("=" * 60)
        
        return final_script
    
    async def _execute_creative_analysis(self, topic: str, progress_callback=None) -> Dict:
        """执行创意分析"""
        if progress_callback:
            progress_callback("📋 第1步：创意总监分析中...", "creative_director", "开始分析题材")
        
        print("📋 第1步：创意总监分析中...")
        step_start = time.time()
        creative_analysis = await self.agents["creative_director"].process({"topic": topic})
        step_duration = time.time() - step_start
        
        if progress_callback:
            progress_callback(f"✅ 创意分析完成 (耗时: {step_duration:.2f}秒)", "creative_director", 
                            f"主题: {creative_analysis.get('theme', '')}")
        
        print(f"⏱️ 创意分析耗时: {step_duration:.2f} 秒")
        return creative_analysis
    
    async def _execute_character_design(self, creative_analysis: Dict, progress_callback=None) -> Dict:
        """执行角色设计"""
        if progress_callback:
            progress_callback("👥 第2步：角色设计师工作中...", "character_designer", "开始设计角色")
        
        print("👥 第2步：角色设计师工作中...")
        step_start = time.time()
        character_design = await self.agents["character_designer"].process({"creative_analysis": creative_analysis})
        step_duration = time.time() - step_start
        
        if progress_callback:
            characters = character_design.get('characters', [])
            detail_text = f"创建了 {len(characters)} 个角色"
            progress_callback(f"✅ 角色设计完成 (耗时: {step_duration:.2f}秒)", "character_designer", detail_text)
        
        print(f"⏱️ 角色设计耗时: {step_duration:.2f} 秒")
        return character_design
    
    async def _adaptive_parallel_generation(self, scenes_outline: List[str], 
                                          creative_analysis: Dict, 
                                          character_design: Dict,
                                          max_parallel: int,
                                          progress_callback=None) -> List[Dict]:
        """自适应并行场景生成"""
        total_scenes = len(scenes_outline)
        all_scenes = [None] * total_scenes  # 预分配结果数组
        
        # 创建信号量控制并发数
        semaphore = asyncio.Semaphore(max_parallel)
        
        async def generate_single_scene_with_semaphore(scene_index: int):
            async with semaphore:
                scene_number = scene_index + 1
                scene_outline = scenes_outline[scene_index]
                
                if progress_callback:
                    progress_callback(f"🔄 第{scene_number}场：开始处理...", "system", scene_outline)
                
                try:
                    # 生成场景（包含所有子步骤）
                    scene_data = await self._generate_complete_scene(
                        scene_number, scene_outline, creative_analysis, character_design
                    )
                    
                    all_scenes[scene_index] = scene_data
                    
                    if progress_callback:
                        progress_callback(f"✅ 第{scene_number}场：完成", "system", 
                                        f"地点: {scene_data.get('location', '')}")
                    
                    print(f"✅ 第{scene_number}场完成")
                    
                except Exception as e:
                    error_msg = f"第{scene_number}场并发生成失败: {e}"
                    print(f"❌ {error_msg}")
                    raise RuntimeError(error_msg)
        
        # 创建所有任务
        tasks = [generate_single_scene_with_semaphore(i) for i in range(total_scenes)]
        
        # 执行所有任务
        generation_start = time.time()
        await asyncio.gather(*tasks)
        generation_duration = time.time() - generation_start
        
        print(f"🎉 自适应并行生成完成! 耗时: {generation_duration:.2f}秒")
        print(f"📊 平均每场景: {generation_duration/total_scenes:.2f}秒")
        
        return [scene for scene in all_scenes if scene is not None]
    
    async def _generate_complete_scene(self, scene_number: int, scene_outline: str,
                                     creative_analysis: Dict, character_design: Dict) -> Dict:
        """生成完整场景（包含所有处理步骤）"""
        # 构建场景上下文
        scene_context = {
            "scene_number": scene_number,
            "scene_outline": scene_outline,
            "creative_analysis": creative_analysis,
            "character_design": character_design,
            "previous_scenes": []  # 并行模式下简化
        }
        
        # 1. 场景编剧生成基础内容
        scene_data = await self.agents["scene_writer"].generate_scene(scene_context)
        
        # 2. 对话编剧和视觉导演并行处理
        dialogue_task = self.agents["dialogue_writer"].enhance_scene_dialogue(scene_data, scene_context)
        visual_task = self.agents["visual_director"].design_scene_visual(scene_data, scene_context)
        
        # 并行执行
        dialogue_result, visual_result = await asyncio.gather(
            dialogue_task, visual_task, return_exceptions=True
        )
        
        # 合并结果
        if not isinstance(dialogue_result, Exception) and dialogue_result:
            if "enhanced_dialogue" in dialogue_result:
                scene_data["dialogue"] = dialogue_result["enhanced_dialogue"]
            scene_data["dialogue_analysis"] = dialogue_result.get("dialogue_analysis", "")
        
        if not isinstance(visual_result, Exception) and visual_result:
            scene_data["visual_design"] = visual_result
            scene_data["camera_design"] = visual_result.get("camera_design", {})
            scene_data["lighting_design"] = visual_result.get("lighting_design", {})
        
        return scene_data
    
    async def _execute_consistency_check(self, all_scenes: List[Dict], 
                                       creative_analysis: Dict, 
                                       character_design: Dict,
                                       progress_callback=None) -> Dict:
        """执行一致性检查"""
        if progress_callback:
            progress_callback("🔍 第4步：一致性检查中...", "consistency_checker", "检查场景间连贯性")
        
        print("🔍 第4步：一致性检查中...")
        consistency_start = time.time()
        consistency_result = await self.agents["consistency_checker"].check_consistency(
            all_scenes, creative_analysis, character_design
        )
        consistency_duration = time.time() - consistency_start
        
        if progress_callback:
            overall_score = consistency_result.get("consistency_analysis", {}).get("overall_score", 0)
            progress_callback(f"✅ 一致性检查完成 (耗时: {consistency_duration:.2f}秒)", "consistency_checker", 
                            f"评分: {overall_score}/100")
        
        print(f"⏱️ 一致性检查耗时: {consistency_duration:.2f} 秒")
        return consistency_result
    
    def _build_final_script(self, topic: str, creative_analysis: Dict, 
                          character_design: Dict, all_scenes: List[Dict]) -> ScriptOutput:
        """构建最终剧本"""
        scenes = []
        for scene_data in all_scenes:
            if isinstance(scene_data, dict):
                filtered_data = {
                    k: v for k, v in scene_data.items() 
                    if k in ['scene_number', 'location', 'time', 'characters', 'dialogue', 
                            'visual_description', 'mood', 'duration_seconds', 'scene_purpose', 
                            'emotional_arc', 'continuity_notes', 'dialogue_analysis']
                }
                scenes.append(ScriptScene(**filtered_data))
            else:
                scenes.append(scene_data)
        
        return ScriptOutput(
            title=self._generate_title(topic, creative_analysis),
            theme=creative_analysis.get("theme", ""),
            genre=creative_analysis.get("genre", ""),
            total_duration=len(scenes) * 45,
            characters=character_design.get("characters", []),
            scenes=scenes,
            visual_style=creative_analysis.get("visual_style", {}).get("overall_style", ""),
            created_at=datetime.now().isoformat()
        )
    
    async def regenerate_scene(self, scene_number: int, script_data: Dict, 
                             regeneration_notes: str = "") -> Dict[str, Any]:
        """重新生成指定场景"""
        print(f"🔄 开始重新生成第{scene_number}场")
        
        scenes = script_data.get("scenes", [])
        creative_analysis = script_data.get("creative_analysis", {})
        character_design = script_data.get("character_design", {})
        
        if scene_number < 1 or scene_number > len(scenes):
            raise ValueError(f"场景编号 {scene_number} 超出范围 (1-{len(scenes)})")
        
        # 获取场景大纲
        scenes_outline = creative_analysis.get("story_structure", {}).get("scenes_outline", [])
        if scene_number <= len(scenes_outline):
            scene_outline = scenes_outline[scene_number - 1]
        else:
            scene_outline = f"第{scene_number}场场景"
        
        # 如果有用户备注，添加到场景大纲中
        if regeneration_notes:
            scene_outline += f" (用户要求: {regeneration_notes})"
        
        # 获取前序场景作为上下文
        previous_scenes = scenes[:scene_number-1] if scene_number > 1 else []
        
        # 构建场景上下文
        scene_context = {
            "scene_number": scene_number,
            "scene_outline": scene_outline,
            "creative_analysis": creative_analysis,
            "character_design": character_design,
            "previous_scenes": previous_scenes,
            "regeneration_notes": regeneration_notes
        }
        
        print(f"📝 场景大纲: {scene_outline}")
        if regeneration_notes:
            print(f"📋 用户要求: {regeneration_notes}")
        
        # 重新生成场景
        new_scene_data = await self._generate_single_scene(
            scene_number=scene_number,
            scene_outline=scene_outline,
            creative_analysis=creative_analysis,
            character_design=character_design,
            previous_scenes=previous_scenes
        )
        
        # 优化对话
        enhanced_dialogue = await self.agents["dialogue_writer"].enhance_scene_dialogue(
            new_scene_data, scene_context
        )
        
        if enhanced_dialogue and "enhanced_dialogue" in enhanced_dialogue:
            new_scene_data["dialogue"] = enhanced_dialogue["enhanced_dialogue"]
            new_scene_data["dialogue_analysis"] = enhanced_dialogue.get("dialogue_analysis", "")
        
        # 设计视觉
        visual_design = await self.agents["visual_director"].design_scene_visual(
            new_scene_data, scene_context
        )
        
        if visual_design:
            new_scene_data["visual_design"] = visual_design
            new_scene_data["camera_design"] = visual_design.get("camera_design", {})
            new_scene_data["lighting_design"] = visual_design.get("lighting_design", {})
        
        print(f"✅ 第{scene_number}场重新生成完成")
        return new_scene_data
    
    def _generate_title(self, topic: str, creative_analysis: Dict) -> str:
        """生成剧本标题"""
        theme = creative_analysis.get("theme", "")
        if "浪漫" in theme:
            return f"邂逅·{topic}"
        elif "职场" in theme:
            return f"奋斗·{topic}"
        else:
            return f"故事·{topic}"
    
    def export_script(self, script: ScriptOutput, format_type: str = "json") -> str:
        """导出剧本"""
        if format_type == "json":
            return json.dumps(asdict(script), ensure_ascii=False, indent=2)
        elif format_type == "markdown":
            return self._export_to_markdown(script)
        else:
            return str(script)
    
    def _export_to_markdown(self, script: ScriptOutput) -> str:
        """导出为Markdown格式"""
        md_content = f"""# {script.title}

**主题**: {script.theme}
**类型**: {script.genre}  
**总时长**: {script.total_duration}秒
**创建时间**: {script.created_at}

## 角色介绍

"""
        for char in script.characters:
            md_content += f"### {char['name']}\n"
            md_content += f"- **年龄**: {char.get('age', '未知')}\n"
            md_content += f"- **职业**: {char.get('occupation', '未知')}\n"
            md_content += f"- **性格**: {char.get('personality', '未描述')}\n"
            md_content += f"- **外貌**: {char.get('appearance', '未描述')}\n\n"
        
        md_content += "## 剧本内容\n\n"
        
        for scene in script.scenes:
            md_content += f"### 第{scene.scene_number}场\n\n"
            md_content += f"**地点**: {scene.location}  \n"
            md_content += f"**时间**: {scene.time}  \n"
            md_content += f"**角色**: {', '.join(scene.characters)}  \n"
            md_content += f"**时长**: {scene.duration_seconds}秒\n\n"
            md_content += f"**场景描述**: {scene.visual_description}\n\n"
            md_content += "**对话内容**:\n\n"
            
            for dialogue in scene.dialogue:
                md_content += f"**{dialogue['character']}**: {dialogue['line']}\n"
                md_content += f"*({dialogue['action']})*\n\n"
        
        return md_content


# 使用示例
async def main():
    """主函数示例"""
    orchestrator = AIMultiAgentOrchestrator()
    
    # 测试题材
    topic = "深夜便利店的温暖相遇"
    
    try:
        script = await orchestrator.generate_script(topic)
        
        print(f"\n✅ 成功生成剧本: {script.title}")
        print(f"主题: {script.theme}")
        print(f"角色数: {len(script.characters)}")
        print(f"场景数: {len(script.scenes)}")
        
        # 导出为JSON
        json_output = orchestrator.export_script(script, "json")
        print(f"\n📄 JSON格式输出已生成 (长度: {len(json_output)} 字符)")
        
        # 导出为Markdown
        md_output = orchestrator.export_script(script, "markdown")
        print(f"📝 Markdown格式输出已生成 (长度: {len(md_output)} 字符)")
        
    except Exception as e:
        print(f"❌ 生成失败: {str(e)}")


if __name__ == "__main__":
    asyncio.run(main())