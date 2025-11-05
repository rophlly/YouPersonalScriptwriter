# -*- coding: utf-8 -*-
"""
基于DeepSeek大模型的多智能体剧本生成API服务器
AI-Powered Multi-Agent Script Generation API Server with DeepSeek
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
import asyncio
import json
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.ai_agents import AIMultiAgentOrchestrator
from core.config import Config

# 创建FastAPI应用
app = FastAPI(
    title="AI多智能体剧本生成API",
    description="基于DeepSeek大模型的多智能体协作短剧剧本自动生成系统",
    version="1.0.0"
)

# 全局协调器实例
orchestrator = None


@app.on_event("startup")
async def startup_event():
    """启动时初始化"""
    global orchestrator
    
    print("🚀 初始化AI多智能体系统...")
    Config.print_config_status()
    
    try:
        orchestrator = AIMultiAgentOrchestrator()
        print("✅ AI协调器初始化成功")
    except Exception as e:
        print(f"❌ AI协调器初始化失败: {str(e)}")
        raise e


class ScriptRequest(BaseModel):
    """剧本生成请求模型"""
    topic: str
    format: Optional[str] = "json"  # json 或 markdown
    

class ScriptResponse(BaseModel):
    """剧本生成响应模型"""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    script_content: Optional[str] = None


@app.get("/")
async def root():
    """根路径 - API信息"""
    return {
        "name": "AI多智能体剧本生成API",
        "version": "1.0.0",
        "description": "基于DeepSeek大模型的短剧剧本生成系统",
        "deepseek_configured": Config.is_deepseek_configured(),
        "endpoints": {
            "generate": "/generate - 生成剧本",
            "health": "/health - 健康检查",
            "config": "/config - 配置信息",
            "agents": "/agents - 智能体信息",
            "test_ai": "/test_ai - 测试AI连接"
        }
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    orchestrator_status = "available" if orchestrator else "unavailable"
    
    return {
        "status": "healthy",
        "orchestrator": orchestrator_status,
        "deepseek_configured": Config.is_deepseek_configured()
    }


@app.get("/config")
async def get_config():
    """获取配置信息"""
    return {
        "deepseek_configured": Config.is_deepseek_configured(),
        "api_timeout": Config.API_TIMEOUT,
        "max_tokens": Config.MAX_TOKENS,
        "temperature": Config.TEMPERATURE,
        "model": Config.DEEPSEEK_MODEL
    }


@app.get("/agents")
async def get_agents_info():
    """获取智能体信息"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="协调器不可用")
    
    agents_info = {}
    for name, agent in orchestrator.agents.items():
        agents_info[name] = {
            "name": agent.name,
            "role": agent.role,
            "memory_count": len(agent.memory),
            "ai_enabled": True
        }
    
    return agents_info


@app.post("/generate", response_model=ScriptResponse)
async def generate_script(request: ScriptRequest):
    """生成剧本"""
    try:
        if not request.topic.strip():
            raise HTTPException(status_code=400, detail="题材不能为空")
        
        if not orchestrator:
            raise HTTPException(status_code=503, detail="协调器不可用")
        
        # 生成剧本
        script = await orchestrator.generate_script(request.topic)
        
        # 根据格式要求导出
        if request.format.lower() == "markdown":
            script_content = orchestrator.export_script(script, "markdown")
        else:
            script_content = orchestrator.export_script(script, "json")
        
        return ScriptResponse(
            success=True,
            message="剧本生成成功",
            data={
                "title": script.title,
                "theme": script.theme,
                "genre": script.genre,
                "total_duration": script.total_duration,
                "scenes_count": len(script.scenes),
                "characters_count": len(script.characters),
                "created_at": script.created_at
            },
            script_content=script_content
        )
        
    except HTTPException:
        raise
    except Exception as e:
        return ScriptResponse(
            success=False,
            message=f"生成失败: {str(e)}"
        )


@app.get("/generate/{topic}")
async def generate_script_get(topic: str, format: str = "json"):
    """GET方式生成剧本（简化接口）"""
    request = ScriptRequest(topic=topic, format=format)
    return await generate_script(request)


@app.get("/history")
async def get_generation_history():
    """获取生成历史"""
    if not orchestrator:
        return {"total_generations": 0, "history": []}
    
    return {
        "total_generations": len(orchestrator.workflow_history),
        "history": orchestrator.workflow_history[-10:]  # 返回最近10条
    }


@app.post("/batch_generate")
async def batch_generate_scripts(topics: list[str], format: str = "json"):
    """批量生成剧本"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="协调器不可用")
    
    results = []
    
    for topic in topics:
        try:
            script = await orchestrator.generate_script(topic)
            script_content = orchestrator.export_script(script, format)
            
            results.append({
                "topic": topic,
                "success": True,
                "data": {
                    "title": script.title,
                    "theme": script.theme,
                    "total_duration": script.total_duration
                },
                "script_content": script_content
            })
        except Exception as e:
            results.append({
                "topic": topic,
                "success": False,
                "error": str(e)
            })
    
    successful = sum(1 for r in results if r["success"])
    
    return {
        "total": len(topics),
        "successful": successful,
        "failed": len(topics) - successful,
        "results": results
    }


@app.post("/test_ai")
async def test_ai_connection():
    """测试AI连接"""
    if not Config.is_deepseek_configured():
        return {
            "success": False,
            "message": "DeepSeek API未配置"
        }
    
    try:
        from ai_agents import DeepSeekClient
        client = DeepSeekClient()
        
        test_messages = [
            {"role": "system", "content": "你是一个测试助手。"},
            {"role": "user", "content": "请回复'连接成功'"}
        ]
        
        response = await client.chat_completion(test_messages)
        
        return {
            "success": True,
            "message": "AI连接测试成功",
            "response": response
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"AI连接测试失败: {str(e)}"
        }


if __name__ == "__main__":
    import uvicorn
    
    print("🚀 启动AI多智能体剧本生成API服务器...")
    print("📖 API文档: http://localhost:8000/docs")
    print("🔍 交互式文档: http://localhost:8000/redoc")
    
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=8000,
        reload=True
    )