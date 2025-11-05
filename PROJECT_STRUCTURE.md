# 项目结构说明

## 📁 完整目录结构

```
ai-script-generator/
├── core/                           # 核心模块
│   ├── ai_agents.py               # AI智能体核心实现
│   ├── config.py                  # 配置管理
│   ├── token_usage_log.py         # Token使用统计
│   ├── web_interface.py           # Streamlit Web界面
│   └── api_server.py              # FastAPI服务器
├── agents/                         # 独立智能体模块 (预留)
├── extensions/                     # 扩展功能模块
│   ├── text_to_image/             # 文生图扩展
│   │   ├── __init__.py
│   │   ├── base_agent.py          # 文生图基础Agent类
│   │   ├── stable_diffusion_agent.py  # Stable Diffusion集成
│   │   └── dalle_agent.py         # DALL-E集成
│   ├── text_to_video/             # 文生视频扩展
│   │   ├── __init__.py
│   │   ├── base_agent.py          # 文生视频基础Agent类
│   │   ├── runway_agent.py        # Runway ML集成
│   │   ├── pika_agent.py          # Pika Labs集成 (待实现)
│   │   └── stable_video_agent.py  # Stable Video Diffusion集成 (待实现)
│   └── README.md                  # 扩展模块说明
├── outputs/                        # 输出文件目录
│   ├── scripts/                   # 生成的剧本文件
│   ├── images/                    # 生成的图片文件
│   └── videos/                    # 生成的视频文件
├── run.py                         # 统一启动脚本
├── examples.py                    # 代码示例
├── requirements.txt               # 依赖列表
├── .env.example                   # 配置文件示例
├── README.md                      # 项目说明
├── PROJECT_STRUCTURE.md           # 项目结构说明 (本文件)
└── token_usage.json              # Token使用记录
```

## 📋 模块说明

### 🔧 核心模块 (core/)

包含系统的核心功能和基础服务：

- **ai_agents.py**: 多智能体协作系统的核心实现
  - 7个专业AI智能体
  - 协调器和工作流管理
  - 剧本生成和导出功能

- **config.py**: 系统配置管理
  - DeepSeek API配置
  - 系统参数设置
  - 环境变量管理

- **token_usage_log.py**: Token使用统计
  - API调用记录
  - 成本分析
  - 使用情况监控

- **web_interface.py**: Streamlit Web界面
  - 用户友好的图形界面
  - 实时生成进度显示
  - 结果预览和下载

- **api_server.py**: FastAPI服务器
  - RESTful API接口
  - 批量处理支持
  - API文档自动生成

### 🤖 智能体模块 (agents/)

预留目录，用于未来的独立智能体模块：
- 可插拔的智能体架构
- 第三方智能体集成
- 自定义智能体开发

### 🎨 扩展模块 (extensions/)

提供额外的AI功能扩展：

#### 文生图扩展 (text_to_image/)
- **base_agent.py**: 文生图基础类
- **stable_diffusion_agent.py**: Stable Diffusion集成
- **dalle_agent.py**: DALL-E集成

#### 文生视频扩展 (text_to_video/)
- **base_agent.py**: 文生视频基础类
- **runway_agent.py**: Runway ML集成
- **pika_agent.py**: Pika Labs集成 (待实现)
- **stable_video_agent.py**: Stable Video Diffusion集成 (待实现)

### 📁 输出目录 (outputs/)

存储所有生成的内容：
- **scripts/**: JSON和Markdown格式的剧本文件
- **images/**: 从剧本生成的图片
- **videos/**: 从剧本生成的视频

## 🚀 启动方式

### 主要入口点

- **run.py**: 统一启动脚本
  ```bash
  python run.py --web      # Web界面
  python run.py --api      # API服务
  python run.py --framework  # 命令行
  ```

- **examples.py**: 代码示例和集成参考

### 直接启动 (开发模式)

```bash
# Web界面
streamlit run core/web_interface.py

# API服务
python core/api_server.py

# 命令行框架
python core/ai_agents.py
```

## 🔗 模块依赖关系

```
run.py
├── core/ai_agents.py
│   ├── core/config.py
│   └── core/token_usage_log.py
├── core/web_interface.py
│   ├── core/ai_agents.py
│   └── core/config.py
├── core/api_server.py
│   ├── core/ai_agents.py
│   └── core/config.py
└── extensions/
    ├── text_to_image/
    └── text_to_video/
```

## 📦 部署结构

### 开发环境
```
git clone <repository>
cd ai-script-generator
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py --config
python run.py --web
```

### 生产环境
```
# Docker部署 (计划中)
docker build -t ai-script-generator .
docker run -p 8501:8501 -p 8000:8000 ai-script-generator

# 云端部署 (计划中)
# 支持 AWS, Azure, GCP
```

## 🔮 未来扩展

### 计划中的目录
```
ai-script-generator/
├── plugins/                # 插件系统
├── templates/              # 剧本模板
├── assets/                 # 静态资源
├── docs/                   # 详细文档
├── tests/                  # 测试用例
├── scripts/                # 部署脚本
└── docker/                 # Docker配置
```

### 扩展点
1. **新的AI服务集成**: 在 `extensions/` 下添加新模块
2. **自定义智能体**: 在 `agents/` 下开发独立智能体
3. **插件系统**: 在 `plugins/` 下添加功能插件
4. **模板系统**: 在 `templates/` 下添加剧本模板

## 🛠️ 开发指南

### 添加新功能
1. 确定功能类型 (核心/扩展/插件)
2. 在相应目录下创建模块
3. 实现必要的接口和基类
4. 更新配置和文档
5. 添加测试用例

### 代码规范
- 使用类型提示
- 遵循PEP 8规范
- 添加详细的文档字符串
- 实现适当的错误处理
- 编写单元测试

### 贡献流程
1. Fork项目
2. 创建功能分支
3. 实现功能并测试
4. 提交Pull Request
5. 代码审查和合并