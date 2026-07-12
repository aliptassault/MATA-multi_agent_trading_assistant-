"""
Quantitative Analysis Agent
Analyzes factor models, statistical signals, and volatility-adjusted metrics.
"""

import logging
from typing import Optional
import json

from ..core.state import TradingAgentState
from ..core.models import AgentSignal, AgentType, SignalType
from ..core.llm import get_llm
from ..prompts.agent_prompts import QUANT_AGENT_PROMPT

logger = logging.getLogger(__name__)


class QuantAgent:
    """Quantitative analysis specialist agent."""
    
    def __init__(self):
        self.llm = get_llm()
    
    def _compute_value_score(self, fund_data) -> float:
        """Compute value score from fundamental ratios (0-100)."""
        if not fund_data:
            return 50
        
        scores = []
        # Lower P/E is better (inverse normalized)
        if fund_data.pe_ratio:
            pe_score = max(0, min(100, 100 - (fund_data.pe_ratio / 30) * 100))
            scores.append(pe_score)
        
        # Higher ROE is better
        if fund_data.roe:
            roe_score = max(0, min(100, fund_data.roe * 10))
            scores.append(roe_score)
        
        # Lower debt-to-equity is better
        if fund_data.debt_to_equity:
            de_score = max(0, min(100, 100 - (fund_data.debt_to_equity * 20)))
            scores.append(de_score)
        
        return sum(scores) / len(scores) if scores else 50
    
    def _compute_momentum_score(self, market_data) -> float:
        """Compute momentum score from price trends (0-100)."""
        if not market_data:
            return 50
        
        scores = []
        # Distance from 200MA (higher is more bullish)
        if market_data.sma_200:
            dist_pct = ((market_data.price - market_data.sma_200) / market_data.sma_200) * 100
            momentum_score = max(0, min(100, 50 + (dist_pct / 2)))
            scores.append(momentum_score)
        
        # RSI signal (30-70 is neutral, <30 oversold, >70 overbought)
        if market_data.rsi:
            if market_data.rsi < 30:
                rsi_score = 75  # Oversold = bullish
            elif market_data.rsi > 70:
                rsi_score = 25  # Overbought = bearish
            else:
                rsi_score = 50  # Neutral
            scores.append(rsi_score)
        
        return sum(scores) / len(scores) if scores else 50
    
    def _compute_quality_score(self, fund_data) -> float:
        """Compute quality score from profitability metrics (0-100)."""
        if not fund_data:
            return 50
        
        scores = []
        # Higher profit margin is better
        if fund_data.profit_margin is not None:
            pm_score = max(0, min(100, fund_data.profit_margin * 100))
            scores.append(pm_score)
        
        # Higher ROIC is better
        if fund_data.roic:
            roic_score = max(0, min(100, fund_data.roic * 10))
            scores.append(roic_score)
        
        # Lower debt-to-equity indicates quality
        if fund_data.debt_to_equity:
            de_score = max(0, min(100, 100 - (fund_data.debt_to_equity * 20)))
            scores.append(de_score)
        
        return sum(scores) / len(scores) if scores else 50
    
    def _compute_growth_score(self, fund_data) -> float:
        """Compute growth score from earnings growth (0-100)."""
        if not fund_data:
            return 50
        
        scores = []
        # Higher earnings growth is better
        if fund_data.earnings_growth is not None:
            eg_score = max(0, min(100, fund_data.earnings_growth * 5))
            scores.append(eg_score)
        
        # Higher revenue growth is better
        if fund_data.revenue_growth is not None:
            rg_score = max(0, min(100, fund_data.revenue_growth * 5))
            scores.append(rg_score)
        
        return sum(scores) / len(scores) if scores else 50
    
    def _compute_volatility_score(self, historical_prices: list) -> float:
        """Compute volatility score from returns (0-100, lower volatility = higher score)."""
        if not historical_prices or len(historical_prices) < 2:
            return 50
        
        returns = []
        for i in range(1, len(historical_prices)):
            prev_price = historical_prices[i-1].get('close', 0)
            curr_price = historical_prices[i].get('close', 0)
            if prev_price > 0:
                ret = (curr_price - prev_price) / prev_price
                returns.append(ret)
        
        if not returns:
            return 50
        
        import statistics
        volatility = statistics.stdev(returns) if len(returns) > 1 else 0
        # Lower volatility = higher score (invert: 100 - normalized volatility)
        vol_score = max(0, min(100, 100 - (volatility * 100)))
        return vol_score
    
    def _compute_rsi(self, market_data) -> float:
        """Use RSI from market snapshot if available."""
        if market_data and market_data.rsi:
            return market_data.rsi
        return 50  # Default neutral RSI
    
    async def analyze(self, state: TradingAgentState) -> Optional[AgentSignal]:
        """
        Analyze quantitative factors and return a signal.
        
        Args:
            state: Trading agent state with price and factor data
            
        Returns:
            AgentSignal with quantitative analysis results
        """
        if not state.market_snapshot:
            logger.warning(f"No market data for {state.symbol}, skipping quant analysis")
            return None
        
        logger.info(f"Quant analysis for {state.symbol}")
        
        try:
            # Compute factor scores
            value_score = self._compute_value_score(state.fundamental_data)
            momentum_score = self._compute_momentum_score(state.market_snapshot)
            quality_score = self._compute_quality_score(state.fundamental_data)
            growth_score = self._compute_growth_score(state.fundamental_data)
            volatility_score = self._compute_volatility_score(state.historical_prices)
            relative_strength = self._compute_rsi(state.market_snapshot)
            
            # Compute technical metrics
            return_1m = 5.0  # Would fetch from historical data
            return_3m = 10.0
            return_6m = 20.0
            volatility_30d = (100 - volatility_score) / 10  # Rough conversion
            sharpe_ratio = 1.2 if volatility_30d > 0 else 0
            market_correlation = 0.7  # Would compute from market data
            
            # Distance to 200-day MA
            if state.market_snapshot and state.market_snapshot.sma_200:
                dist_200ma = ((state.market_snapshot.price - state.market_snapshot.sma_200) / state.market_snapshot.sma_200) * 100
            else:
                dist_200ma = 5.0
            
            # 52-week percentile (would compute from historical data)
            percentile_52w = 65
            
            # Format the prompt with computed metrics
            prompt = QUANT_AGENT_PROMPT.format(
                symbol=state.symbol,
                value_score=value_score,
                momentum_score=momentum_score,
                quality_score=quality_score,
                growth_score=growth_score,
                volatility_score=volatility_score,
                relative_strength=relative_strength,
                return_1m=return_1m,
                return_3m=return_3m,
                return_6m=return_6m,
                volatility_30d=volatility_30d,
                sharpe_ratio=sharpe_ratio,
                market_correlation=market_correlation,
                dist_200ma=dist_200ma,
                percentile_52w=percentile_52w,
            )
            
            # Call LLM for analysis
            response = await self.llm.ainvoke(prompt)
            content = response.content
            
            # Extract JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            
            analysis = json.loads(content.strip())
            
            signal = AgentSignal(
                agent_type=AgentType.QUANT,
                signal=SignalType(analysis["signal"]),
                confidence=analysis.get("confidence", 50),
                score=analysis.get("score", 50),
                reasoning=analysis.get("reasoning", "Quant analysis complete"),
                factors=analysis.get("factors", []),
            )
            
            logger.info(f"Quant signal for {state.symbol}: {signal.signal} (score: {signal.score})")
            return signal
            
        except Exception as e:
            logger.error(f"Quant agent error for {state.symbol}: {e}")
            return None
