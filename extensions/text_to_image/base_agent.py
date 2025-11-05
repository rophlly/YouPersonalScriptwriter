"""
文生图基础Agent类
Base Text-to-Image Agent Class
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import os
import time


@dataclass
class ImageGenerationRequest:
    """图片生成请求"""
    prompt: str                    # 主要提示词
    negative_prompt: str = ""      # 负面提示词
    width: int = 1024             # 图片宽度
    height: int = 1024            # 图片高度
    steps: int = 20               # 生成步数
    cfg_scale: float = 7.0        # CFG引导强度
    seed: int = -1                # 随机种子
    batch_size: int = 1           # 批量大小
    style: str = "realistic"      # 风格类型
    quality: str = "standard"     # 质量等级


@dataclass
class ImageGenerationResult:
    """图片生成结果"""
    success: bool                 # 是否成功
    image_paths: List[str]        # 生成的图片路径
    prompt_used: str              # 实际使用的提示词
    generation_time: float        # 生成耗时
    model_info: Dict[str, Any]    # 模型信息
    error_message: str = ""       # 错误信息
    metadata: Dict[str, Any] = None  # 额外元数据


class BaseTextToImageAgent(ABC):
    """文生图基础Agent类"""
    
    def __init__(self, name: str, config: Dict[str, Any] = None):
        self.name = name
        self.config = config or {}
        self.output_dir = self.config.get('output_dir', 'outputs/images')
        self.ensure_output_dir()
    
    def ensure_output_dir(self):
        """确保输出目录存在"""
        os.makedirs(self.output_dir, exist_ok=True)
    
    @abstractmethod
    async def generate_image(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        """生成图片 - 抽象方法"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """检查服务是否可用"""
        pass
    
    def optimize_prompt(self, original_prompt: str, style: str = "realistic") -> str:
        """优化提示词"""
        # 基础优化逻辑
        optimized = original_prompt.strip()
        
        # 添加质量提升词
        quality_terms = [
            "high quality", "detailed", "professional", 
            "cinematic lighting", "sharp focus"
        ]
        
        # 根据风格添加特定词汇
        style_terms = {
            "realistic": ["photorealistic", "8k resolution", "natural lighting"],
            "anime": ["anime style", "manga", "cel shading"],
            "artistic": ["digital art", "concept art", "artistic"],
            "cinematic": ["cinematic", "movie scene", "dramatic lighting"]
        }
        
        if style in style_terms:
            optimized += ", " + ", ".join(style_terms[style])
        
        optimized += ", " + ", ".join(quality_terms)
        
        return optimized
    
    def create_negative_prompt(self, style: str = "realistic") -> str:
        """创建负面提示词"""
        base_negative = [
            "low quality", "blurry", "distorted", "deformed",
            "bad anatomy", "bad proportions", "duplicate"
        ]
        
        style_negative = {
            "realistic": ["cartoon", "anime", "painting", "sketch"],
            "anime": ["realistic", "photographic", "3d render"],
            "artistic": ["photographic", "realistic photo"]
        }
        
        negative = base_negative.copy()
        if style in style_negative:
            negative.extend(style_negative[style])
        
        return ", ".join(negative)
    
    def save_metadata(self, result: ImageGenerationResult, request: ImageGenerationRequest):
        """保存生成元数据"""
        metadata = {
            "agent": self.name,
            "timestamp": time.time(),
            "request": {
                "prompt": request.prompt,
                "negative_prompt": request.negative_prompt,
                "width": request.width,
                "height": request.height,
                "steps": request.steps,
                "cfg_scale": request.cfg_scale,
                "seed": request.seed,
                "style": request.style
            },
            "result": {
                "success": result.success,
                "generation_time": result.generation_time,
                "image_count": len(result.image_paths),
                "model_info": result.model_info
            }
        }
        
        # 保存到文件或数据库
        # 具体实现由子类决定
        return metadata