# AI多智能体短剧剧本生成系统

一个基于DeepSeek大模型的多智能体协作系统，能够根据简短的题材描述，智能生成完整的短剧剧本。系统采用专业的影视制作流程，通过多个AI智能体的协作，生成高质量、结构完整的剧本内容。

## 🎯 核心特性

- **🤖 纯AI驱动**: 完全基于DeepSeek大模型，无硬编码模板
- **👥 多智能体协作**: 7个专业AI智能体分工协作
- **🎬 专业流程**: 遵循真实影视制作的工作流程
- **📋 完整输出**: 从创意分析到视觉指导的全方位内容
- **🚀 高效生成**: 支持并行处理，快速生成15-20场完整剧本
- **🌐 多种接口**: Web界面、API服务、命令行工具

## 🎭 AI智能体架构

### 核心智能体团队

```
📋 AI创意总监 → 👤 AI角色设计师 → ✍️ AI编剧 → 🎬 AI视觉导演
     ↓              ↓                ↓           ↓
   主题分析        角色设计          剧本创作     视觉指导
```

#### 1. 🎨 AI创意总监 (Creative Director)

- **职责**: 深度分析题材，制定创意方向
- **输出**: 主题定位、故事结构、15场剧情大纲
- **AI能力**: 理解题材内涵，规划完整故事弧线

#### 2. 👥 AI角色设计师 (Character Designer)

- **职责**: 创建角色群像，设计角色关系
- **输出**: 3-5个主要角色，性格背景，关系网络
- **AI能力**: 创造立体角色，构建复杂人物关系

#### 3. ✍️ AI编剧 (Script Writer)

- **职责**: 创作剧本框架，设计场景结构
- **输出**: 15场场景概要，时长分配，剧情节奏
- **AI能力**: 构建戏剧冲突，设计情节发展

#### 4. 📝 AI场景编剧 (Scene Writer)

- **职责**: 创作单场景详细内容
- **输出**: 具体地点、时间、对话、动作描述
- **AI能力**: 生成自然对话，描述生动场景

#### 5. 💬 AI对话编剧 (Dialogue Writer)

- **职责**: 优化对话质量，增强表演指导
- **输出**: 精炼台词，表演提示，情感指导
- **AI能力**: 创造memorable对话，提供表演建议

#### 6. 🎬 AI视觉导演 (Visual Director)

- **职责**: 提供视觉呈现指导
- **输出**: 镜头设计，灯光色彩，构图建议
- **AI能力**: 专业拍摄指导，视觉风格统一

#### 7. 🔍 AI一致性检查 (Consistency Checker)

- **职责**: 检查剧本一致性，提供优化建议
- **输出**: 一致性评分，问题识别，改进建议
- **AI能力**: 全局分析，质量保证

## 🔄 完整生成流程

### 阶段一：创意策划 (1-2秒)

```
用户输入题材 → AI创意总监分析 → 生成创意方案
```

- 深度理解题材内涵
- 确定故事类型和风格
- 规划15场剧情大纲

### 阶段二：角色设计 (2-3秒)

```
创意方案 → AI角色设计师 → 生成角色群像
```

- 创建3-5个主要角色
- 设计角色背景和性格
- 构建角色关系网络

### 阶段三：剧本框架 (3-4秒)

```
角色设计 → AI编剧 → 生成剧本结构
```

- 创建15场场景概要
- 分配时长和节奏
- 设计戏剧冲突

### 阶段四：并行场景创作 (8-12秒)

```
剧本框架 → 多个AI场景编剧并行工作 → 生成详细场景
```

- 同时处理多个场景
- 生成具体对话和动作
- 确保场景连贯性

### 阶段五：内容优化 (3-5秒)

```
场景内容 → AI对话编剧 + AI视觉导演并行优化 → 完善剧本
```

- 优化对话质量
- 添加视觉指导
- 提供表演建议

### 阶段六：质量检查 (2-3秒)

```
完整剧本 → AI一致性检查 → 最终输出
```

- 检查剧情一致性
- 评估角色连贯性
- 提供优化建议

**总耗时**: 约15-25秒生成完整剧本

## 🚀 快速开始

### 1. 环境准备

```bash
# 安装依赖
pip install -r requirements.txt

# 或使用统一脚本
python run.py --install
```

### 2. 配置API密钥

```bash
# 创建配置文件
cp .env.example .env

# 编辑 .env 文件，添加您的 DeepSeek API 密钥
# DEEPSEEK_API_KEY=your-api-key-here
```

