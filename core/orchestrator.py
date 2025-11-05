# -*- coding: utf-8 -*-
"""
AI多智能体协调器 - 重构版本
AI Multi-Agent Orchestrator - Refactored Version

使用重构后的agents模块
"""

import asyncio
import json
import os
import time
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, asdict
from datetime import datetime

# 导入数据结构
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.data_structures import ScriptScene, ScriptOutput
from agents import (
    CreativeDirectorAgent, 
    CharacterDesignerAgent, 
    ScriptWriterAgent,
    SceneWriterAgent,
    DialogueWriterAgent,
    VisualDirectorAgent,
    ConsistencyCheckerAgent
)
from core.token_usage_log import TokenUsageLogger


class AIMultiAgentOrchestratorV2:
    """AI多智能体协调器 - 重构版本"""
    
    def __init__(self):
        print("🤖 初始化AI多智能体系统 (重构版本)...")
        
        # 初始化所有智能体
        self.agents = {
            "creative_director": CreativeDirectorAgent(),
            "character_designer": CharacterDesignerAgent(), 
            "script_writer": ScriptWriterAgent(),
            "scene_writer": SceneWriterAgent(),
            "dialogue_writer": DialogueWriterAgent(),
            "visual_director": VisualDirectorAgent(),
            "consistency_checker": ConsistencyCheckerAgent()
        }
        
        self.workflow_history: List[Dict] = []
        self.token_logger = TokenUsageLogger()
        
        # 为每个智能体设置协调器引用，用于Token记录
        for agent in self.agents.values():
            agent._orchestrator = self
        
        print(f"✅ 已初始化 {len(self.agents)} 个智能体")
    
    async def generate_script_parallel(self, topic: str, progress_callback: Optional[Callable] = None) -> ScriptOutput:
        """并行优化版本的剧本生成"""
        start_time = time.time()
        
        if progress_callback:
            progress_callback("🎬 开始处理题材", "system", f"题材: {topic}")
        
        print(f"🎬 开始处理题材: {topic}")
        print(f"🚀 启动并行优化多智能体协作流程...")
        print("=" * 60)
        
        # 第一步：创意分析
        if progress_callback:
            progress_callback("📋 第1步：创意总监分析中...", "creative_director", "开始分析题材")
        
        print("📋 第1步：创意总监分析中...")
        step_start = time.time()
        creative_analysis = await self.agents["creative_director"].process({
            "topic": topic
        })
        step_duration = time.time() - step_start
        
        if progress_callback:
            progress_callback(f"✅ 创意分析完成 ({step_duration:.1f}s)", "creative_director", 
                            f"主题: {creative_analysis.get('theme', '')}")
        
        # 第二步：角色设计
        if progress_callback:
            progress_callback("👥 第2步：角色设计师工作中...", "character_designer", "设计角色群像")
        
        print("👥 第2步：角色设计师工作中...")
        step_start = time.time()
        character_design = await self.agents["character_designer"].process({
            "creative_analysis": creative_analysis
        })
        step_duration = time.time() - step_start
        
        if progress_callback:
            characters_count = len(character_design.get('characters', []))
            progress_callback(f"✅ 角色设计完成 ({step_duration:.1f}s)", "character_designer", 
                            f"创建了 {characters_count} 个角色")
        
        # 第三步：剧本框架
        if progress_callback:
            progress_callback("📝 第3步：编剧创作剧本框架...", "script_writer", "创作剧本结构")
        
        print("📝 第3步：编剧创作剧本框架...")
        step_start = time.time()
        script_data = await self.agents["script_writer"].process({
            "creative_analysis": creative_analysis,
            "character_design": character_design
        })
        step_duration = time.time() - step_start
        
        scenes_count = len(script_data.get('scenes', []))
        if progress_callback:
            progress_callback(f"✅ 剧本框架完成 ({step_duration:.1f}s)", "script_writer", 
                            f"创建了 {scenes_count} 个场景")
        
        # 第四步：并行场景优化
        if progress_callback:
            progress_callback("🎭 第4步：并行场景优化中...", "system", "对话和视觉并行处理")
        
        print("🎭 第4步：并行场景优化中...")
        step_start = time.time()
        
        # 并行处理所有场景的对话优化和视觉设计
        enhanced_scenes = await self._parallel_scene_enhancement(
            script_data.get('scenes', []),
            creative_analysis,
            character_design,
            progress_callback
        )
        
        step_duration = time.time() - step_start
        if progress_callback:
            progress_callback(f"✅ 场景优化完成 ({step_duration:.1f}s)", "system", 
                            f"优化了 {len(enhanced_scenes)} 个场景")
        
        # 第五步：一致性检查
        if progress_callback:
            progress_callback("🔍 第5步：一致性检查中...", "consistency_checker", "检查剧本一致性")
        
        print("🔍 第5步：一致性检查中...")
        step_start = time.time()
        consistency_result = await self.agents["consistency_checker"].check_consistency(
            enhanced_scenes, creative_analysis, character_design
        )
        step_duration = time.time() - step_start
        
        overall_score = consistency_result.get("consistency_analysis", {}).get("overall_score", 0)
        if progress_callback:
            progress_callback(f"✅ 一致性检查完成 ({step_duration:.1f}s)", "consistency_checker", 
                            f"一致性评分: {overall_score}/100")
        
        # 构建最终输出
        total_duration = sum(scene.get('duration_seconds', 45) for scene in enhanced_scenes)
        
        script_output = ScriptOutput(
            title=creative_analysis.get('theme', f'基于"{topic}"的短剧'),
            theme=creative_analysis.get('theme', ''),
            genre=creative_analysis.get('genre', 'drama'),
            total_duration=total_duration,
            characters=character_design.get('characters', []),
            scenes=[ScriptScene(**scene) for scene in enhanced_scenes],
            visual_style=creative_analysis.get('visual_style', {}).get('overall_style', ''),
            created_at=datetime.now().isoformat()
        )
        
        # 记录工作流历史
        workflow_summary = {
            "topic": topic,
            "total_time": time.time() - start_time,
            "scenes_count": len(enhanced_scenes),
            "characters_count": len(character_design.get('characters', [])),
            "consistency_score": overall_score,
            "created_at": datetime.now().isoformat()
        }
        self.workflow_history.append(workflow_summary)
        
        total_time = time.time() - start_time
        print(f"\n🎉 剧本生成完成!")
        print(f"⏱️ 总耗时: {total_time:.1f} 秒")
        print(f"📝 剧本标题: {script_output.title}")
        print(f"🎭 剧本类型: {script_output.genre}")
        print(f"⏱️ 总时长: {script_output.total_duration} 秒")
        print(f"👥 角色数量: {len(script_output.characters)}")
        print(f"🎬 场景数量: {len(script_output.scenes)}")
        print(f"📊 一致性评分: {overall_score}/100")
        
        if progress_callback:
            progress_callback("🎉 剧本生成完成!", "system", 
                            f"总耗时: {total_time:.1f}s, 场景: {len(enhanced_scenes)}")
        
        return script_output
    
    async def _parallel_scene_enhancement(self, scenes: List[Dict[str, Any]], 
                                        creative_analysis: Dict[str, Any],
                                        character_design: Dict[str, Any],
                                        progress_callback: Optional[Callable] = None) -> List[Dict[str, Any]]:
        """并行处理场景优化"""
        enhanced_scenes = []
        
        # 为每个场景创建并行任务
        tasks = []
        for i, scene in enumerate(scenes):
            scene_context = {
                "creative_analysis": creative_analysis,
                "character_design": character_design,
                "previous_scenes": enhanced_scenes[:i]  # 前面已处理的场景
            }
            
            # 创建对话优化和视觉设计的并行任务
            dialogue_task = self.agents["dialogue_writer"].enhance_scene_dialogue(scene, scene_context)
            visual_task = self.agents["visual_director"].design_scene_visual(scene, scene_context)
            
            tasks.append((scene, dialogue_task, visual_task))
        
        # 并行执行所有任务
        for i, (original_scene, dialogue_task, visual_task) in enumerate(tasks):
            try:
                # 等待对话和视觉任务完成
                dialogue_result, visual_result = await asyncio.gather(
                    dialogue_task, visual_task, return_exceptions=True
                )
                
                # 处理结果
                enhanced_scene = original_scene.copy()
                
                # 应用对话优化
                if not isinstance(dialogue_result, Exception):
                    enhanced_dialogues = dialogue_result.get("enhanced_dialogues", [])
                    if enhanced_dialogues:
                        enhanced_lines = enhanced_dialogues[0].get("enhanced_lines", [])
                        if enhanced_lines:
                            # 更新对话内容
                            for j, line in enumerate(enhanced_lines):
                                if j < len(enhanced_scene.get("dialogue", [])):
                                    enhanced_scene["dialogue"][j].update({
                                        "line": line.get("enhanced_line", enhanced_scene["dialogue"][j]["line"]),
                                        "delivery_notes": line.get("delivery_notes", ""),
                                        "subtext": line.get("subtext", "")
                                    })
                
                # 应用视觉设计
                if not isinstance(visual_result, Exception):
                    visual_guidance = visual_result.get("visual_guidance", [])
                    if visual_guidance:
                        guidance = visual_guidance[0] if visual_guidance else {}
                        enhanced_scene["visual_guidance"] = guidance
                
                enhanced_scenes.append(enhanced_scene)
                
                if progress_callback:
                    progress_callback(f"✅ 第{i+1}场优化完成", "system", 
                                    f"场景: {enhanced_scene.get('location', '')}")
                
            except Exception as e:
                print(f"❌ 第{i+1}场优化失败: {e}")
                enhanced_scenes.append(original_scene)  # 使用原始场景
        
        return enhanced_scenes
    
    def export_script(self, script: ScriptOutput, format_type: str = "json") -> str:
        """导出剧本"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if format_type.lower() == "json":
            filename = f"script_{timestamp}.json"
            filepath = os.path.join("outputs/scripts", filename)
            
            # 确保输出目录存在
            os.makedirs("outputs/scripts", exist_ok=True)
            
            # 转换为可序列化的字典
            script_dict = asdict(script)
            
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(script_dict, f, ensure_ascii=False, indent=2)
            
            print(f"📁 JSON剧本已保存: {filepath}")
            return filepath
        
        elif format_type.lower() == "markdown":
            filename = f"script_{timestamp}.md"
            filepath = os.path.join("outputs/scripts", filename)
            
            # 确保输出目录存在
            os.makedirs("outputs/scripts", exist_ok=True)
            
            # 生成Markdown内容
            md_content = self._generate_markdown(script)
            
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(md_content)
            
            print(f"📁 Markdown剧本已保存: {filepath}")
            return filepath
        
        else:
            raise ValueError(f"不支持的格式: {format_type}")
    
    def _generate_markdown(self, script: ScriptOutput) -> str:
        """生成Markdown格式的剧本"""
        md_lines = []
        
        # 标题和基本信息
        md_lines.append(f"# {script.title}")
        md_lines.append("")
        md_lines.append("## 基本信息")
        md_lines.append(f"- **主题**: {script.theme}")
        md_lines.append(f"- **类型**: {script.genre}")
        md_lines.append(f"- **总时长**: {script.total_duration} 秒")
        md_lines.append(f"- **视觉风格**: {script.visual_style}")
        md_lines.append(f"- **创建时间**: {script.created_at}")
        md_lines.append("")
        
        # 角色信息
        md_lines.append("## 角色信息")
        for char in script.characters:
            md_lines.append(f"### {char.get('name', '未知角色')}")
            md_lines.append(f"- **年龄**: {char.get('age', '未知')}")
            md_lines.append(f"- **职业**: {char.get('occupation', '未知')}")
            md_lines.append(f"- **性格**: {char.get('personality', '未描述')}")
            if 'background' in char:
                md_lines.append(f"- **背景**: {char['background']}")
            md_lines.append("")
        
        # 场景内容
        md_lines.append("## 剧本内容")
        for scene in script.scenes:
            md_lines.append(f"### 第{scene.scene_number}场 - {scene.location}")
            md_lines.append(f"**时间**: {scene.time} | **时长**: {scene.duration_seconds}秒 | **氛围**: {scene.mood}")
            md_lines.append(f"**参与角色**: {', '.join(scene.characters)}")
            md_lines.append("")
            md_lines.append(f"**场景描述**: {scene.visual_description}")
            md_lines.append("")
            
            if hasattr(scene, 'scene_purpose') and scene.scene_purpose:
                md_lines.append(f"**场景作用**: {scene.scene_purpose}")
                md_lines.append("")
            
            md_lines.append("**对话内容**:")
            for dialogue in scene.dialogue:
                md_lines.append(f"- **{dialogue['character']}**: {dialogue['line']}")
                if dialogue.get('action'):
                    md_lines.append(f"  *({dialogue['action']})*")
            md_lines.append("")
            md_lines.append("---")
            md_lines.append("")
        
        return "\n".join(md_lines)