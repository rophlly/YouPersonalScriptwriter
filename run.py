#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基于DeepSeek大模型的多智能体剧本生成系统 - 启动脚本
AI-Powered Multi-Agent Script Generation System - Launcher
"""

import sys
import subprocess
import argparse
from pathlib import Path


def run_ai_framework():
    """运行AI框架示例"""
    print("[AI] 启动AI多智能体剧本生成框架...")
    subprocess.run([sys.executable, "core/ai_agents.py"])


def run_test():
    """运行DeepSeek API测试"""
    print("🧪 运行DeepSeek API集成测试...")
    subprocess.run([sys.executable, "test_deepseek.py"])


def analyze_tokens():
    """分析Token使用记录"""
    print("📊 分析Token使用记录...")
    subprocess.run([sys.executable, "token_usage_log.py"])


def run_web_interface():
    """启动Web界面"""
    print("[WEB] 启动Web界面...")
    print("[INFO] 界面地址: http://localhost:8501")
    subprocess.run([sys.executable, "-m", "streamlit", "run", "core/web_interface.py"])


def run_api_server():
    """启动API服务器"""
    print("[API] 启动API服务器...")
    print("[INFO] API文档: http://localhost:8000/docs")
    subprocess.run([sys.executable, "core/api_server.py"])


def install_dependencies():
    """安装依赖"""
    print("📦 安装依赖包...")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])


def check_dependencies():
    """检查依赖"""
    print("[CHECK] 检查依赖...")
    
    required_packages = {
        "streamlit": "Web界面",
        "fastapi": "API服务器", 
        "uvicorn": "API服务器",
        "pydantic": "数据验证",
        "openai": "OpenAI SDK (DeepSeek API)"
    }
    
    missing_packages = []
    
    for package, description in required_packages.items():
        try:
            __import__(package)
            print(f"[OK] {package} - {description}")
        except ImportError:
            print(f"[MISSING] {package} - {description} (未安装)")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n[WARNING] 缺少依赖: {', '.join(missing_packages)}")
        print("运行 'python run.py --install' 安装依赖")
        return False
    else:
        print("\n[OK] 所有依赖已安装")
        
        # 检查AI配置
        try:
            from core.config import Config
            print("\n[AI] AI配置检查:")
            Config.print_config_status()
        except Exception as e:
            print(f"\n[ERROR] AI配置检查失败: {str(e)}")
        
        return True


def show_help():
    """显示帮助信息"""
    help_text = """
基于DeepSeek大模型的多智能体剧本生成系统

使用方法:
  python run.py [选项]

选项:
  --framework, -f    运行AI框架示例
  --web, -w          启动Web界面 (推荐)
  --api, -a          启动API服务器
  --test, -t         运行DeepSeek API测试
  --tokens           分析Token使用记录
  --install, -i      安装依赖包
  --check, -c        检查依赖和配置状态
  --config           创建配置文件示例
  --help, -h         显示此帮助信息

示例:
  python run.py --web          # 启动Web界面
  python run.py --test         # 测试DeepSeek API连接
  python run.py --framework    # 运行AI框架示例
  python run.py --api          # 启动API服务器
  python run.py --config       # 创建配置文件
  python run.py --install      # 安装依赖

推荐使用Web界面获得最佳体验:
  python run.py --web

Web界面功能:
  ✨ 可视化操作界面
  🎯 预设题材选择
  📊 生成历史和分析
  💾 一键导出下载
  📦 批量生成支持

注意: 本系统需要DeepSeek API密钥才能正常工作
   请先设置环境变量: DEEPSEEK_API_KEY=your-api-key
   或运行 'python run.py --config' 创建配置文件
"""
    print(help_text)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="AI多智能体剧本生成系统启动器")
    
    parser.add_argument("--framework", "-f", action="store_true", help="运行AI框架示例")
    parser.add_argument("--web", "-w", action="store_true", help="启动Web界面")
    parser.add_argument("--api", "-a", action="store_true", help="启动API服务器")
    parser.add_argument("--test", "-t", action="store_true", help="运行DeepSeek API测试")
    parser.add_argument("--tokens", action="store_true", help="分析Token使用记录")
    parser.add_argument("--install", "-i", action="store_true", help="安装依赖包")
    parser.add_argument("--check", "-c", action="store_true", help="检查依赖状态")
    parser.add_argument("--config", action="store_true", help="创建配置文件示例")
    
    args = parser.parse_args()
    
    # 如果没有参数，显示帮助
    if not any(vars(args).values()):
        show_help()
        return
    
    # 执行相应操作
    if args.install:
        install_dependencies()
    elif args.check:
        check_dependencies()
    elif args.config:
        from core.config import create_env_example
        create_env_example()
    elif args.framework:
        run_ai_framework()
    elif args.test:
        run_test()
    elif args.tokens:
        analyze_tokens()
    elif args.web:
        if check_dependencies():
            run_web_interface()
    elif args.api:
        if check_dependencies():
            run_api_server()


if __name__ == "__main__":
    main()