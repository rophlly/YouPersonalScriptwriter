"""
Runway ML文生视频Agent
Runway ML Text-to-Video Agent

支持Runway ML的Gen-2和Gen-3模型
"""

import aiohttp
import asyncio
import os
import time
import json
from typing import Dict, List, Any, Optional

from .base_agent import BaseTextToVideoAgent, VideoGenerationRequest, VideoGenerationResult


class RunwayAgent(BaseTextToVideoAgent):
    """Runway ML文生视频Agent"""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("Runway ML", config)
        
        # API配置
        self.api_key = self.config.get('api_key', os.getenv('RUNWAY_API_KEY', ''))
        self.api_url = self.config.get('api_url', 'https://api.runwayml.com/v1')
        self.model = self.config.get('model', 'gen3a_turbo')  # gen2, gen3a_turbo, gen3a
        self.timeout = self.config.get('timeout', 600)  # 10分钟超时
        
        # 模型限制
        self.model_limits = {
            'gen2': {
                'max_duration': 4.0,
                'resolutions': ['1280x768', '768x1280', '1408x768', '768x1408'],
                'max_prompt_length': 500
            },
            'gen3a_turbo': {
                'max_duration': 10.0,
                'resolutions': ['1280x768', '768x1280', '1408x768', '768x1408'],
                'max_prompt_length': 500
            },
            'gen3a': {
                'max_duration': 10.0,
                'resolutions': ['1280x768', '768x1280', '1408x768', '768x1408'],
                'max_prompt_length': 500
            }
        }
    
    async def generate_video(self, request: VideoGenerationRequest) -> VideoGenerationResult:
        """生成视频"""
        start_time = time.time()
        
        try:
            # 检查API密钥
            if not self.api_key:
                return VideoGenerationResult(
                    success=False,
                    video_path="",
                    prompt_used=request.prompt,
                    generation_time=time.time() - start_time,
                    error_message="Runway API密钥未配置"
                )
            
            # 验证请求参数
            validation_errors = self.validate_request(request)
            if validation_errors:
                return VideoGenerationResult(
                    success=False,
                    video_path="",
                    prompt_used=request.prompt,
                    generation_time=time.time() - start_time,
                    error_message=f"参数验证失败: {', '.join(validation_errors)}"
                )
            
            # 优化提示词
            optimized_prompt = self.optimize_runway_prompt(request.prompt, request.style)
            
            # 调整参数以符合Runway限制
            duration = min(request.duration, self.model_limits[self.model]['max_duration'])
            resolution = self.adjust_resolution(request.width, request.height)
            
            # 构建API请求
            payload = {
                "model": self.model,
                "prompt": optimized_prompt,
                "duration": duration,
                "resolution": resolution,
                "motion": request.motion_strength,
                "seed": request.seed if request.seed > 0 else None
            }
            
            # 添加参考图片(如果有)
            if request.reference_image and os.path.exists(request.reference_image):
                # 上传参考图片
                image_url = await self.upload_reference_image(request.reference_image)
                if image_url:
                    payload["image"] = image_url
            
            # 发送生成请求
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.timeout)) as session:
                # 创建生成任务
                async with session.post(
                    f"{self.api_url}/generate",
                    json=payload,
                    headers=headers
                ) as response:
                    
                    if response.status != 200:
                        error_data = await response.json()
                        error_message = error_data.get('error', {}).get('message', f'HTTP {response.status}')
                        return VideoGenerationResult(
                            success=False,
                            video_path="",
                            prompt_used=optimized_prompt,
                            generation_time=time.time() - start_time,
                            error_message=f"Runway API错误: {error_message}"
                        )
                    
                    task_data = await response.json()
                    task_id = task_data.get('id')
                
                if not task_id:
                    return VideoGenerationResult(
                        success=False,
                        video_path="",
                        prompt_used=optimized_prompt,
                        generation_time=time.time() - start_time,
                        error_message="未能获取任务ID"
                    )
                
                # 轮询任务状态
                video_url = await self.poll_task_status(session, task_id, headers)
                
                if not video_url:
                    return VideoGenerationResult(
                        success=False,
                        video_path="",
                        prompt_used=optimized_prompt,
                        generation_time=time.time() - start_time,
                        error_message="视频生成失败或超时"
                    )
                
                # 下载视频
                video_path = await self.download_video(session, video_url)
                
                if not video_path:
                    return VideoGenerationResult(
                        success=False,
                        video_path="",
                        prompt_used=optimized_prompt,
                        generation_time=time.time() - start_time,
                        error_message="视频下载失败"
                    )
            
            # 获取视频信息
            video_info = self.get_video_info(video_path)
            
            # 创建缩略图
            thumbnail_path = self.create_thumbnail(video_path)
            
            # 模型信息
            model_info = {
                "model": self.model,
                "resolution": resolution,
                "duration": duration,
                "motion_strength": request.motion_strength
            }
            
            generation_time = time.time() - start_time
            
            result = VideoGenerationResult(
                success=True,
                video_path=video_path,
                thumbnail_path=thumbnail_path,
                prompt_used=optimized_prompt,
                generation_time=generation_time,
                duration=video_info.get('duration', duration),
                fps=video_info.get('fps', 24),
                resolution=video_info.get('resolution', resolution),
                file_size=video_info.get('file_size', 0),
                model_info=model_info,
                metadata={
                    "task_id": task_id,
                    "original_prompt": request.prompt,
                    "parameters": payload
                }
            )
            
            # 保存元数据
            self.save_metadata(result, request)
            
            return result
            
        except asyncio.TimeoutError:
            return VideoGenerationResult(
                success=False,
                video_path="",
                prompt_used=request.prompt,
                generation_time=time.time() - start_time,
                error_message="请求超时"
            )
        
        except Exception as e:
            return VideoGenerationResult(
                success=False,
                video_path="",
                prompt_used=request.prompt,
                generation_time=time.time() - start_time,
                error_message=f"生成失败: {str(e)}"
            )
    
    async def poll_task_status(self, session: aiohttp.ClientSession, task_id: str, 
                              headers: Dict[str, str], max_wait: int = 600) -> Optional[str]:
        """轮询任务状态"""
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            try:
                async with session.get(
                    f"{self.api_url}/tasks/{task_id}",
                    headers=headers
                ) as response:
                    
                    if response.status == 200:
                        task_data = await response.json()
                        status = task_data.get('status')
                        
                        if status == 'SUCCEEDED':
                            return task_data.get('output', {}).get('url')
                        elif status == 'FAILED':
                            return None
                        elif status in ['PENDING', 'RUNNING']:
                            # 继续等待
                            await asyncio.sleep(5)
                        else:
                            return None
                    else:
                        await asyncio.sleep(5)
            
            except Exception:
                await asyncio.sleep(5)
        
        return None
    
    async def download_video(self, session: aiohttp.ClientSession, video_url: str) -> Optional[str]:
        """下载视频"""
        try:
            async with session.get(video_url) as response:
                if response.status == 200:
                    # 生成文件名
                    timestamp = int(time.time())
                    filename = f"runway_{self.model}_{timestamp}.mp4"
                    filepath = os.path.join(self.output_dir, filename)
                    
                    # 保存视频
                    with open(filepath, 'wb') as f:
                        async for chunk in response.content.iter_chunked(8192):
                            f.write(chunk)
                    
                    return filepath
            
            return None
        except Exception:
            return None
    
    async def upload_reference_image(self, image_path: str) -> Optional[str]:
        """上传参考图片"""
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}'
            }
            
            async with aiohttp.ClientSession() as session:
                with open(image_path, 'rb') as f:
                    data = aiohttp.FormData()
                    data.add_field('file', f, filename=os.path.basename(image_path))
                    
                    async with session.post(
                        f"{self.api_url}/upload",
                        data=data,
                        headers=headers
                    ) as response:
                        
                        if response.status == 200:
                            upload_data = await response.json()
                            return upload_data.get('url')
            
            return None
        except Exception:
            return None
    
    async def is_available(self) -> bool:
        """检查Runway服务是否可用"""
        if not self.api_key:
            return False
        
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
                async with session.get(
                    f"{self.api_url}/account",
                    headers=headers
                ) as response:
                    return response.status == 200
        except:
            return False
    
    def optimize_runway_prompt(self, original_prompt: str, style: str = "realistic") -> str:
        """针对Runway优化提示词"""
        optimized = original_prompt.strip()
        
        # 检查提示词长度
        max_length = self.model_limits[self.model]['max_prompt_length']
        if len(optimized) > max_length:
            optimized = optimized[:max_length-3] + "..."
        
        # Runway特定的优化
        runway_enhancements = {
            "realistic": "realistic, natural motion, smooth camera movement",
            "cinematic": "cinematic, professional cinematography, dramatic lighting, film quality",
            "artistic": "artistic, creative, stylized, expressive movement",
            "anime": "anime style, animated, smooth animation, vibrant colors"
        }
        
        if style in runway_enhancements:
            enhancement = runway_enhancements[style]
            if len(optimized) + len(enhancement) + 2 < max_length:
                optimized += f", {enhancement}"
        
        return optimized
    
    def adjust_resolution(self, width: int, height: int) -> str:
        """调整分辨率以符合Runway支持的分辨率"""
        available_resolutions = self.model_limits[self.model]['resolutions']
        
        # 计算最接近的分辨率
        target_ratio = width / height
        best_resolution = available_resolutions[0]
        best_diff = float('inf')
        
        for resolution in available_resolutions:
            w, h = map(int, resolution.split('x'))
            ratio = w / h
            diff = abs(ratio - target_ratio)
            
            if diff < best_diff:
                best_diff = diff
                best_resolution = resolution
        
        return best_resolution