"""
文生视频基础Agent类
Base Text-to-Video Agent Class
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass
import os
import time


@dataclass
class VideoGenerationRequest:
    """视频生成请求"""
    prompt: str                       # 主要提示词
    negative_prompt: str = ""         # 负面提示词
    duration: float = 4.0             # 视频时长(秒)
    fps: int = 24                     # 帧率
    width: int = 1024                 # 视频宽度
    height: int = 576                 # 视频高度
    motion_strength: float = 0.7      # 运动强度(0-1)
    seed: int = -1                    # 随机种子
    style: str = "realistic"          # 风格类型
    camera_movement: str = "static"   # 镜头运动
    quality: str = "standard"         # 质量等级
    reference_image: str = ""         # 参考图片路径
    audio_prompt: str = ""            # 音频提示词


@dataclass
class VideoGenerationResult:
    """视频生成结果"""
    success: bool                     # 是否成功
    video_path: str                   # 生成的视频路径
    thumbnail_path: str = ""          # 缩略图路径
    prompt_used: str = ""             # 实际使用的提示词
    generation_time: float = 0.0      # 生成耗时
    duration: float = 0.0             # 实际视频时长
    fps: int = 24                     # 实际帧率
    resolution: str = ""              # 实际分辨率
    file_size: int = 0                # 文件大小(字节)
    model_info: Dict[str, Any] = None # 模型信息
    error_message: str = ""           # 错误信息
    metadata: Dict[str, Any] = None   # 额外元数据


class BaseTextToVideoAgent(ABC):
    """文生视频基础Agent类"""
    
    def __init__(self, name: str, config: Dict[str, Any] = None):
        self.name = name
        self.config = config or {}
        self.output_dir = self.config.get('output_dir', 'outputs/videos')
        self.thumbnail_dir = self.config.get('thumbnail_dir', 'outputs/images')
        self.ensure_output_dirs()
    
    def ensure_output_dirs(self):
        """确保输出目录存在"""
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.thumbnail_dir, exist_ok=True)
    
    @abstractmethod
    async def generate_video(self, request: VideoGenerationRequest) -> VideoGenerationResult:
        """生成视频 - 抽象方法"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """检查服务是否可用"""
        pass
    
    def optimize_prompt(self, original_prompt: str, style: str = "realistic", 
                       camera_movement: str = "static") -> str:
        """优化视频提示词"""
        optimized = original_prompt.strip()
        
        # 添加视频质量提升词
        quality_terms = [
            "high quality video", "smooth motion", "detailed",
            "professional cinematography", "clear focus"
        ]
        
        # 根据风格添加特定词汇
        style_terms = {
            "realistic": ["realistic", "photorealistic", "natural lighting"],
            "cinematic": ["cinematic", "movie scene", "dramatic lighting", "film grain"],
            "anime": ["anime style", "animated", "cel shading"],
            "artistic": ["artistic", "creative", "stylized"]
        }
        
        # 镜头运动词汇
        camera_terms = {
            "static": ["steady shot", "fixed camera"],
            "pan": ["camera pan", "horizontal movement"],
            "zoom": ["zoom in", "camera zoom"],
            "dolly": ["dolly shot", "camera movement"],
            "orbit": ["orbital shot", "circular movement"],
            "crane": ["crane shot", "vertical movement"]
        }
        
        # 组合提示词
        if style in style_terms:
            optimized += ", " + ", ".join(style_terms[style])
        
        if camera_movement in camera_terms:
            optimized += ", " + ", ".join(camera_terms[camera_movement])
        
        optimized += ", " + ", ".join(quality_terms)
        
        return optimized
    
    def create_negative_prompt(self, style: str = "realistic") -> str:
        """创建负面提示词"""
        base_negative = [
            "low quality", "blurry", "distorted", "shaky",
            "bad motion", "artifacts", "flickering",
            "choppy animation", "poor lighting"
        ]
        
        style_negative = {
            "realistic": ["cartoon", "anime", "animated", "artificial"],
            "anime": ["realistic", "photographic", "live action"],
            "cinematic": ["amateur", "home video", "poor cinematography"]
        }
        
        negative = base_negative.copy()
        if style in style_negative:
            negative.extend(style_negative[style])
        
        return ", ".join(negative)
    
    def validate_request(self, request: VideoGenerationRequest) -> List[str]:
        """验证请求参数"""
        errors = []
        
        if not request.prompt or not request.prompt.strip():
            errors.append("提示词不能为空")
        
        if request.duration <= 0 or request.duration > 30:
            errors.append("视频时长必须在0-30秒之间")
        
        if request.fps < 1 or request.fps > 60:
            errors.append("帧率必须在1-60之间")
        
        if request.width < 256 or request.width > 2048:
            errors.append("宽度必须在256-2048之间")
        
        if request.height < 256 or request.height > 2048:
            errors.append("高度必须在256-2048之间")
        
        if request.motion_strength < 0 or request.motion_strength > 1:
            errors.append("运动强度必须在0-1之间")
        
        return errors
    
    def calculate_estimated_time(self, request: VideoGenerationRequest) -> float:
        """估算生成时间"""
        # 基础时间(秒)
        base_time = 30
        
        # 根据时长调整
        duration_factor = request.duration / 4.0  # 以4秒为基准
        
        # 根据分辨率调整
        resolution_factor = (request.width * request.height) / (1024 * 576)  # 以1024x576为基准
        
        # 根据质量调整
        quality_factor = 1.5 if request.quality == "high" else 1.0
        
        estimated_time = base_time * duration_factor * resolution_factor * quality_factor
        
        return max(estimated_time, 10)  # 最少10秒
    
    def get_video_info(self, video_path: str) -> Dict[str, Any]:
        """获取视频信息"""
        try:
            import cv2
            
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                return {}
            
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            duration = frame_count / fps if fps > 0 else 0
            
            cap.release()
            
            file_size = os.path.getsize(video_path)
            
            return {
                "duration": duration,
                "fps": fps,
                "width": width,
                "height": height,
                "frame_count": frame_count,
                "file_size": file_size,
                "resolution": f"{width}x{height}"
            }
        except:
            return {}
    
    def create_thumbnail(self, video_path: str) -> str:
        """创建视频缩略图"""
        try:
            import cv2
            
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                return ""
            
            # 获取中间帧
            frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
            middle_frame = int(frame_count / 2)
            cap.set(cv2.CAP_PROP_POS_FRAMES, middle_frame)
            
            ret, frame = cap.read()
            cap.release()
            
            if ret:
                # 生成缩略图文件名
                video_name = os.path.splitext(os.path.basename(video_path))[0]
                thumbnail_name = f"{video_name}_thumb.jpg"
                thumbnail_path = os.path.join(self.thumbnail_dir, thumbnail_name)
                
                # 保存缩略图
                cv2.imwrite(thumbnail_path, frame)
                return thumbnail_path
            
            return ""
        except:
            return ""
    
    def save_metadata(self, result: VideoGenerationResult, request: VideoGenerationRequest):
        """保存生成元数据"""
        metadata = {
            "agent": self.name,
            "timestamp": time.time(),
            "request": {
                "prompt": request.prompt,
                "negative_prompt": request.negative_prompt,
                "duration": request.duration,
                "fps": request.fps,
                "width": request.width,
                "height": request.height,
                "motion_strength": request.motion_strength,
                "seed": request.seed,
                "style": request.style,
                "camera_movement": request.camera_movement,
                "quality": request.quality
            },
            "result": {
                "success": result.success,
                "generation_time": result.generation_time,
                "actual_duration": result.duration,
                "actual_fps": result.fps,
                "resolution": result.resolution,
                "file_size": result.file_size,
                "model_info": result.model_info
            }
        }
        
        # 保存到文件或数据库
        # 具体实现由子类决定
        return metadata