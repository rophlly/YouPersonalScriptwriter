# -*- coding: utf-8 -*-
"""
数据结构定义
Data Structures Definition
"""

from dataclasses import dataclass
from typing import Dict, List, Any


@dataclass
class ScriptScene:
    """剧本场景数据结构"""
    scene_number: int
    location: str
    time: str
    characters: List[str]
    dialogue: List[Dict[str, str]]  # [{"character": "角色名", "line": "台词", "action": "动作描述"}]
    visual_description: str
    mood: str
    duration_seconds: int
    # 新增字段
    scene_purpose: str = ""  # 场景在剧情中的作用
    emotional_arc: str = ""  # 情感变化弧线
    continuity_notes: str = ""  # 连贯性说明
    dialogue_analysis: str = ""  # 对话分析


@dataclass
class ScriptOutput:
    """完整剧本输出结构"""
    title: str
    theme: str
    genre: str
    total_duration: int
    characters: List[Dict[str, str]]  # [{"name": "角色名", "description": "角色描述"}]
    scenes: List[ScriptScene]
    visual_style: str
    created_at: str