**获取DeepSeek API密钥**:

1. 访问 [DeepSeek 官网](https://www.deepseek.com/)
2. 注册账号并获取API密钥
3. 在 `.env` 文件中配置密钥

### 3. 验证配置

```bash
# 检查系统状态
python run.py --check
```

应该看到：

```
🔧 系统配置状态:
  DeepSeek API: ✅ 已配置
  使用AI: ✅ 启用
  API超时: 100秒
  最大Token: 5000
  温度参数: 0.7
```

## 💻 使用方式

### 方式一：Web界面 (推荐新手)

```bash
# 启动Web界面
python run.py --web
```

访问 `http://localhost:8501`，在界面中：

1. 输入题材描述（如："咖啡厅里的浪漫邂逅"）
2. 点击"开始生成"
3. 实时查看生成进度
4. 下载JSON或Markdown格式剧本

### 方式二：API服务 (推荐开发者)

```bash
# 启动API服务器
python run.py --api
```

访问 `http://localhost:8000/docs` 查看API文档

**基本API调用**:

```python
import requests

# 生成剧本
response = requests.post("http://localhost:8000/generate", 
    json={"topic": "咖啡厅里的浪漫邂逅"})

result = response.json()
print(f"剧本标题: {result['data']['title']}")
print(f"场景数量: {len(result['data']['scenes'])}")
```

### 方式三：命令行工具 (推荐高级用户)

```bash
# 启动命令行界面
python run.py --framework
```

在命令行中输入题材，系统会：

1. 显示详细的生成过程
2. 实时输出每个智能体的工作状态
3. 自动保存生成的剧本文件

### 方式四：编程集成

```python
import asyncio
from ai_agents import AIMultiAgentOrchestrator

async def main():
    # 创建AI协调器
    orchestrator = AIMultiAgentOrchestrator()
  
    # 生成剧本 (并行优化版本)
    script = await orchestrator.generate_script_parallel(
        topic="咖啡厅里的浪漫邂逅",
        progress_callback=lambda msg, agent, detail: print(f"{agent}: {msg}")
    )
  
    # 输出结果
    print(f"✅ 生成完成!")
    print(f"📝 剧本标题: {script.title}")
    print(f"🎭 剧本类型: {script.genre}")
    print(f"⏱️ 总时长: {script.total_duration}秒")
    print(f"👥 角色数量: {len(script.characters)}")
    print(f"🎬 场景数量: {len(script.scenes)}")
  
    # 导出文件
    json_output = orchestrator.export_script(script, "json")
    markdown_output = orchestrator.export_script(script, "markdown")
  
    print(f"📁 已导出: {json_output}, {markdown_output}")

# 运行
asyncio.run(main())
```

## 📋 输出格式详解

### 完整剧本结构

```python
@dataclass
class ScriptOutput:
    title: str                    # 剧本标题
    theme: str                    # 主题类型
    genre: str                    # 剧本类型 (romance/workplace/campus等)
    total_duration: int           # 总时长(秒)
    characters: List[Dict]        # 角色列表
    scenes: List[ScriptScene]     # 场景列表 (15-20个)
    visual_style: str             # 整体视觉风格
    created_at: str               # 创建时间
    workflow_summary: Dict        # 生成过程摘要
```

### 单场景结构

```python
@dataclass
class ScriptScene:
    scene_number: int             # 场景编号 (1-15)
    location: str                 # 拍摄地点 (详细描述)
    time: str                     # 时间和天气
    characters: List[str]         # 参与角色
    dialogue: List[Dict]          # 对话内容
    visual_description: str       # 视觉描述 (适合文生图)
    mood: str                     # 情绪氛围
    duration_seconds: int         # 场景时长 (30-60秒)
    scene_purpose: str            # 剧情作用
    emotional_arc: str            # 情感变化
    continuity_notes: str         # 连贯性说明
```

### 对话结构

```python
{
    "character": "角色名",
    "line": "具体台词内容",
    "action": "动作和表情描述",
    "emotion": "情绪状态",
    "delivery_notes": "表演指导"  # 由对话编剧添加
}
```

### 视觉指导结构

```python
{
    "scene_number": 1,
    "camera_angles": ["中景", "特写", "全景"],
    "lighting": "柔和自然光配合室内暖光",
    "color_palette": ["暖黄色", "咖啡色", "米白色"],
    "composition": "三分法构图，突出人物互动",
    "props_and_costumes": {
        "props": ["咖啡杯", "笔记本", "鲜花"],
        "costumes": ["休闲毛衣", "牛仔裤", "围巾"]
    },
    "special_effects": "轻微景深效果，突出主角"
}
```

## 🎨 支持的剧本类型

### 浪漫爱情 (Romance)

- **特点**: 情感细腻，对话温馨，视觉唯美
- **场景**: 咖啡厅、公园、海边、家中等浪漫场所
- **时长**: 15场，总计12-15分钟
- **示例题材**: "咖啡厅邂逅"、"雨夜重逢"、"书店相遇"

### 职场励志 (Workplace)

- **特点**: 节奏紧凑，冲突明确，成长明显
- **场景**: 办公室、会议室、咖啡厅、家中等现代场所
- **时长**: 15场，总计10-12分钟
- **示例题材**: "新人成长"、"团队合作"、"职场挑战"

### 校园青春 (Campus)

- **特点**: 青春活力，友谊深厚，成长感人
- **场景**: 教室、图书馆、操场、宿舍等校园场所
- **时长**: 15场，总计12-15分钟
- **示例题材**: "考试压力"、"社团活动"、"毕业离别"

### 悬疑推理 (Mystery)

- **特点**: 情节紧张，线索丰富，反转精彩
- **场景**: 多样化场景，营造悬疑氛围
- **时长**: 18-20场，总计15-18分钟
- **示例题材**: "失踪案件"、"神秘信件"、"真相调查"

### 轻松喜剧 (Comedy)

- **特点**: 幽默风趣，节奏轻快，笑点密集
- **场景**: 日常生活场景，突出喜剧效果
- **时长**: 15场，总计10-12分钟
- **示例题材**: "搞笑误会"、"日常趣事"、"意外状况"

### 生活剧情 (Drama)

- **特点**: 贴近生活，情感真实，引人共鸣
- **场景**: 家庭、社区、工作等生活场景
- **时长**: 15-18场，总计12-15分钟
- **示例题材**: "家庭矛盾"、"邻里关系"、"人生选择"

## 🔗 与AI工具链集成

### 文生图工具集成

```python
# 提取场景视觉描述用于Stable Diffusion
for scene in script.scenes:
    prompt = f"{scene.visual_description}, {scene.mood}风格, 电影级画质"
    negative_prompt = "低质量, 模糊, 变形"
  
    # 调用Stable Diffusion API
    image = generate_image(prompt, negative_prompt)
```

### 文生视频工具集成

```python
# 提取完整场景信息用于Runway ML
for scene in script.scenes:
    video_prompt = {
        "visual_description": scene.visual_description,
        "duration": scene.duration_seconds,
        "mood": scene.mood,
        "camera_movement": "平稳推进",
        "style": script.visual_style
    }
  
    # 调用Runway ML API
    video = generate_video(video_prompt)
```

### 语音合成集成

```python
# 提取对话用于ElevenLabs
for scene in script.scenes:
    for dialogue in scene.dialogue:
        tts_config = {
            "text": dialogue["line"],
            "voice_id": get_character_voice(dialogue["character"]),
            "emotion": dialogue["emotion"],
            "speed": 1.0
        }
      
        # 调用ElevenLabs API
        audio = synthesize_speech(tts_config)
```

## 📊 性能与质量指标

### 生成性能

- **生成速度**: 15-25秒/剧本 (取决于网络延迟)
- **并发处理**: 支持多场景并行生成
- **成功率**: >95% (基于DeepSeek API稳定性)
- **重试机制**: 自动重试失败的API调用

### 内容质量

- **剧本长度**: 15-20场连续场景
- **总时长**: 10-18分钟 (根据类型调整)
- **角色数量**: 3-5个主要角色，关系复杂
- **对话质量**: 自然流畅，符合角色性格
- **情节完整性**: 完整的起承转合结构
- **视觉指导**: 专业级拍摄建议

### 一致性保证

- **角色一致性**: AI检查角色行为和性格连贯性
- **剧情一致性**: 确保场景间逻辑连贯
- **视觉一致性**: 统一的视觉风格和色调
- **情感一致性**: 合理的情感发展弧线

## 🛠️ 高级配置

### 环境变量配置

```bash
# DeepSeek API配置
DEEPSEEK_API_KEY=your-api-key-here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat

# API调用配置
API_TIMEOUT=100          # API超时时间(秒)
MAX_TOKENS=5000          # 最大Token数
TEMPERATURE=0.7          # 创意温度(0.0-1.0)

# 系统配置
USE_AI=true             # 启用AI生成
DEBUG=false             # 调试模式
```

### 自定义配置

```python
from config import Config

# 修改配置
Config.MAX_TOKENS = 8000
Config.TEMPERATURE = 0.8
Config.API_TIMEOUT = 120

# 检查配置
Config.print_status()
```

## 🔧 故障排除

### 常见问题及解决方案

#### 1. API密钥问题

```
❌ DeepSeek API: 未配置
```

**解决方案**:

- 检查 `.env` 文件中的 `DEEPSEEK_API_KEY`
- 确认API密钥有效且有足够配额
- 运行 `python run.py --check` 验证配置

#### 2. 网络连接问题

```
❌ AI调用失败: Connection timeout
```

**解决方案**:

- 检查网络连接
- 增加 `API_TIMEOUT` 值
- 确认可以访问 `api.deepseek.com`

#### 3. JSON解析错误

```
❌ JSON解析失败: AI返回的JSON格式无效
```

**解决方案**:

- 系统会显示原始AI响应用于调试
- 通常是临时问题，重新生成即可
- 如持续出现，可能需要调整prompt

#### 4. 内存不足

```
❌ 并行生成失败: Memory error
```

**解决方案**:

- 减少并行处理的场景数量
- 增加系统内存
- 使用流式生成模式

### 调试模式

```bash
# 启用详细日志
export DEBUG=true
python run.py --framework

# 或在代码中启用
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 性能优化

```python
# 调整并行处理参数
orchestrator = AIMultiAgentOrchestrator()
orchestrator.max_concurrent_scenes = 3  # 减少并发数
orchestrator.batch_size = 2             # 减少批处理大小
```

## 📁 项目结构

```
ai-script-generator/
├── ai_agents.py              # 🤖 AI智能体核心实现
├── config.py                 # ⚙️ 配置管理
├── token_usage_log.py        # 📊 Token使用统计
├── web_interface.py          # 🌐 Streamlit Web界面
├── api_server.py             # 🚀 FastAPI服务器
├── run.py                    # 🎯 统一启动脚本
├── requirements.txt          # 📦 依赖列表
├── .env.example              # 📝 配置文件示例
├── README.md                 # 📖 项目说明
└── outputs/                  # 📁 输出文件目录
    ├── json/                 # JSON格式剧本
    └── markdown/             # Markdown格式剧本
```

## 🔮 未来规划

### 短期计划 (1-2个月)

- [ ] 支持更多大模型 (GPT-4, Claude, 文心一言)
- [ ] 本地模型集成 (Ollama, LM Studio)
- [ ] 剧本模板系统
- [ ] 批量生成优化

### 中期计划 (3-6个月)

- [ ] 多模态输入支持 (图片、音频描述)
- [ ] 实时协作编辑功能
- [ ] 智能缓存和增量生成
- [ ] 更多剧本类型 (科幻、历史、奇幻)

### 长期计划 (6-12个月)

- [ ] 与视频制作工具深度集成
- [ ] AI导演模式 (自动分镜头)
- [ ] 多语言支持
- [ ] 云端协作平台

## 🤝 贡献指南

欢迎贡献代码、报告问题或提出建议！

### 贡献方式

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

### 开发环境设置

```bash
# 克隆项目
git clone https://github.com/your-username/ai-script-generator.git
cd ai-script-generator

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装开发依赖
pip install -r requirements.txt
pip install -r requirements-dev.txt  # 如果有开发依赖

# 运行测试
python -m pytest tests/
```

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- **DeepSeek**: 提供强大的大语言模型支持
- **Streamlit**: 优秀的Web界面框架
- **FastAPI**: 高性能的API框架
- **开源社区**: 提供的各种优秀工具和库

## 📞 联系方式

- **GitHub Issues**: [提交问题](https://github.com/your-username/ai-script-generator/issues)
- **GitHub Discussions**: [参与讨论](https://github.com/your-username/ai-script-generator/discussions)
- **Email**: your-email@example.com

---

**🎭 让AI协作创造更精彩的故事！**

> 这个项目展示了多智能体协作在创意内容生成领域的巨大潜力。通过专业分工和智能协作，我们能够生成高质量、结构完整的剧本内容，为后续的视频制作提供坚实基础。
