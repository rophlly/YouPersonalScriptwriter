"""
Stable Diffusion文生图Agent
Stable Diffusion Text-to-Image Agent

支持多种Stable Diffusion服务：
- Automatic1111 WebUI API
- ComfyUI API
- Stability AI API
- 本地部署的SD服务
"""

import aiohttp
import asyncio
import base64
import io
import json
import os
from PIL import Image
from typing import Dict, List, Any, Optional
import time

from .base_agent import BaseTextToImageAgent, ImageGenerationRequest, ImageGenerationResult


class StableDiffusionAgent(BaseTextToImageAgent):
    """Stable Diffusion文生图Agent"""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("Stable Diffusion", config)
        
        # API配置
        self.api_url = self.config.get('api_url', 'http://localhost:7860')
        self.api_key = self.config.get('api_key', '')
        self.model_name = self.config.get('model_name', 'sd_xl_base_1.0.safetensors')
        self.timeout = self.config.get('timeout', 300)
        
        # 默认参数
        self.default_params = {
            'sampler_name': self.config.get('sampler', 'DPM++ 2M Karras'),
            'scheduler': self.config.get('scheduler', 'karras'),
            'enable_hr': self.config.get('enable_hr', False),
            'hr_scale': self.config.get('hr_scale', 2.0),
            'hr_upscaler': self.config.get('hr_upscaler', 'Latent'),
        }
    
    async def generate_image(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        """生成图片"""
        start_time = time.time()
        
        try:
            # 优化提示词
            optimized_prompt = self.optimize_prompt(request.prompt, request.style)
            negative_prompt = request.negative_prompt or self.create_negative_prompt(request.style)
            
            # 构建API请求
            payload = {
                "prompt": optimized_prompt,
                "negative_prompt": negative_prompt,
                "width": request.width,
                "height": request.height,
                "steps": request.steps,
                "cfg_scale": request.cfg_scale,
                "seed": request.seed if request.seed > 0 else -1,
                "batch_size": request.batch_size,
                "n_iter": 1,
                "restore_faces": True,
                "tiling": False,
                "do_not_save_samples": False,
                "do_not_save_grid": True,
                **self.default_params
            }
            
            # 发送请求
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.timeout)) as session:
                headers = {}
                if self.api_key:
                    headers['Authorization'] = f'Bearer {self.api_key}'
                
                async with session.post(
                    f"{self.api_url}/sdapi/v1/txt2img",
                    json=payload,
                    headers=headers
                ) as response:
                    
                    if response.status != 200:
                        error_text = await response.text()
                        return ImageGenerationResult(
                            success=False,
                            image_paths=[],
                            prompt_used=optimized_prompt,
                            generation_time=time.time() - start_time,
                            model_info={},
                            error_message=f"API请求失败: {response.status} - {error_text}"
                        )
                    
                    result_data = await response.json()
            
            # 处理返回的图片
            image_paths = []
            if 'images' in result_data and result_data['images']:
                for i, img_base64 in enumerate(result_data['images']):
                    # 解码base64图片
                    img_data = base64.b64decode(img_base64)
                    img = Image.open(io.BytesIO(img_data))
                    
                    # 生成文件名
                    timestamp = int(time.time())
                    filename = f"sd_{timestamp}_{i+1}.png"
                    filepath = os.path.join(self.output_dir, filename)
                    
                    # 保存图片
                    img.save(filepath, "PNG")
                    image_paths.append(filepath)
            
            # 获取模型信息
            model_info = {
                "model": self.model_name,
                "sampler": payload.get('sampler_name', ''),
                "steps": payload['steps'],
                "cfg_scale": payload['cfg_scale'],
                "seed": result_data.get('seed', -1)
            }
            
            generation_time = time.time() - start_time
            
            result = ImageGenerationResult(
                success=True,
                image_paths=image_paths,
                prompt_used=optimized_prompt,
                generation_time=generation_time,
                model_info=model_info,
                metadata={
                    "negative_prompt": negative_prompt,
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
        """检查Stable Diffusion服务是否可用"""
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
                async with session.get(f"{self.api_url}/sdapi/v1/options") as response:
                    return response.status == 200
        except:
            return False
    
    async def get_models(self) -> List[str]:
        """获取可用模型列表"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.api_url}/sdapi/v1/sd-models") as response:
                    if response.status == 200:
                        models_data = await response.json()
                        return [model['title'] for model in models_data]
            return []
        except:
            return []
    
    async def get_samplers(self) -> List[str]:
        """获取可用采样器列表"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.api_url}/sdapi/v1/samplers") as response:
                    if response.status == 200:
                        samplers_data = await response.json()
                        return [sampler['name'] for sampler in samplers_data]
            return []
        except:
            return []
    
    def optimize_prompt(self, original_prompt: str, style: str = "realistic") -> str:
        """针对Stable Diffusion优化提示词"""
        optimized = super().optimize_prompt(original_prompt, style)
        
        # SD特定的优化
        sd_quality_terms = [
            "masterpiece", "best quality", "ultra detailed",
            "perfect composition", "beautiful lighting"
        ]
        
        # 根据风格添加SD特定标签
        sd_style_terms = {
            "realistic": ["realistic", "photorealistic", "hyperrealistic"],
            "anime": ["anime", "manga style", "cel shading", "vibrant colors"],
            "artistic": ["digital painting", "concept art", "artstation"],
            "cinematic": ["cinematic shot", "movie still", "dramatic lighting", "depth of field"]
        }
        
        if style in sd_style_terms:
            optimized += ", " + ", ".join(sd_style_terms[style])
        
        optimized += ", " + ", ".join(sd_quality_terms)
        
        return optimized
    
    def create_negative_prompt(self, style: str = "realistic") -> str:
        """创建SD专用负面提示词"""
        base_negative = super().create_negative_prompt(style)
        
        # SD特定的负面词汇
        sd_negative = [
            "worst quality", "low quality", "normal quality",
            "lowres", "bad anatomy", "bad hands", "text", "error",
            "missing fingers", "extra digit", "fewer digits",
            "cropped", "jpeg artifacts", "signature", "watermark",
            "username", "blurry", "bad feet", "poorly drawn hands",
            "poorly drawn face", "mutation", "deformed", "ugly",
            "bad proportions", "extra limbs", "extra arms", "extra legs",
            "malformed limbs", "fused fingers", "too many fingers",
            "long neck", "cross-eyed", "mutated hands", "polar lowres",
            "bad body", "bad proportions", "gross proportions"
        ]
        
        return base_negative + ", " + ", ".join(sd_negative)