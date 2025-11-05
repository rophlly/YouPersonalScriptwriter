# -*- coding: utf-8 -*-
"""
基于DeepSeek大模型的多智能体剧本生成Web界面
AI-Powered Multi-Agent Script Generation Web Interface
"""

import streamlit as st
import asyncio
import json
from datetime import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.ai_agents import AIMultiAgentOrchestrator
from core.config import Config
import threading
import queue
import time
from dataclasses import asdict

# 页面配置
st.set_page_config(
    page_title="AI多智能体剧本生成器",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 日志管理器
class LogManager:
    def __init__(self):
        self.logs = {
            "creative_director": [],
            "character_designer": [],
            "script_writer": [],
            "visual_director": [],
            "dialogue_writer": []
        }
    
    def add_log(self, agent_name: str, message: str, level: str = "info"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.logs[agent_name].append({
            "timestamp": timestamp,
            "message": message,
            "level": level
        })
    
    def get_logs(self, agent_name: str):
        return self.logs.get(agent_name, [])
    
    def clear_logs(self):
        for agent in self.logs:
            self.logs[agent] = []

# 初始化会话状态
if 'orchestrator' not in st.session_state:
    try:
        st.session_state.orchestrator = AIMultiAgentOrchestrator()
        st.session_state.orchestrator_status = "ready"
    except Exception as e:
        st.session_state.orchestrator = None
        st.session_state.orchestrator_status = f"error: {str(e)}"

if 'generation_history' not in st.session_state:
    st.session_state.generation_history = []

if 'log_manager' not in st.session_state:
    st.session_state.log_manager = LogManager()


def main():
    """主界面"""
    st.title("🤖 AI多智能体协作短剧剧本生成器")
    st.markdown("*基于DeepSeek大模型的智能剧本创作系统*")
    st.markdown("---")
    
    # 侧边栏
    with st.sidebar:
        st.header("🔧 系统状态")
        
        # 配置状态
        if Config.is_deepseek_configured():
            st.success("✅ DeepSeek API 已配置")
        else:
            st.error("❌ DeepSeek API 未配置")
            st.info("请设置 DEEPSEEK_API_KEY 环境变量")
        
        # 协调器状态
        if st.session_state.orchestrator_status == "ready":
            st.success("✅ AI协调器就绪")
        else:
            st.error(f"❌ 协调器错误: {st.session_state.orchestrator_status}")
        
        st.markdown("---")
        
        # 智能体状态
        if st.session_state.orchestrator:
            st.header("🤖 智能体状态")
            agents = st.session_state.orchestrator.agents
            for name, agent in agents.items():
                with st.expander(f"{agent.name}"):
                    st.write(f"**角色**: {agent.role}")
                    st.write(f"**记忆条数**: {len(agent.memory)}")
                    if agent.memory:
                        st.write("**最近活动**:")
                        st.write(agent.memory[-1]["timestamp"][:19])
        
        st.markdown("---")
        
        # 历史记录
        st.header("📚 生成历史")
        if st.session_state.generation_history:
            for i, record in enumerate(reversed(st.session_state.generation_history[-5:])):
                st.write(f"{len(st.session_state.generation_history)-i}. {record['topic'][:20]}...")
        else:
            st.write("暂无历史记录")
    
    # 主内容区域
    if st.session_state.orchestrator is None:
        st.error("❌ 系统初始化失败，请检查DeepSeek API配置")
        st.info("请确保已设置 DEEPSEEK_API_KEY 环境变量")
        return
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📝 输入题材")
        
        # 题材输入
        topic = st.text_area(
            "请输入您想要的短剧题材或话题:",
            placeholder="例如: 咖啡厅里的浪漫邂逅、职场新人的第一天、深夜便利店的温暖故事...",
            height=100
        )
        
        # 预设题材选择
        st.subheader("🎯 或选择预设题材:")
        preset_topics = [
            "咖啡厅里的意外相遇",
            "办公室里的职场新人成长记", 
            "图书馆里的安静邂逅",
            "雨天公交站的温暖故事",
            "深夜便利店的奇遇",
            "校园食堂的友谊开始",
            "电梯里的尴尬对话",
            "书店里的文艺邂逅"
        ]
        
        selected_preset = st.selectbox("选择预设题材:", [""] + preset_topics)
        if selected_preset:
            topic = selected_preset
        
        # 生成选项
        st.subheader("⚙️ 生成选项:")
        
        option_col1, option_col2 = st.columns(2)
        with option_col1:
            output_format = st.radio("输出格式:", ["JSON", "Markdown"], horizontal=True)
        with option_col2:
            generation_mode = st.radio("生成模式:", ["🚀 并行模式", "🔄 串行模式", "🧠 自适应模式"], horizontal=True)
        
        # 模式说明
        mode_descriptions = {
            "🚀 并行模式": "多个场景同时生成，速度最快，适合性能较好的设备",
            "🔄 串行模式": "逐个场景生成，保证连贯性，适合所有设备",
            "🧠 自适应模式": "根据系统资源自动调整，平衡速度和质量"
        }
        st.caption(f"💡 {mode_descriptions[generation_mode]}")
        
        # 生成按钮
        generate_button = st.button("🚀 生成剧本", type="primary", use_container_width=True)
    
    with col2:
        st.header("📋 生成结果")
        
        if generate_button and topic:
            # 清空之前的日志
            st.session_state.log_manager.clear_logs()
            
            # 创建实时日志显示区域
            progress_container = st.container()
            with progress_container:
                st.subheader("🔄 实时生成进度")
                
                # 创建进度条
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                # 为每个智能体创建日志显示区域
                agent_tabs = st.tabs(["🎭 创意总监", "👥 角色设计师", "📝 场景编剧", "💬 对话编剧", "🎨 视觉导演", "🔍 一致性检查", "🔄 系统"])
                
                log_placeholders = {}
                agent_logs = {}
                for i, (tab, agent_key) in enumerate(zip(agent_tabs, ["creative_director", "character_designer", "scene_writer", "dialogue_writer", "visual_director", "consistency_checker", "system"])):
                    with tab:
                        log_placeholders[agent_key] = st.empty()
                        agent_logs[agent_key] = []
                
                # 进度跟踪变量
                progress_state = {
                    "total_scenes": 15,  # 默认场景数
                    "current_scene": 0,
                    "phase": "init"  # init, creative, character, scenes, complete
                }
                
                # 定义进度回调函数
                def progress_callback(message: str, agent: str, detail: str = ""):
                    if agent in agent_logs:
                        agent_logs[agent].append(f"⏰ {datetime.now().strftime('%H:%M:%S')} - {message}")
                        if detail:
                            agent_logs[agent].append(f"   📝 {detail}")
                        
                        # 更新对应智能体的日志显示
                        with log_placeholders[agent]:
                            st.text_area(
                                f"{agent} 日志",
                                value="\n".join(agent_logs[agent][-10:]),  # 只显示最近10条
                                height=200,
                                key=f"log_{agent}_{len(agent_logs[agent])}"
                            )
                    
                    # 更新状态文本
                    status_text.text(f"📍 当前状态: {message}")
                    
                    # 精确的进度计算
                    progress = 0.0
                    
                    # 解析总场景数
                    if "共" in message and "场" in message:
                        try:
                            import re
                            match = re.search(r'共(\d+)场', message)
                            if match:
                                progress_state["total_scenes"] = int(match.group(1))
                        except:
                            pass
                    
                    # 解析当前场景
                    if "第" in message and "场" in message:
                        try:
                            import re
                            match = re.search(r'第(\d+)场', message)
                            if match:
                                progress_state["current_scene"] = int(match.group(1))
                        except:
                            pass
                    
                    # 计算进度
                    if "第1步" in message or "创意总监" in message:
                        progress_state["phase"] = "creative"
                        progress = 0.05  # 5%
                    elif "第2步" in message or "角色设计师" in message:
                        progress_state["phase"] = "character"
                        progress = 0.15  # 15%
                    elif "第3步" in message or "逐场景" in message:
                        progress_state["phase"] = "scenes"
                        progress = 0.25  # 25%
                    elif progress_state["phase"] == "scenes":
                        # 场景生成阶段：25% + (当前场景/总场景数) * 70%
                        scene_progress = progress_state["current_scene"] / progress_state["total_scenes"]
                        progress = 0.25 + scene_progress * 0.70
                    elif "剧本生成完成" in message or "完成" in message:
                        progress_state["phase"] = "complete"
                        progress = 1.0
                    
                    # 确保进度在0-1之间
                    progress = max(0.0, min(1.0, progress))
                    progress_bar.progress(progress)
            
            try:
                # 根据选择的模式调用不同的生成方法
                if generation_mode == "🚀 并行模式":
                    script = asyncio.run(st.session_state.orchestrator.generate_script_parallel(
                        topic, progress_callback=progress_callback
                    ))
                elif generation_mode == "🧠 自适应模式":
                    script = asyncio.run(st.session_state.orchestrator.generate_script_adaptive_parallel(
                        topic, progress_callback=progress_callback
                    ))
                else:  # 串行模式
                    script = asyncio.run(st.session_state.orchestrator.generate_script_streaming(
                        topic, progress_callback=progress_callback
                    ))
                
                # 添加到历史记录
                st.session_state.generation_history.append({
                    "topic": topic,
                    "timestamp": datetime.now().isoformat(),
                    "script": script
                })
                
                # 显示基本信息
                st.success("✅ 剧本生成完成!")
                
                # 显示Token使用统计和性能统计
                if hasattr(st.session_state.orchestrator, 'token_logger'):
                    token_summary = st.session_state.orchestrator.token_logger.get_session_summary()
                    
                    # Token统计
                    with st.expander("📊 Token使用统计"):
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("API调用", token_summary.get('total_calls', 0))
                        with col2:
                            st.metric("输入Token", f"{token_summary.get('prompt_tokens', 0):,}")
                        with col3:
                            st.metric("输出Token", f"{token_summary.get('completion_tokens', 0):,}")
                        with col4:
                            st.metric("预估成本", f"¥{token_summary.get('estimated_cost_rmb', 0):.4f}")
                    
                    # 性能统计
                    with st.expander("🚀 性能统计"):
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("生成模式", generation_mode.split()[1])
                        with col2:
                            st.metric("场景数量", len(script.scenes))
                        with col3:
                            # 估算效率提升（基于模式）
                            if "并行" in generation_mode:
                                efficiency = "2-3x"
                            elif "自适应" in generation_mode:
                                efficiency = "1.5-2.5x"
                            else:
                                efficiency = "1x"
                            st.metric("效率提升", efficiency)
                
                # 剧本信息卡片
                with st.container():
                    st.subheader(f"🎭 {script.title}")
                    
                    info_col1, info_col2, info_col3 = st.columns(3)
                    with info_col1:
                        st.metric("主题", script.theme)
                    with info_col2:
                        st.metric("总时长", f"{script.total_duration}秒")
                    with info_col3:
                        st.metric("场景数", len(script.scenes))
                    
                    # 角色信息
                    st.subheader("👥 角色介绍")
                    for char in script.characters:
                        with st.expander(f"{char['name']} - {char.get('occupation', '未知')}"):
                            st.write(f"**年龄**: {char.get('age', '未知')}")
                            st.write(f"**性格**: {char.get('personality', '未描述')}")
                            st.write(f"**外貌**: {char.get('appearance', '未描述')}")
                            if 'background' in char:
                                st.write(f"**背景**: {char['background']}")
                    
                    # 场景预览
                    st.subheader("🎬 场景预览")
                    for scene in script.scenes:
                        with st.expander(f"第{scene.scene_number}场 - {scene.location}"):
                            st.write(f"**时间**: {scene.time}")
                            st.write(f"**角色**: {', '.join(scene.characters)}")
                            st.write(f"**时长**: {scene.duration_seconds}秒")
                            st.write(f"**氛围**: {scene.mood}")
                            st.write(f"**场景描述**: {scene.visual_description}")
                            
                            st.write("**对话内容**:")
                            for dialogue in scene.dialogue:
                                st.write(f"**{dialogue['character']}**: {dialogue['line']}")
                                st.caption(f"*{dialogue['action']}*")
                    
                # 导出选项
                st.subheader("💾 导出剧本")
                
                # 生成导出内容
                if output_format == "JSON":
                    export_content = json.dumps(asdict(script), ensure_ascii=False, indent=2)
                    file_extension = "json"
                else:
                    export_content = f"# {script.title}\n\n**主题**: {script.theme}\n\n**类型**: {script.genre}\n\n"
                    file_extension = "md"
                
                # 显示导出内容
                with st.expander("查看导出内容"):
                    st.code(export_content, language=file_extension)
                
                # 下载按钮
                st.download_button(
                    label=f"📥 下载 {output_format} 格式",
                    data=export_content,
                    file_name=f"{script.title}.{file_extension}",
                    mime=f"application/{file_extension}",
                    use_container_width=True
                )
                
            except Exception as e:
                st.error(f"❌ 生成失败: {str(e)}")
                st.info("请检查DeepSeek API配置和网络连接")
        
        elif generate_button and not topic:
            st.warning("⚠️ 请输入题材或选择预设题材")
    
    # 底部信息
    st.markdown("---")
    st.markdown("""
    ### 🔧 使用说明
    1. **输入题材**: 在左侧输入框中描述您想要的短剧题材，或选择预设题材
    2. **选择格式**: 选择输出格式（JSON用于程序处理，Markdown用于阅读）
    3. **生成剧本**: 点击生成按钮，AI智能体将协作创建剧本
    4. **查看结果**: 在右侧查看生成的剧本内容和角色信息
    5. **导出下载**: 可以下载生成的剧本文件
    
    ### 🎭 支持的题材类型
    - **浪漫爱情**: 温馨甜蜜的爱情故事
    - **职场励志**: 职场成长和奋斗主题  
    - **校园青春**: 校园生活和友谊故事
    - **日常生活**: 贴近生活的温暖故事
    - **悬疑推理**: 紧张刺激的推理情节
    - **轻松喜剧**: 幽默搞笑的日常趣事
    """)


def batch_generation_page():
    """批量生成页面"""
    st.title("📦 批量剧本生成")
    st.markdown("---")
    
    if st.session_state.orchestrator is None:
        st.error("❌ 系统未初始化，请检查配置")
        return
    
    # 题材列表输入
    st.subheader("📝 输入多个题材")
    topics_text = st.text_area(
        "请输入多个题材，每行一个:",
        placeholder="咖啡厅里的邂逅\n职场新人的成长\n校园里的友谊\n...",
        height=200
    )
    
    topics = [topic.strip() for topic in topics_text.split('\n') if topic.strip()]
    
    if topics:
        st.write(f"共 {len(topics)} 个题材:")
        for i, topic in enumerate(topics, 1):
            st.write(f"{i}. {topic}")
    
    # 批量生成
    if st.button("🚀 批量生成", type="primary") and topics:
        progress_bar = st.progress(0)
        status_text = st.empty()
        results = []
        
        for i, topic in enumerate(topics):
            status_text.text(f"正在处理: {topic}")
            progress_bar.progress((i + 1) / len(topics))
            
            try:
                script = asyncio.run(st.session_state.orchestrator.generate_script(topic))
                results.append({
                    "topic": topic,
                    "success": True,
                    "script": script
                })
            except Exception as e:
                results.append({
                    "topic": topic,
                    "success": False,
                    "error": str(e)
                })
        
        status_text.text("✅ 批量生成完成!")
        
        # 显示结果统计
        successful = sum(1 for r in results if r["success"])
        st.success(f"成功生成 {successful}/{len(topics)} 个剧本")
        
        # 显示结果列表
        for result in results:
            if result["success"]:
                script = result["script"]
                with st.expander(f"✅ {result['topic']} - {script.title}"):
                    st.write(f"主题: {script.theme}")
                    st.write(f"时长: {script.total_duration}秒")
                    st.write(f"场景数: {len(script.scenes)}")
                    
                    # 下载按钮
                    export_content = st.session_state.orchestrator.export_script(script, "json")
                    st.download_button(
                        label="下载JSON",
                        data=export_content,
                        file_name=f"{script.title}.json",
                        mime="application/json"
                    )
            else:
                with st.expander(f"❌ {result['topic']} - 生成失败"):
                    st.error(result["error"])


def analytics_page():
    """分析页面"""
    st.title("📊 生成分析")
    st.markdown("---")
    
    if not st.session_state.generation_history:
        st.info("暂无生成历史数据")
        return
    
    # 统计信息
    total_generations = len(st.session_state.generation_history)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("总生成数", total_generations)
    with col2:
        themes = [record["script"].theme for record in st.session_state.generation_history]
        most_common_theme = max(set(themes), key=themes.count) if themes else "无"
        st.metric("最常见主题", most_common_theme)
    with col3:
        avg_duration = sum(record["script"].total_duration for record in st.session_state.generation_history) / total_generations
        st.metric("平均时长", f"{avg_duration:.1f}秒")
    
    # 主题分布
    st.subheader("🎭 主题分布")
    theme_counts = {}
    for record in st.session_state.generation_history:
        theme = record["script"].theme
        theme_counts[theme] = theme_counts.get(theme, 0) + 1
    
    if theme_counts:
        st.bar_chart(theme_counts)
    
    # 历史记录详情
    st.subheader("📚 历史记录")
    for i, record in enumerate(reversed(st.session_state.generation_history)):
        with st.expander(f"{total_generations-i}. {record['topic']} ({record['timestamp'][:19]})"):
            script = record["script"]
            st.write(f"**标题**: {script.title}")
            st.write(f"**主题**: {script.theme}")
            st.write(f"**时长**: {script.total_duration}秒")
            st.write(f"**角色数**: {len(script.characters)}")
            st.write(f"**场景数**: {len(script.scenes)}")


# 页面导航
def main_navigation():
    """主导航"""
    pages = {
        "🤖 剧本生成": main,
        "📦 批量生成": batch_generation_page,
        "📊 生成分析": analytics_page
    }
    
    selected_page = st.sidebar.selectbox("选择页面", list(pages.keys()))
    pages[selected_page]()


if __name__ == "__main__":
    main_navigation()