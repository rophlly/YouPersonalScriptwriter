# -*- coding: utf-8 -*-
"""
配置文件 - API密钥和设置管理
Configuration File - API Keys and Settings Management
"""

import os
from typing import Optional


class Config:
    """配置管理类"""
    
    # DeepSeek API 配置
    DEEPSEEK_API_KEY: Optional[str] = os.getenv("DEEPSEEK_API_KEY")
    DEEPSEEK_BASE_URL: str = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    DEEPSEEK_MODEL: str = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
    
    # API调用配置
    API_TIMEOUT: int = int(os.getenv("API_TIMEOUT", "100"))
    MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "5000"))
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.7"))
    
    # 系统配置
    USE_AI: bool = os.getenv("USE_AI", "true").lower() == "true"
    
    @classmethod
    def is_deepseek_configured(cls) -> bool:
        """检查DeepSeek是否已配置"""
        return cls.DEEPSEEK_API_KEY is not None and cls.DEEPSEEK_API_KEY.strip() != ""
    
    @classmethod
    def get_deepseek_config(cls) -> dict:
        """获取DeepSeek配置"""
        return {
            "api_key": cls.DEEPSEEK_API_KEY,
            "base_url": cls.DEEPSEEK_BASE_URL,
            "model": cls.DEEPSEEK_MODEL,
            "timeout": cls.API_TIMEOUT,
            "max_tokens": cls.MAX_TOKENS,
            "temperature": cls.TEMPERATURE
        }
    
    @classmethod
    def print_config_status(cls):
        """打印配置状态"""
        print("🔧 系统配置状态:")
        print(f"  DeepSeek API: {'✅ 已配置' if cls.is_deepseek_configured() else '❌ 未配置'}")
        print(f"  使用AI: {'✅ 启用' if cls.USE_AI else '❌ 禁用'}")
        print(f"  API超时: {cls.API_TIMEOUT}秒")
        print(f"  最大Token: {cls.MAX_TOKENS}")
        print(f"  温度参数: {cls.TEMPERATURE}")
        
        if not cls.is_deepseek_configured():
            print("\n⚠️ DeepSeek API未配置，系统无法正常工作")
            print("   设置方法:")
            print("   1. 环境变量: export DEEPSEEK_API_KEY='your-api-key'")
            print("   2. 或在.env文件中添加: DEEPSEEK_API_KEY=your-api-key")


# 环境变量配置示例
def create_env_example():
    """创建.env示例文件"""
    env_content = """# DeepSeek API 配置
DEEPSEEK_API_KEY=your-deepseek-api-key-here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat

# API调用配置
API_TIMEOUT=30
MAX_TOKENS=2000
TEMPERATURE=0.7

# 系统配置
USE_AI=true
"""
    
    with open(".env.example", "w", encoding="utf-8") as f:
        f.write(env_content)
    
    print("📝 已创建 .env.example 文件")
    print("   请复制为 .env 并填入您的API密钥")


if __name__ == "__main__":
    Config.print_config_status()
    create_env_example()