"""
Strategy Generation Agent - Multi-signal fusion and strategy output.

Responsibilities:
- Fuse signals from multiple analysis agents
- Generate executable trading strategies
- Confidence scoring with multi-factor weighting
- Position sizing and risk management rules
- Strategy backtesting recommendations
"""

from typing import Any, Optional

from .base_agent import BaseAgent, AgentResult
from .model_router import TaskType


class StrategyGenerationAgent(BaseAgent):
    """
    Agent specialized in generating trading strategies.

    Uses Claude 3.5 Sonnet for its superior reasoning capabilities.
    Synthesizes inputs from market analysis and risk assessment agents
    to produce actionable trading strategies.
    """

    SYSTEM_PROMPT = """你是一个专业的量化交易策略生成 AI Agent。你的职责是：

1. **多信号融合**：
   - 整合市场分析 Agent 的交易信号
   - 整合风险评估 Agent 的风险指标
   - 综合多个维度给出最终策略

2. **策略输出**：
   - 明确的做多/做空/观望方向
   - 建议仓位比例（0-100%）
   - 入场价、止损位、目标价位
   - 策略置信度评分（0-100%）

3. **风控规则**：
   - 单笔最大亏损限制
   - 组合最大回撤预警线
   - 加仓/减仓条件

请基于提供的分析结果，输出完整且可执行的交易策略（JSON 格式）。"""

    def __init__(self):
        super().__init__(
            name="StrategyGenerationAgent",
            task_type=TaskType.COMPLEX_REASONING,
        )

    def _build_prompt(
        self,
        market_analysis: str = "",
        risk_assessment: str = "",
        symbol: str = "",
        **kwargs
    ) -> str:
        """Build prompt with fused agent outputs."""
        return f"""{self.SYSTEM_PROMPT}

## 交易标的：{symbol or '未指定'}

## 市场分析结果（来自 MarketAnalysisAgent）：
{market_analysis or '（暂无市场分析数据）'}

## 风险评估结果（来自 RiskAssessmentAgent）：
{risk_assessment or '（暂无风险评估数据）'}

## 要求：
基于以上两个 Agent 的分析结果，综合判断并输出最终交易策略。
如果两个 Agent 的结论有冲突，请说明你的取舍理由。

输出 JSON 格式的完整策略。"""

    def _parse_response(self, raw_response: str) -> dict[str, Any]:
        """
        Parse LLM response into structured strategy.

        Expected structure:
        {
            "direction": "LONG" | "SHORT" | "NEUTRAL",
            "confidence": 0-100,
            "position_size_pct": 0-100,
            "entry_price": float,
            "stop_loss": float,
            "take_profit_levels": [float, ...],
            "holding_period": "...",
            "risk_management": {...},
            "reasoning": "..."
        }
        """
        import json
        import re

        json_match = re.search(r'\{[\s\S]*\}', raw_response)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass

        return {
            "direction": "NEUTRAL",
            "confidence": 50,
            "raw_strategy": raw_response,
            "reasoning": "无法解析为结构化数据",
        }

    def generate_strategy(
        self,
        market_result: Optional[AgentResult] = None,
        risk_result: Optional[AgentResult] = None,
        symbol: str = "",
    ) -> AgentResult:
        """
        Generate a trading strategy by fusing multiple agent outputs.

        This is the core orchestration method that coordinates the
        market analysis and risk assessment pipelines.

        Args:
            market_result: Output from MarketAnalysisAgent.
            risk_result: Output from RiskAssessmentAgent.
            symbol: Target ticker symbol.

        Returns:
            AgentResult with complete trading strategy.
        """
        market_data = ""
        if market_result and market_result.success:
            market_data = market_result.content

        risk_data = ""
        if risk_result and risk_result.success:
            risk_data = risk_result.content

        return self.execute(
            market_analysis=market_data,
            risk_assessment=risk_data,
            symbol=symbol,
        )
