"""
Technical Analysis Agent
Analyzes price action, trends, support/resistance, momentum indicators.
"""

import logging
from typing import Optional
import json

from ..core.state import TradingAgentState
from ..core.models import AgentSignal, AgentType, SignalType
from ..core.llm import get_llm
from ..prompts.agent_prompts import TECHNICAL_AGENT_PROMPT
from ..data.technical_indicators import (
    calculate_rsi,
    calculate_macd,
    calculate_ema,
    calculate_sma,
    get_52w_high_low,
    extract_closing_prices,
)

logger = logging.getLogger(__name__)


class TechnicalAgent:
    """Technical analysis specialist agent."""
    
    def __init__(self):
        self.llm = get_llm()
    
    async def analyze(self, state: TradingAgentState) -> Optional[AgentSignal]:
        """
        Analyze technical factors and return a signal.
        
        Args:
            state: Trading agent state with market snapshot and historical data
            
        Returns:
            AgentSignal with technical analysis results
        """
        if not state.market_snapshot:
            logger.warning(f"No market snapshot for {state.symbol}, skipping technical analysis")
            return None
        
        logger.info(f"Technical analysis for {state.symbol}")
        
        try:
            # Extract closing prices from historical data
            closing_prices = extract_closing_prices(state.historical_prices) if state.historical_prices else []
            
            # Calculate technical indicators from available data
            rsi = calculate_rsi(closing_prices) or 50.0
            macd, macd_signal = calculate_macd(closing_prices)
            macd = macd or 0.0
            ema_20 = calculate_ema(closing_prices, 20) or state.market_snapshot.price
            ema_50 = calculate_ema(closing_prices, 50) or state.market_snapshot.price
            sma_200 = calculate_sma(closing_prices, 200) or state.market_snapshot.price
            high_52w, low_52w = get_52w_high_low(state.historical_prices) if state.historical_prices else (state.market_snapshot.price, state.market_snapshot.price)
            
            # Format the prompt with calculated data
            prompt = TECHNICAL_AGENT_PROMPT.format(
                symbol=state.symbol,
                price=state.market_snapshot.price,
                volume=state.market_snapshot.volume,
                rsi=rsi,
                macd=macd,
                ema_20=ema_20,
                ema_50=ema_50,
                sma_200=sma_200,
                high_52w=high_52w if high_52w > 0 else state.market_snapshot.price,
                low_52w=low_52w if low_52w > 0 else state.market_snapshot.price,
                avg_vol_20d=state.market_snapshot.volume,
            )
            
            # Call LLM for analysis
            response = await self.llm.ainvoke(prompt)
            
            # Parse JSON response
            content = response.content
            
            # Extract JSON from response (may be wrapped in markdown code blocks)
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            
            analysis = json.loads(content.strip())
            
            # Create AgentSignal
            signal = AgentSignal(
                agent_type=AgentType.TECHNICAL,
                signal=SignalType(analysis["signal"]),
                confidence=analysis.get("confidence", 50),
                score=analysis.get("score", 50),
                reasoning=analysis.get("reasoning", "Technical analysis complete"),
                factors=analysis.get("factors", []),
            )
            
            logger.info(f"Technical signal for {state.symbol}: {signal.signal} (score: {signal.score})")
            return signal
            
        except Exception as e:
            logger.error(f"Technical agent error for {state.symbol}: {e}")
            return None
