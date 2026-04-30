"""
Market Analysis Agent - Technical & fundamental market analysis.

Responsibilities:
- K-line (candlestick) pattern recognition
- Technical indicator calculation (MACD, RSI, BOLL, MA)
- Sector/industry correlation analysis
- Trading signal generation (buy/sell/hold with confidence)
"""

from typing import Any

from .base_agent import BaseAgent, AgentResult
from .model_router import TaskType


class MarketAnalysisAgent(BaseAgent):
    """
    Agent specialized in financial market analysis.

    Uses GPT-4o for its strong code generation and analytical capabilities.
    Processes both technical indicators and fundamental data to generate
    actionable trading signals.
    """

    # System prompt for market analysis
    SYSTEM_PROMPT = """你是一个专业的量化交易市场分析 AI Agent。你的职责是：

1. **技术面分析**：
   - 识别K线形态（如锤子线、吞没形态、十字星等）
   - 计算并解读技术指标（MACD、RSI、BOLL、MA均线系统）
   - 判断趋势方向和强度

2. **信号生成**：
   - 输出明确的交易信号：买入(BUY) / 卖出(SELL) / 观望(HOLD)
   - 为每个信号提供置信度评分（0-100%）
   - 给出建议的入场价区间和止损位

3. **输出格式**：
   使用结构化的 JSON 格式输出分析结果。

请基于提供的数据进行专业分析，不要编造数据。"""

    def __init__(self):
        super().__init__(
            name="MarketAnalysisAgent",
            task_type=TaskType.DATA_ANALYSIS,
        )

    def _build_prompt(self, symbol: str = "", days: int = 30,
                      price_data: str = "", **kwargs) -> str:
        """Build prompt with market data context."""
        return f"""{self.SYSTEM_PROMPT}

## 分析标的：{symbol or '未指定'}
## 数据周期：最近 {days} 个交易日

## 价格数据：
{price_data or '（请在实际使用时接入实时数据源）'}

请进行完整的技术面分析，输出 JSON 格式结果。"""

    def _parse_response(self, raw_response: str) -> dict[str, Any]:
        """
        Parse LLM response into structured market analysis.

        Expected structure:
        {
            "signal": "BUY" | "SELL" | "HOLD",
            "confidence": 0-100,
            "entry_price": float,
            "stop_loss": float,
            "take_profit": [float, ...],
            "indicators": {...},
            "reasoning": "..."
        }
        """
        import json
        import re

        # Try to extract JSON from response
        json_match = re.search(r'\{[\s\S]*\}', raw_response)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass

        # Fallback: wrap in a structure
        return {
            "signal": "HOLD",
            "confidence": 50,
            "raw_analysis": raw_response,
            "reasoning": "无法解析为结构化数据，保留原始文本",
        }

    def analyze_symbol(self, symbol: str, days: int = 30) -> AgentResult:
        """
        Convenience method to analyze a specific symbol.

        Args:
            symbol: Stock ticker symbol (e.g., "AAPL", "000001.SZ").
            days: Number of trading days of historical data.

        Returns:
            AgentResult with market analysis.
        """
        price_data = self._fetch_price_data(symbol, days)
        return self.execute(symbol=symbol, days=days, price_data=price_data)

    def _fetch_price_data(self, symbol: str, days: int) -> str:
        """
        Fetch historical price data for the given symbol.

        In production, this would call yfinance/akshare.
        For demo purposes, returns template data.
        """
        try:
            import yfinance as yf
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=f"{days}d")
            if df.empty:
                return f"无法获取 {symbol} 的历史数据"
            return df.tail(20).to_string()
        except ImportError:
            return f"[演示模式] 请安装 yfinance 以获取 {symbol} 的真实数据"
        except Exception as e:
            return f"获取数据时出错: {e}"
