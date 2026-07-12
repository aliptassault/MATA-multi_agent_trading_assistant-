"""
Fundamental Analysis Agent
Analyzes valuation, profitability, growth, financial health.
"""

import logging
from typing import Optional
import json

from ..core.state import TradingAgentState
from ..core.models import AgentSignal, AgentType, SignalType
from ..core.llm import get_llm
from ..prompts.agent_prompts import FUNDAMENTAL_AGENT_PROMPT

logger = logging.getLogger(__name__)


class FundamentalAgent:
    """Fundamental analysis specialist agent."""
    
    def __init__(self):
        self.llm = get_llm()
    
    async def analyze(self, state: TradingAgentState) -> Optional[AgentSignal]:
        """
        Analyze fundamental factors and return a signal.
        
        Args:
            state: Trading agent state with fundamental data
            
        Returns:
            AgentSignal with fundamental analysis results
        """
        if not state.fundamental_data:
            logger.warning(f"No fundamental data for {state.symbol}, skipping analysis")
            return None
        
        logger.info(f"Fundamental analysis for {state.symbol}")
        
        try:
            fund = state.fundamental_data
            
            # Format the prompt
            prompt = FUNDAMENTAL_AGENT_PROMPT.format(
                symbol=state.symbol,
                sector=state.sector or "Unknown",
                pe_ratio=fund.pe_ratio or "N/A",
                pb_ratio=fund.pb_ratio or "N/A",
                peg_ratio=fund.peg_ratio or "N/A",
                ev_ebitda=fund.ev_ebitda or "N/A",
                revenue_growth=fund.revenue_growth or 0,
                earnings_growth=fund.earnings_growth or 0,
                profit_margin=fund.profit_margin or 0,
                roe=fund.roe or 0,
                roic=fund.roic or 0,
                debt_to_equity=fund.debt_to_equity or 0,
                current_ratio=fund.current_ratio or "1.5",
                fcf=fund.fcf or 0,
                sector_pe=state.sector_pe or 20.0,
                sector_growth=state.sector_growth or 10.0,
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
                agent_type=AgentType.FUNDAMENTAL,
                signal=SignalType(analysis["signal"]),
                confidence=analysis.get("confidence", 50),
                score=analysis.get("score", 50),
                reasoning=analysis.get("reasoning", "Fundamental analysis complete"),
                factors=analysis.get("factors", []),
            )
            
            logger.info(f"Fundamental signal for {state.symbol}: {signal.signal} (score: {signal.score})")
            return signal
            
        except Exception as e:
            logger.error(f"Fundamental agent error for {state.symbol}: {e}")
            return None
