# AI智能体模块

这个目录包含了所有的AI智能体，采用扁平化结构，便于管理和使用。

## 📁 目录结构

```
agents/
├── __init__.py                 # 模块初始化和导出
├── base_agent.py              # 智能体基础类
├── prompts.py                 # 统一的系统提示词配置
├── README.md                  # 本文档
├── creative_director.py       # 创意总监智能体
├── character_designer.py      # 角色设计师智能体
├── script_writer.py           # 编剧智能体
├── scene_writer.py            # 场景编剧智能体
├── dialogue_writer.py         # 对话编剧智能体
├── visual_director.py         # 视觉导演智能体
└── consistency_checker.py     # 一致性检查智能体
```

## 🤖 智能体列表

### 1. 创意总监 (CreativeDirectorAgent)
- **文件**: `creative_director.py`
- **职责**: 深度分析题材，制定创意方向
- **输入**: 用户题材描述
- **输出**: 完整的创意分析，包括主题、类型、故事结构等

### 2. 角色设计师 (CharacterDesignerAgent)
- **文件**: `character_designer.py`
- **职责**: 创建角色群像，设计角色关系
- **输入**: 创意分析结果
- **输出**: 3-5个主要角色，包含性格、背景、关系网络

### 3. 编剧 (ScriptWriterAgent)
- **文件**: `script_writer.py`
- **职责**: 创作剧本框架，设计场景结构
- **输入**: 创意分析 + 角色设计
- **输出**: 15场场景概要，时长分配，剧情节奏

### 4. 场景编剧 (SceneWriterAgent)
- **文件**: `scene_writer.py`
- **职责**: 创作单场景详细内容
- **输入**: 场景大纲 + 上下文信息
- **输出**: 具体地点、时间、对话、动作描述

### 5. 对话编剧 (DialogueWriterAgent)
- **文件**: `dialogue_writer.py`
- **职责**: 优化对话质量，增强表演指导
- **输入**: 场景数据 + 场景上下文
- **输出**: 精炼台词，表演提示，情感指导

### 6. 视觉导演 (VisualDirectorAgent)
- **文件**: `visual_director.py`
- **职责**: 提供视觉呈现指导
- **输入**: 场景列表 + 创意分析 + 角色设计
- **输出**: 镜头设计，灯光色彩，构图建议

### 7. 一致性检查 (ConsistencyCheckerAgent)
- **文件**: `consistency_checker.py`
- **职责**: 检查剧本一致性，提供优化建议
- **输入**: 所有场景 + 创意分析 + 角色设计
- **输出**: 一致性评分，问题识别，改进建议

## 🔧 核心组件

### BaseAgent 基础类

所有智能体都继承自 `BaseAgent` 类，提供统一的接口：

```python
class BaseAgent(ABC):
    def __init__(self, name: str, role: str, system_prompt: str)
    async def call_ai(self, user_prompt: str, context: Dict = None) -> str
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]  # 抽象方法
    def add_memory(self, data: Dict[str, Any])
    def _clean_json_response(self, response: str) -> str
```

### 系统提示词管理

所有智能体的系统提示词统一在 `prompts.py` 中管理：

```python
# 获取特定智能体的提示词
prompt = get_prompt("creative_director")

# 获取所有提示词
all_prompts = get_all_prompts()

# 获取所有智能体名称
agent_names = get_agent_names()
```

## 🚀 使用方式

### 直接使用智能体

```python
from agents import CreativeDirectorAgent, VisualDirectorAgent

# 创建智能体
creative_director = CreativeDirectorAgent()
visual_director = VisualDirectorAgent()

# 使用智能体
result = await creative_director.process({"topic": "咖啡厅邂逅"})
```

### 通过协调器使用

```python
from core.orchestrator import AIMultiAgentOrchestratorV2

# 创建协调器（自动初始化所有智能体）
orchestrator = AIMultiAgentOrchestratorV2()

# 生成完整剧本
script = await orchestrator.generate_script_parallel("咖啡厅邂逅")
```

### 批量导入

```python
from agents import (
    CreativeDirectorAgent,
    CharacterDesignerAgent,
    ScriptWriterAgent,
    SceneWriterAgent,
    DialogueWriterAgent,
    VisualDirectorAgent,
    ConsistencyCheckerAgent
)
```

## 🔄 工作流程

1. **创意分析**: CreativeDirectorAgent 分析题材
2. **角色设计**: CharacterDesignerAgent 创建角色
3. **剧本框架**: ScriptWriterAgent 创作剧本结构
4. **场景创作**: SceneWriterAgent 生成详细场景
5. **对话优化**: DialogueWriterAgent 优化对话质量
6. **视觉设计**: VisualDirectorAgent 提供视觉指导
7. **一致性检查**: ConsistencyCheckerAgent 检查质量

## 🎨 提示词设计原则

1. **专业性**: 每个智能体都有明确的专业身份和职责
2. **结构化**: 要求返回结构化的JSON数据
3. **详细性**: 提供详细的输出格式说明
4. **一致性**: 确保不同智能体间的输出格式兼容
5. **可扩展**: 便于添加新的功能和要求

## 🔧 扩展指南

### 添加新的智能体

1. 在agents目录下创建新文件（如 `new_agent.py`）
2. 继承 `BaseAgent` 类
3. 在 `prompts.py` 中添加系统提示词
4. 实现 `process` 方法
5. 在 `__init__.py` 中注册导出

示例：

```python
# new_agent.py
from .base_agent import BaseAgent
from .prompts import get_prompt

class NewAgent(BaseAgent):
    def __init__(self):
        system_prompt = get_prompt("new_agent")
        super().__init__("新智能体", "New Agent", system_prompt)
    
    async def process(self, input_data):
        # 实现具体逻辑
        pass
```

### 修改系统提示词

1. 编辑 `prompts.py` 中对应的提示词
2. 重启系统即可生效
3. 无需修改智能体代码

## 🔍 调试和监控

### 内存管理

每个智能体都有内存功能：

```python
# 添加记忆
agent.add_memory({"input": data, "output": result})

# 获取最近记忆
recent_memory = agent.get_memory(limit=5)

# 清空记忆
agent.clear_memory()
```

### Token使用统计

通过协调器自动记录Token使用：

```python
# Token使用会自动记录到 token_usage.json
orchestrator.token_logger.get_usage_summary()
```

## 📋 最佳实践

1. **错误处理**: 所有智能体都应该抛出明确的异常
2. **日志记录**: 使用统一的日志格式
3. **JSON验证**: 确保AI返回的JSON格式正确
4. **上下文传递**: 合理使用上下文信息
5. **性能优化**: 利用并行处理提高效率

## 🔮 未来规划

1. **更多智能体**: 音频处理、字幕生成、剪辑指导等
2. **插件系统**: 支持第三方智能体
3. **模型切换**: 支持不同的AI模型
4. **缓存机制**: 智能缓存提高效率
5. **分布式处理**: 支持多机器协作

## 📊 智能体统计

- **总数**: 7个智能体
- **文本处理**: 5个（创意总监、角色设计师、编剧、场景编剧、对话编剧）
- **视觉处理**: 1个（视觉导演）
- **质量控制**: 1个（一致性检查）
- **代码行数**: 约2000行
- **提示词总长度**: 约15000字符