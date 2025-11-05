# AI扩展模块

这个目录包含了AI剧本生成系统的扩展功能，主要用于将生成的剧本内容转换为视觉媒体。

## 📁 目录结构

```
extensions/
├── text_to_image/          # 文生图扩展
│   ├── base_agent.py       # 文生图基础Agent类
│   ├── stable_diffusion_agent.py  # Stable Diffusion集成
│   ├── dalle_agent.py      # DALL-E集成
│   └── __init__.py
├── text_to_video/          # 文生视频扩展
│   ├── base_agent.py       # 文生视频基础Agent类
│   ├── runway_agent.py     # Runway ML集成
│   ├── pika_agent.py       # Pika Labs集成
│   ├── stable_video_agent.py  # Stable Video Diffusion集成
│   └── __init__.py
└── README.md
```

## 🎨 文生图扩展 (Text-to-Image)

将剧本中的场景描述转换为高质量图片，支持多种文生图服务：

### 支持的服务
- **Stable Diffusion**: 开源模型，支持本地部署和API调用
- **DALL-E**: OpenAI的商业文生图服务
- **Midjourney**: 高质量艺术风格图片生成 (计划支持)

### 主要功能
- 自动提示词优化
- 多种艺术风格支持
- 批量图片生成
- 质量控制和参数调优

## 🎬 文生视频扩展 (Text-to-Video)

将剧本场景转换为动态视频内容，支持多种文生视频服务：

### 支持的服务
- **Runway ML**: 专业级文生视频服务
- **Pika Labs**: 高质量视频生成 (计划支持)
- **Stable Video Diffusion**: 开源视频生成模型 (计划支持)

### 主要功能
- 场景到视频的自动转换
- 镜头运动控制
- 时长和质量调节
- 缩略图自动生成

## 🚀 使用方式

### 基础使用

```python
from extensions.text_to_image import StableDiffusionAgent
from extensions.text_to_video import RunwayAgent

# 文生图
image_agent = StableDiffusionAgent({
    'api_url': 'http://localhost:7860',
    'output_dir': 'outputs/images'
})

# 文生视频
video_agent = RunwayAgent({
    'api_key': 'your-runway-api-key',
    'output_dir': 'outputs/videos'
})
```

### 与剧本系统集成

```python
# 从剧本生成图片
for scene in script.scenes:
    request = ImageGenerationRequest(
        prompt=scene.visual_description,
        style="cinematic",
        width=1024,
        height=576
    )
    result = await image_agent.generate_image(request)

# 从剧本生成视频
for scene in script.scenes:
    request = VideoGenerationRequest(
        prompt=scene.visual_description,
        duration=scene.duration_seconds,
        style="cinematic"
    )
    result = await video_agent.generate_video(request)
```

## ⚙️ 配置说明

### 文生图配置

```python
image_config = {
    'api_url': 'http://localhost:7860',  # Stable Diffusion WebUI地址
    'api_key': '',                       # API密钥(如需要)
    'model_name': 'sd_xl_base_1.0',     # 使用的模型
    'output_dir': 'outputs/images',      # 输出目录
    'timeout': 300,                      # 请求超时时间
    'sampler': 'DPM++ 2M Karras',       # 采样器
    'enable_hr': False,                  # 是否启用高分辨率
}
```

### 文生视频配置

```python
video_config = {
    'api_key': 'your-runway-api-key',    # Runway API密钥
    'model': 'gen3a_turbo',              # 使用的模型
    'output_dir': 'outputs/videos',      # 输出目录
    'thumbnail_dir': 'outputs/images',   # 缩略图目录
    'timeout': 600,                      # 请求超时时间
}
```

## 🔧 开发指南

### 添加新的文生图服务

1. 继承 `BaseTextToImageAgent` 类
2. 实现 `generate_image()` 方法
3. 实现 `is_available()` 方法
4. 在 `__init__.py` 中注册新的Agent

### 添加新的文生视频服务

1. 继承 `BaseTextToVideoAgent` 类
2. 实现 `generate_video()` 方法
3. 实现 `is_available()` 方法
4. 在 `__init__.py` 中注册新的Agent

## 📋 待实现功能

### 短期计划
- [ ] Midjourney API集成
- [ ] Pika Labs API集成
- [ ] Stable Video Diffusion本地部署支持
- [ ] 批量处理优化

### 中期计划
- [ ] 图片到视频转换
- [ ] 视频编辑和后处理
- [ ] 音频生成和同步
- [ ] 自动化工作流

### 长期计划
- [ ] 实时预览功能
- [ ] 云端渲染支持
- [ ] 协作编辑功能
- [ ] 插件系统

## 🛠️ 故障排除

### 常见问题

1. **Stable Diffusion连接失败**
   - 检查WebUI是否启动
   - 确认API地址正确
   - 检查防火墙设置

2. **DALL-E API错误**
   - 验证API密钥有效性
   - 检查账户余额
   - 确认请求参数符合限制

3. **Runway ML生成失败**
   - 检查API密钥和余额
   - 确认提示词长度不超过限制
   - 检查网络连接

### 调试模式

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# 启用详细日志
agent = StableDiffusionAgent(config)
result = await agent.generate_image(request)
```

## 📞 技术支持

如有问题或建议，请：
- 提交GitHub Issue
- 查看相关API文档
- 参考示例代码