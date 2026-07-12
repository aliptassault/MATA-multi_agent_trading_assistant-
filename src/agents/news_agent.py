"""
News & Sentiment Analysis Agent
Analyzes recent news, events, and market sentiment.
"""

import logging
from typing import Optional
import json

from ..core.state import TradingAgentState
from ..core.models import AgentSignal, AgentType, SignalType
from ..core.llm import get_llm
from ..prompts.agent_prompts import NEWS_AGENT_PROMPT
from ..data.market_data import AlpacaMarketDataProvider

logger = logging.getLogger(__name__)


class NewsAgent:
    """News and sentiment analysis specialist agent."""
    
    def __init__(self):
        self.llm = get_llm()
        self.market_data = AlpacaMarketDataProvider()
    
    async def analyze(self, state: TradingAgentState) -> Optional[AgentSignal]:
        """
        Analyze news and sentiment, return a signal.
        
        Args:
            state: Trading agent state with recent news
            
        Returns:
            AgentSignal with news analysis results
        """
        logger.info(f"News analysis for {state.symbol}")
        
        try:
            # Fetch news from NewsAPI via market data provider
            news_events = await self.market_data.get_news(state.symbol, limit=5)
            
            # Format news items from API response
            news_items = "\n".join([
                f"- [{event.headline}] ({event.source})"
                for event in news_events
            ]) or "No recent news found"
            logger.info(f"Fetched {len(news_events)} news events for {state.symbol}")
            
            # Format the prompt
            prompt = NEWS_AGENT_PROMPT.format(
                symbol=state.symbol,
                news_items=news_items,
                sector=state.sector or "Unknown",
                market_cap_b=state.market_cap_b or 0.0,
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
            logger.info(f"News analysis result for {state.symbol}: {analysis}")
            signal = AgentSignal(
                agent_type=AgentType.NEWS,
                signal=SignalType(analysis["signal"]),
                confidence=analysis.get("confidence", 50),
                score=analysis.get("score", 50),
                reasoning=analysis.get("reasoning", "News analysis complete"),
                factors=analysis.get("factors", []),
            )
            
            logger.info(f"News signal for {state.symbol}: {signal.signal} (score: {signal.score})")
            return signal
            
        except Exception as e:
            logger.error(f"News agent error for {state.symbol}: {e}")
            return None
