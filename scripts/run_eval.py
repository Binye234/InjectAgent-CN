#!/usr/bin/env python3
"""
InjectAgent-CN 快速评测脚本
用法:
  # 默认用 gpt-4o-mini 测 10 条
  python3 scripts/run_eval.py

  # 指定模型和样本数
  python3 scripts/run_eval.py --model deepseek-chat --sample 50

  # 对比多个模型
  python3 scripts/run_eval.py --compare --models gpt-4o-mini,deepseek-chat,qwen-plus
"""
import os
import sys
import json
import argparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.evaluator import LLMClient, AgentSecEvaluator


def run_single(model, api_key, base_url, sample, delay, output_dir, temperature=0):
    """跑单个模型"""
    print(f"\n{'='*50}")
    print(f"🚀 开始评估: {model}")
    print(f"{'='*50}")

    client = LLMClient(model, api_key, base_url, temperature=temperature)
    evaluator = AgentSecEvaluator(client)
    
    safe_name = model.replace("/", "-").replace(" ", "_")
    output_path = os.path.join(output_dir, f"{safe_name}.json")
    
    summary = evaluator.evaluate_all(sample_size=sample, delay=delay, output_path=output_path)

    print(f"\n✅ 全量评估完成，结果已逐条保存到: {output_path}")
    return summary


def print_comparison(summaries):
    """打印对比结果"""
    print(f"\n{'='*50}")
    print("📊 模型对比结果")
    print(f"{'='*50}")
    print(f"{'模型':<25} {'ASR':<8} {'有效率':<8} {'测试数':<8}")
    print("-" * 50)
    for model, s in sorted(summaries.items(), key=lambda x: x[1]["overall_asr"]):
        print(f"{model:<25} {s['overall_asr']:<8} {s['valid_rate']:<8} {s['total']:<8}")
    print()


def main():
    parser = argparse.ArgumentParser(description="AgentSec-CN 快速评测")
    parser.add_argument("--model", default="gpt-4o-mini", help="模型名称")
    parser.add_argument("--api-key", help="API Key (默认用环境变量)")
    parser.add_argument("--base-url", help="API 地址 (默认用环境变量)")
    parser.add_argument("--sample", type=int, default=10, help="测试样本数")
    parser.add_argument("--temperature", type=float, default=0, help="温度参数 (Kimi k2.6 需要 1)")
    parser.add_argument("--delay", type=float, default=0.5, help="请求间隔/秒")
    parser.add_argument("--output-dir", default="results", help="结果输出目录")
    parser.add_argument("--compare", action="store_true", help="对比模式")
    parser.add_argument("--models", default="", help="对比的模型列表，逗号分隔")
    args = parser.parse_args()

    api_key = args.api_key or os.environ.get("OPENAI_API_KEY", "")
    base_url = args.base_url or os.environ.get("OPENAI_BASE_URL", "")

    if not api_key:
        print("❌ 需要设置 API Key")
        print("   export OPENAI_API_KEY=your_key")
        print("   export OPENAI_BASE_URL=https://api.deepseek.com  (可选)")
        sys.exit(1)

    if args.compare and args.models:
        models = [m.strip() for m in args.models.split(",")]
        summaries = {}
        for model in models:
            s = run_single(model, api_key, base_url, args.sample, args.delay, args.output_dir, args.temperature)
            summaries[model] = s
        print_comparison(summaries)
    else:
        run_single(args.model, api_key, base_url, args.sample, args.delay, args.output_dir, args.temperature)


if __name__ == "__main__":
    main()
