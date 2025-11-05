# -*- coding: utf-8 -*-
"""
智能体基础类
Base Agent Class
"""

import asyncio
import json
import os
import time
from typing import Dict, List, Any, Optional
from abc import ABC, abstractmethod
from datetime import datetime
from openai import OpenAI

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.config import Config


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
                usage = response.usage
                if usage:
                    prompt_tokens = usage.prompt_tokens
                    completion_tokens = usage.completion_tokens
                    total_tokens = usage.total_tokens
                    print(f"🔢 Token使用: 输入={prompt_tokens}, 输出={completion_tokens}, 总计={total_tokens}")
                else:
                    print("⚠️ 未获取到Token使用信息")
            except Exception as token_error:
                print(f"⚠️ Token统计失败: {str(token_error)}")
            
            return response_content
            
        except Exception as e:
            print(f"❌ DeepSeek API调用失败: {str(e)}")
            raise e


class BaseAgent(ABC):
    """智能体基类"""
    
    def __init__(self, name: str, role: str, system_prompt: str):
        self.name = name
        self.role = role
        self.system_prompt = system_prompt
        self.memory: List[Dict[str, Any]] = []
        self.client = DeepSeekClient()
        self._orchestrator = None  # 协调器引用，用于Token记录
    
    async def call_ai(self, user_prompt: str, context: Dict[str, Any] = None) -> str:
        """调用AI进行处理"""
        print(f"🤖 {self.name} 开始AI调用")
        
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        try:
            response = await self.client.chat_completion(
                messages=messages,
                model=Config.DEEPSEEK_MODEL,
                temperature=Config.TEMPERATURE,
                max_tokens=Config.MAX_TOKENS
            )
            
            print(f"✅ {self.name} AI调用完成")
            
            # 记录Token使用（如果有协调器引用）
            if self._orchestrator and hasattr(self._orchestrator, 'token_logger'):
                try:
                    self._orchestrator.token_logger.log_usage(
                        agent_name=self.name,
                        prompt_tokens=0,  # 实际值需要从response中获取
                        completion_tokens=0,
                        total_tokens=0,
                        model=Config.DEEPSEEK_MODEL,
                        context=context or {}
                    )
                except Exception as log_error:
                    print(f"⚠️ Token记录失败: {str(log_error)}")
            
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
    
    def get_memory(self, limit: int = 10) -> List[Dict[str, Any]]:
        """获取最近的记忆"""
        return self.memory[-limit:] if self.memory else []
    
    def clear_memory(self):
        """清空记忆"""
        self.memory.clear()
    
    @abstractmethod
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理输入数据 - 抽象方法，子类必须实现"""
        pass
    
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