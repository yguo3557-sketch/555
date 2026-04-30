"""
Risk Assessment Agent - Position risk analysis and management.

Responsibilities:
- Volatility calculation (historical & implied)
- Value at Risk (VaR) estimation
- Maximum drawdown analysis
- Correlation matrix for portfolio
- Stop-loss / take-profit recommendations
"""

from typing import Any

from .base_agent import BaseAgent, AgentResult
from .model_router import TaskType


class RiskAssessmentAgent(BaseAgent):
    """
    Agent specialized in financial risk assessment.

    Uses GPT-4o-mini for cost-effective rapid calculations.
    Focuses on quantitative risk metrics and position sizing.
    """

    SYSTEM_PROMPT = """你是一个专业的量化交易风险评估 AI Agent。你的职责是：

1. **波动率分析**：
   - 计算历史波动率（日/周/月）
   - 识别异常波动区间

2. **风险指标计算**：
   - VaR (Value at Risk) 在 95%/99% 置信度下
   - 最大回撤 (Maximum Drawdown)
   - 夏普比率 (Sharpe Ratio)

3. **仓位管理建议**：
   - 建议仓位大小（基于风险预算）
   - 止损位和止盈位
   - 风险收益比评估

请基于提供的数据进行专业分析，输出 JSON 格式结果。"""

    def __init__(self):
        super().__init__(
            name="RiskAssessmentAgent",
            task_type=TaskType.COST_SENSITIVE,
        )

    def _build_prompt(
        self,
        symbol: str = "",
        portfolio_data: str = "",
        price_history: str = "",
        **kwargs
    ) -> str:
        """Build prompt with portfolio and price data."""
        return f"""{self.SYSTEM_PROMPT}

## 分析标的：{symbol or '未指定'}

## 组合数据：
{portfolio_data or '（未提供组合数据）'}

## 价格历史：
{price_history or '（未提供价格历史）'}

请进行完整的风险评估，输出 JSON 格式结果。"""

    def _parse_response(self, raw_response: str) -> dict[str, Any]:
        """
        Parse LLM response into structured risk assessment.

        Expected structure:
        {
            "volatility": {"daily": float, "monthly": float},
            "var_95": float,
            "max_drawdown": float,
            "sharpe_ratio": float,
            "position_size_suggestion": float,
            "stop_loss": float,
            "risk_reward_ratio": float,
            "risk_level": "LOW" | "MEDIUM" | "HIGH",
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
            "risk_level": "MEDIUM",
            "raw_assessment": raw_response,
            "reasoning": "无法解析为结构化数据",
        }

    def assess_risk(
        self,
        symbol: str,
        price_data: str = "",
        portfolio_data: str = "",
    ) -> AgentResult:
        """
        Assess risk for a specific symbol or portfolio.

        Args:
            symbol: Ticker symbol.
            price_data: Historical price data string.
            portfolio_data: Portfolio allocation data.

        Returns:
            AgentResult with risk assessment.
        """
        return self.execute(
            symbol=symbol,
            price_history=price_data,
            portfolio_data=portfolio_data,
        )
