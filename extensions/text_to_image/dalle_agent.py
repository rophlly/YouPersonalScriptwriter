"""
DALL-E文生图Agent
DALL-E Text-to-Image Agent

支持OpenAI DALL-E系列模型：
- DALL-E 3
- DALL-E 2
"""

import aiohttp
import asyncio
import os
import time
from typing import Dict, List, Any, Optional
import json

from .base_agent import BaseTextToImageAgent, ImageGenerationRequest, ImageGenerationResult


class DALLEAgent(BaseTextToImageAgent):
    """DALL-E文生图Agent"""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("DALL-E", config)
        
        # API配置
        self.api_key = self.config.get('api_key', os.getenv('OPENAI_API_KEY', ''))
        self.model = self.config.get('model', 'dall-e-3')  # dall-e-2 或 dall-e-3
        self.api_url = self.config.get('api_url', 'https://api.openai.com/v1/images/generations')
        self.timeout = self.config.get('timeout', 120)
        
        # 模型限制
        self.model_limits = {
            'dall-e-2': {
                'max_prompt_length': 1000,
                'sizes': ['256x256', '512x512', '1024x1024'],
                'max_batch_size': 10
            },
            'dall-e-3': {
                'max_prompt_length': 4000,
                'sizes': ['1024x1024', '1792x1024', '1024x1792'],
                'max_batch_size': 1
            }
        }
    
    async def generate_image(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        """生成图片"""
        start_time = time.time()
        
        try:
            # 检查API密钥
            if not self.api_key:
                return ImageGenerationResult(
                    success=False,
                    image_paths=[],
                    prompt_used=request.prompt,
                    generation_time=time.time() - start_time,
                    model_info={},
                    error_message="OpenAI API密钥未配置"
                )
            
            # 优化提示词
            optimized_prompt = self.optimize_dalle_prompt(request.prompt, request.style)
            
            # 调整参数以符合DALL-E限制
            size = self.adjust_size(request.width, request.height)
            batch_size = min(request.batch_size, self.model_limits[self.model]['max_batch_size'])
            
            # 构建API请求
            payload = {
                "model": self.model,
                "prompt": optimized_prompt,
                "n": batch_size,
                "size": size,
                "quality": "hd" if request.quality == "high" else "standard",
                "response_format": "url"
            }
            
            # DALL-E 3特有参数
            if self.model == 'dall-e-3':
                payload["style"] = "vivid" if request.style == "artistic" else "natural"
            
            # 发送请求
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.timeout)) as session:
                async with session.post(
                    self.api_url,
                    json=payload,
                    headers=headers
                ) as response:
                    
                    if response.status != 200:
                        error_data = await response.json()
                        error_message = error_data.get('error', {}).get('message', f'HTTP {response.status}')
                        return ImageGenerationResult(
                            success=False,
                            image_paths=[],
                            prompt_used=optimized_prompt,
                            generation_time=time.time() - start_time,
                            model_info={},
                            error_message=f"DALL-E API错误: {error_message}"
                        )
                    
                    result_data = await response.json()
            
            # 下载生成的图片
            image_paths = []
            if 'data' in result_data:
                for i, img_data in enumerate(result_data['data']):
                    img_url = img_data['url']
                    
                    # 下载图片
                    async with aiohttp.ClientSession() as session:
                        async with session.get(img_url) as img_response:
                            if img_response.status == 200:
                                # 生成文件名
                                timestamp = int(time.time())
                                filename = f"dalle_{self.model}_{timestamp}_{i+1}.png"
                                filepath = os.path.join(self.output_dir, filename)
                                
                                # 保存图片
                                with open(filepath, 'wb') as f:
                                    f.write(await img_response.read())
                                
                                image_paths.append(filepath)
            
            # 模型信息
            model_info = {
                "model": self.model,
                "size": size,
                "quality": payload.get('quality', 'standard'),
                "style": payload.get('style', 'natural') if self.model == 'dall-e-3' else 'default'
            }
            
            generation_time = time.time() - start_time
            
            result = ImageGenerationResult(
                success=True,
                image_paths=image_paths,
                prompt_used=optimized_prompt,
                generation_time=generation_time,
                model_info=model_info,
                metadata={
                    "original_prompt": request.prompt,
                    "revised_prompt": result_data.get('data', [{}])[0].get('revised_prompt', ''),
                    "parameters": payload
                }
            )
            
            # 保存元数据
            self.save_metadata(result, request)
            
            return result
            
        except asyncio.TimeoutError:
            return ImageGenerationResult(
                success=False,
                image_paths=[],
                prompt_used=request.prompt,
                generation_time=time.time() - start_time,
                model_info={},
                error_message="请求超时"
            )
        
        except Exception as e:
            return ImageGenerationResult(
                success=False,
                image_paths=[],
                prompt_used=request.prompt,
                generation_time=time.time() - start_time,
                model_info={},
                error_message=f"生成失败: {str(e)}"
            )
    
    async def is_available(self) -> bool:
        """检查DALL-E服务是否可用"""
        if not self.api_key:
            return False
        
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            # 发送一个简单的测试请求
            test_payload = {
                "model": self.model,
                "prompt": "test",
                "n": 1,
                "size": "1024x1024"
            }
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
                async with session.post(
                    self.api_url,
                    json=test_payload,
                    headers=headers
                ) as response:
                    # 即使是错误响应，只要能连接到API就说明服务可用
                    return response.status in [200, 400, 401, 429]
        except:
            return False
    
    def optimize_dalle_prompt(self, original_prompt: str, style: str = "realistic") -> str:
        """针对DALL-E优化提示词"""
        # DALL-E更喜欢详细的描述性语言
        optimized = original_prompt.strip()
        
        # 检查提示词长度
        max_length = self.model_limits[self.model]['max_prompt_length']
        if len(optimized) > max_length:
            optimized = optimized[:max_length-3] + "..."
        
        # DALL-E风格优化
        style_enhancements = {
            "realistic": "photorealistic, high detail, professional photography",
            "artistic": "artistic, creative, imaginative, expressive",
            "cinematic": "cinematic, dramatic lighting, movie scene, professional cinematography",
            "anime": "anime style, manga, Japanese animation style"
        }
        
        if style in style_enhancements and len(optimized) + len(style_enhancements[style]) + 2 < max_length:
            optimized += f", {style_enhancements[style]}"
        
        return optimized
    
    def adjust_size(self, width: int, height: int) -> str:
        """调整尺寸以符合DALL-E支持的尺寸"""
        available_sizes = self.model_limits[self.model]['sizes']
        
        # 计算最接近的尺寸
        target_ratio = width / height
        best_size = available_sizes[0]
        best_diff = float('inf')
        
        for size in available_sizes:
            w, h = map(int, size.split('x'))
            ratio = w / h
            diff = abs(ratio - target_ratio)
            
            if diff < best_diff:
                best_diff = diff
                best_size = size
        
        return best_size
    
    def create_negative_prompt(self, style: str = "realistic") -> str:
        """DALL-E不支持负面提示词，返回空字符串"""
        return ""