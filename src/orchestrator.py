"""
Orchestrator - Multi-Agent coordination and workflow management.

Coordinates the execution of MarketAnalysisAgent, RiskAssessmentAgent,
and StrategyGenerationAgent in a LangGraph state machine.

Workflow:
1. Data Collection → 2. Parallel Agent Execution →
3. Strategy Fusion → 4. Report Generation
"""

from typing import Any, Optional

from .base_agent import AgentResult
from .market_agent import MarketAnalysisAgent
from .risk_agent import RiskAssessmentAgent
from .strategy_agent import StrategyGenerationAgent


class OrchestratorState:
    """
    Shared state that flows through the orchestration pipeline.

    Each agent reads from and writes to this state, enabling
    coordinated multi-agent collaboration.
    """

    def __init__(self, symbols: list[str]):
        self.symbols = symbols
        self.market_results: dict[str, AgentResult] = {}
        self.risk_results: dict[str, AgentResult] = {}
        self.strategy_results: dict[str, AgentResult] = {}
        self.errors: list[str] = []
        self.total_tokens_used: int = 0
        self.total_cost_usd: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        """Serialize state for reporting."""
        return {
            "symbols": self.symbols,
            "market_analyzed": list(self.market_results.keys()),
            "risk_assessed": list(self.risk_results.keys()),
            "strategies_generated": list(self.strategy_results.keys()),
            "errors": self.errors,
            "total_tokens": self.total_tokens_used,
            "total_cost_usd": round(self.total_cost_usd, 4),
        }


class Orchestrator:
    """
    Multi-Agent orchestrator using a sequential pipeline pattern.

    Coordinates three specialized agents:
    1. MarketAnalysisAgent → Technical/fundamental analysis
    2. RiskAssessmentAgent → Risk metrics calculation
    3. StrategyGenerationAgent → Final strategy output

    In production, this would use LangGraph's state machine for
    conditional branching and parallel execution.
    """

    def __init__(self):
        self.market_agent = MarketAnalysisAgent()
        self.risk_agent = RiskAssessmentAgent()
        self.strategy_agent = StrategyGenerationAgent()

    def run(
        self,
        symbols: list[str],
        mode: str = "full",
    ) -> dict[str, Any]:
        """
        Run the full orchestration pipeline.

        Args:
            symbols: List of ticker symbols to analyze.
            mode: Execution mode:
                - "full": Complete pipeline (all agents)
                - "analysis_only": Market + Risk only (no strategy)
                - "strategy_only": Skip to strategy generation

        Returns:
            Dictionary with complete orchestration results.
        """
        state = OrchestratorState(symbols)
        print(f"\n{'='*60}")
        print(f"🚀 MiMo-Agent-Orchestrator 启动")
        print(f"   标的: {', '.join(symbols)}")
        print(f"   模式: {mode}")
        print(f"{'='*60}\n")

        # Phase 1: Market Analysis
        if mode in ("full", "analysis_only"):
            print("📊 [Phase 1/3] 市场分析中...")
            for symbol in symbols:
                try:
                    result = self.market_agent.analyze_symbol(symbol)
                    state.market_results[symbol] = result
                    state.total_tokens_used += result.tokens_used
                    state.total_cost_usd += result.cost_usd

                    status = "✅" if result.success else "❌"
                    model_short = result.model_used.split("/")[-1]
                    print(f"   {status} {symbol} | 模型: {model_short} | "
                          f"耗时: {result.latency_ms}ms")
                except Exception as e:
                    state.errors.append(f"Market analysis failed for {symbol}: {e}")
                    print(f"   ❌ {symbol} | 错误: {e}")

        # Phase 2: Risk Assessment
        if mode in ("full", "analysis_only"):
            print("\n⚠️  [Phase 2/3] 风险评估中...")
            for symbol in symbols:
                try:
                    result = self.risk_agent.assess_risk(symbol)
                    state.risk_results[symbol] = result
                    state.total_tokens_used += result.tokens_used
                    state.total_cost_usd += result.cost_usd

                    status = "✅" if result.success else "❌"
                    model_short = result.model_used.split("/")[-1]
                    print(f"   {status} {symbol} | 模型: {model_short} | "
                          f"耗时: {result.latency_ms}ms")
                except Exception as e:
                    state.errors.append(f"Risk assessment failed for {symbol}: {e}")
                    print(f"   ❌ {symbol} | 错误: {e}")

        # Phase 3: Strategy Generation
        if mode in ("full", "strategy_only"):
            print("\n🎯 [Phase 3/3] 策略生成中...")
            for symbol in symbols:
                market_result = state.market_results.get(symbol)
                risk_result = state.risk_results.get(symbol)

                try:
                    result = self.strategy_agent.generate_strategy(
                        market_result=market_result,
                        risk_result=risk_result,
                        symbol=symbol,
                    )
                    state.strategy_results[symbol] = result
                    state.total_tokens_used += result.tokens_used
                    state.total_cost_usd += result.cost_usd

                    status = "✅" if result.success else "❌"
                    model_short = result.model_used.split("/")[-1]
                    print(f"   {status} {symbol} | 模型: {model_short} | "
                          f"耗时: {result.latency_ms}ms")
                except Exception as e:
                    state.errors.append(f"Strategy generation failed for {symbol}: {e}")
                    print(f"   ❌ {symbol} | 错误: {e}")

        # Summary
        print(f"\n{'='*60}")
        print(f"📋 执行摘要:")
        print(f"   分析标的: {len(symbols)} 个")
        print(f"   市场分析: {len(state.market_results)}/{len(symbols)} 成功")
        print(f"   风险评估: {len(state.risk_results)}/{len(symbols)} 成功")
        print(f"   策略生成: {len(state.strategy_results)}/{len(symbols)} 成功")
        print(f"   总 Token 消耗: {state.total_tokens_used:,}")
        print(f"   总成本: ${state.total_cost_usd:.4f}")
        if state.errors:
            print(f"   ⚠️  错误: {len(state.errors)} 个")
        print(f"{'='*60}\n")

        return state.to_dict()


def main():
    """CLI entry point for the orchestrator."""
    import argparse

    parser = argparse.ArgumentParser(description="MiMo-Agent-Orchestrator")
    parser.add_argument(
        "--symbols",
        type=str,
        default="AAPL",
        help="Comma-separated stock symbols (default: AAPL)",
    )
    parser.add_argument(
        "--mode",
        choices=["full", "analysis_only", "strategy_only"],
        default="full",
        help="Execution mode (default: full)",
    )
    args = parser.parse_args()

    symbols = [s.strip() for s in args.symbols.split(",")]
    orchestrator = Orchestrator()
    results = orchestrator.run(symbols=symbols, mode=args.mode)

    # Output JSON result
    import json
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
