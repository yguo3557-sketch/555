"""
Service runner - Long-running agent service with scheduled execution.

Supports:
- Cron-like periodic analysis
- Watchlist monitoring
- Automated report generation
- OpenClaw integration for heartbeat/health checks
"""

import argparse
import json
import time
from datetime import datetime


def run_single_analysis(symbols: list[str]) -> dict:
    """Run a single analysis cycle."""
    from src.orchestrator import Orchestrator

    orchestrator = Orchestrator()
    return orchestrator.run(symbols=symbols, mode="full")


def run_scheduled_service(
    symbols: list[str],
    interval_minutes: int = 60,
    max_cycles: int = 0,
) -> None:
    """
    Run the agent service in a loop.

    Args:
        symbols: Symbols to monitor.
        interval_minutes: Minutes between each analysis cycle.
        max_cycles: Maximum number of cycles (0 = unlimited).
    """
    cycle = 0

    print(f"🔄 启动定时服务 | 标的: {symbols} | 间隔: {interval_minutes}min")
    print(f"   按 Ctrl+C 停止\n")

    while True:
        cycle += 1
        if max_cycles > 0 and cycle > max_cycles:
            print(f"\n✅ 达到最大循环次数 ({max_cycles})，服务停止")
            break

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"\n{'='*60}")
        print(f"🕐 第 {cycle} 轮分析 | {timestamp}")
        print(f"{'='*60}")

        try:
            result = run_single_analysis(symbols)

            # Save report
            report_file = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(report_file, "w", encoding="utf-8") as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print(f"📄 报告已保存: {report_file}")

        except Exception as e:
            print(f"❌ 分析出错: {e}")

        if max_cycles > 0 and cycle >= max_cycles:
            break

        print(f"\n⏳ 等待 {interval_minutes} 分钟后开始下一轮...")
        time.sleep(interval_minutes * 60)


def main():
    parser = argparse.ArgumentParser(description="MiMo Agent Service Runner")
    parser.add_argument(
        "--symbols",
        type=str,
        default="AAPL,TSLA,NVDA",
        help="Comma-separated stock symbols to monitor",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=60,
        help="Analysis interval in minutes (default: 60)",
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run a single analysis and exit",
    )
    parser.add_argument(
        "--max-cycles",
        type=int,
        default=0,
        help="Maximum number of cycles (default: unlimited)",
    )
    args = parser.parse_args()

    symbols = [s.strip() for s in args.symbols.split(",")]

    if args.once:
        result = run_single_analysis(symbols)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        run_scheduled_service(
            symbols=symbols,
            interval_minutes=args.interval,
            max_cycles=args.max_cycles,
        )


if __name__ == "__main__":
    main()
