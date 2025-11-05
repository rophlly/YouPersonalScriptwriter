# -*- coding: utf-8 -*-
"""
Token使用记录模块
Token Usage Logging Module
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, List


class TokenUsageLogger:
    """Token使用记录器"""
    
    def __init__(self, log_file: str = "token_usage.json"):
        self.log_file = log_file
        self.session_usage = []
        
    def log_usage(self, agent_name: str, model: str, prompt_tokens: int, 
                  completion_tokens: int, total_tokens: int, 
                  topic: str = "", step: str = ""):
        """记录Token使用"""
        usage_record = {
            "timestamp": datetime.now().isoformat(),
            "agent_name": agent_name,
            "model": model,
            "topic": topic,
            "step": step,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": total_tokens
        }
        
        self.session_usage.append(usage_record)
        self._save_to_file(usage_record)
        
    def _save_to_file(self, record: Dict[str, Any]):
        """保存记录到文件"""
        try:
            # 读取现有记录
            if os.path.exists(self.log_file):
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    existing_records = json.load(f)
            else:
                existing_records = []
            
            # 添加新记录
            existing_records.append(record)
            
            # 保存回文件
            with open(self.log_file, 'w', encoding='utf-8') as f:
                json.dump(existing_records, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            print(f"⚠️ Token使用记录保存失败: {str(e)}")
    
    def get_session_summary(self) -> Dict[str, Any]:
        """获取本次会话的Token使用总结"""
        if not self.session_usage:
            return {
                "total_tokens": 0, 
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_calls": 0,
                "estimated_cost_rmb": 0.0,
                "input_cost_rmb": 0.0,
                "output_cost_rmb": 0.0
            }
        
        total_tokens = sum(record["total_tokens"] for record in self.session_usage)
        total_calls = len(self.session_usage)
        
        # 估算成本（DeepSeek价格：输入2元/M tokens，输出3元/M tokens）
        total_prompt_tokens = sum(record["prompt_tokens"] for record in self.session_usage)
        total_completion_tokens = sum(record["completion_tokens"] for record in self.session_usage)
        
        input_cost = (total_prompt_tokens / 1000000) * 2.0
        output_cost = (total_completion_tokens / 1000000) * 3.0
        total_cost = input_cost + output_cost
        
        return {
            "total_tokens": total_tokens,
            "prompt_tokens": total_prompt_tokens,
            "completion_tokens": total_completion_tokens,
            "total_calls": total_calls,
            "estimated_cost_rmb": round(total_cost, 4),
            "input_cost_rmb": round(input_cost, 4),
            "output_cost_rmb": round(output_cost, 4)
        }
    
    def print_session_summary(self):
        """打印本次会话的Token使用总结"""
        summary = self.get_session_summary()
        
        print("\n" + "="*50)
        print("💰 本次会话Token使用总结")
        print("="*50)
        print(f"📞 API调用次数: {summary['total_calls']}")
        print(f"📝 输入Token: {summary['prompt_tokens']:,}")
        print(f"🤖 输出Token: {summary['completion_tokens']:,}")
        print(f"📊 总Token: {summary['total_tokens']:,}")
        print(f"💵 预估成本: ¥{summary['estimated_cost_rmb']}")
        print(f"   - 输入成本: ¥{summary['input_cost_rmb']}")
        print(f"   - 输出成本: ¥{summary['output_cost_rmb']}")
        print("="*50)


def analyze_token_usage(log_file: str = "token_usage.json"):
    """分析Token使用记录"""
    try:
        with open(log_file, 'r', encoding='utf-8') as f:
            records = json.load(f)
        
        if not records:
            print("📊 暂无Token使用记录")
            return
        
        # 按智能体统计
        agent_stats = {}
        total_tokens = 0
        total_cost = 0
        
        for record in records:
            agent = record["agent_name"]
            tokens = record["total_tokens"]
            prompt_tokens = record["prompt_tokens"]
            completion_tokens = record["completion_tokens"]
            
            if agent not in agent_stats:
                agent_stats[agent] = {
                    "calls": 0,
                    "total_tokens": 0,
                    "prompt_tokens": 0,
                    "completion_tokens": 0
                }
            
            agent_stats[agent]["calls"] += 1
            agent_stats[agent]["total_tokens"] += tokens
            agent_stats[agent]["prompt_tokens"] += prompt_tokens
            agent_stats[agent]["completion_tokens"] += completion_tokens
            
            total_tokens += tokens
            
            # 计算成本
            input_cost = (prompt_tokens / 1000000) * 2.0
            output_cost = (completion_tokens / 1000000) * 3.0
            total_cost += input_cost + output_cost
        
        print("\n" + "="*60)
        print("📊 历史Token使用分析")
        print("="*60)
        print(f"📅 记录时间范围: {records[0]['timestamp'][:10]} 至 {records[-1]['timestamp'][:10]}")
        print(f"📞 总API调用次数: {len(records)}")
        print(f"📊 总Token使用: {total_tokens:,}")
        print(f"💵 总预估成本: ¥{round(total_cost, 4)}")
        
        print(f"\n👥 各智能体使用统计:")
        for agent, stats in agent_stats.items():
            avg_tokens = stats["total_tokens"] / stats["calls"]
            agent_cost = (stats["prompt_tokens"] / 1000000) * 2.0 + (stats["completion_tokens"] / 1000000) * 3.0
            print(f"  {agent}:")
            print(f"    📞 调用次数: {stats['calls']}")
            print(f"    📊 总Token: {stats['total_tokens']:,}")
            print(f"    📈 平均Token: {avg_tokens:.0f}")
            print(f"    💵 预估成本: ¥{round(agent_cost, 4)}")
        
        print("="*60)
        
    except FileNotFoundError:
        print("📊 未找到Token使用记录文件")
    except Exception as e:
        print(f"❌ 分析Token使用记录失败: {str(e)}")


if __name__ == "__main__":
    analyze_token_usage()