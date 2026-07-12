"""
LangGraph state machine definition for the trading agents system.
Defines the shared state that flows through agent nodes.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any, Annotated
from pydantic import BaseModel, Field
from operator import add

from .models import (
    SignalType,
    AgentSignal,
    AggregatedSignal,
    MarketSnapshot,
    FundamentalData,
    NewsEvent,
    TradeDecision,
    PortfolioMetrics,
)


def _keep_first(a: str, b: str) -> str:
    """Reducer for symbol: keeps the first non-empty value."""
    return a if a else b


def _keep_first_snapshot(a: Optional['MarketSnapshot'], b: Optional['MarketSnapshot']) -> Optional['MarketSnapshot']:
    """Reducer for market_snapshot: keeps the first non-None value."""
    return a if a is not None else b


def _keep_first_fundamental(a: Optional['FundamentalData'], b: Optional['FundamentalData']) -> Optional['FundamentalData']:
    """Reducer for fundamental_data: keeps the first non-None value."""
    return a if a is not None else b


def _keep_first_signal(a: Optional['AgentSignal'], b: Optional['AgentSignal']) -> Optional['AgentSignal']:
    """Reducer for agent signals: keeps the first non-None value."""
    return a if a is not None else b


def _keep_first_aggregated(a: Optional['AggregatedSignal'], b: Optional['AggregatedSignal']) -> Optional['AggregatedSignal']:
    """Reducer for aggregated_signal: keeps the first non-None value."""
    return a if a is not None else b


def _keep_first_decision(a: Optional['TradeDecision'], b: Optional['TradeDecision']) -> Optional['TradeDecision']:
    """Reducer for trade_decision: keeps the first non-None value."""
    return a if a is not None else b


def _keep_first_portfolio_value(a: Optional[float], b: Optional[float]) -> Optional[float]:
    """Reducer for current_portfolio_value: keeps the first non-None value."""
    return a if a is not None else b


def _merge_dict(a: Dict[str, Any], b: Dict[str, Any]) -> Dict[str, Any]:
    """Reducer for dict fields: merges dictionaries."""
    result = a.copy() if a else {}
    if b:
        result.update(b)
    return result


def _keep_first_datetime(a: datetime, b: datetime) -> datetime:
    """Reducer for datetime fields: keeps the first value."""
    return a if a else b


class TradingAgentState(BaseModel):
    """
    Shared state for the trading agent graph.
    
    This state flows through:
    1. Market Scanner → Select candidates
    2. Parallel Agent Nodes → Generate signals
    3. Aggregator → Combine signals
    4. Risk Gate → Position sizing
    5. Decision → Create trade
    """
    
    # === MARKET & CANDIDATE DATA ===
    
    # Universe of candidates to analyze
    candidate_symbols: Annotated[list[str], add] = Field(default_factory=list)
    
    # Current symbol being analyzed
    symbol: Annotated[str, _keep_first] = ""
    
    # Company metadata
    sector: Annotated[Optional[str], _keep_first] = None
    market_cap_b: Annotated[Optional[float], _keep_first_portfolio_value] = None  # Market cap in billions
    key_dates: Annotated[Optional[str], _keep_first] = None  # Important dates (earnings, etc.)
    sector_pe: Annotated[Optional[float], _keep_first_portfolio_value] = None  # Sector average P/E
    sector_growth: Annotated[Optional[float], _keep_first_portfolio_value] = None  # Sector avg growth
    
    # Market data snapshot
    market_snapshot: Annotated[Optional[MarketSnapshot], _keep_first_snapshot] = None
    
    # Market snapshots for all candidates
    market_snapshots: Annotated[Dict[str, MarketSnapshot], _merge_dict] = Field(default_factory=dict)
    
    # Fundamental data
    fundamental_data: Annotated[Optional[FundamentalData], _keep_first_fundamental] = None
    
    # Recent news
    recent_news: Annotated[list[NewsEvent], add] = Field(default_factory=list)
    
    # Historical data for technical analysis (OHLCV)
    historical_prices: Annotated[list[Dict[str, Any]], add] = Field(default_factory=list)
    
    # === AGENT SIGNALS ===
    
    technical_signal: Annotated[Optional[AgentSignal], _keep_first_signal] = None
    fundamental_signal: Annotated[Optional[AgentSignal], _keep_first_signal] = None
    news_signal: Annotated[Optional[AgentSignal], _keep_first_signal] = None
    quant_signal: Annotated[Optional[AgentSignal], _keep_first_signal] = None
    risk_signal: Annotated[Optional[AgentSignal], _keep_first_signal] = None
    
    # === AGGREGATION & DECISION ===
    
    # Combined signal from all agents
    aggregated_signal: Annotated[Optional[AggregatedSignal], _keep_first_aggregated] = None
    
    # Final trade decision (post-risk gate)
    trade_decision: Annotated[Optional[TradeDecision], _keep_first_decision] = None
    
    # === METADATA & CONTROL ===
    
    scan_timestamp: Annotated[datetime, _keep_first_datetime] = Field(default_factory=datetime.utcnow)
    
    # Track which agents completed successfully
    completed_agents: Annotated[list[str], add] = Field(default_factory=list)
    failed_agents: Annotated[list[str], add] = Field(default_factory=list)
    
    # Error tracking
    errors: Annotated[list[Dict[str, str]], add] = Field(default_factory=list)
    
    # Execution logs
    logs: Annotated[list[str], add] = Field(default_factory=list)
    
    # Portfolio context
    current_portfolio_value: Annotated[Optional[float], _keep_first_portfolio_value] = None
    current_positions: Annotated[Dict[str, float], _merge_dict] = Field(default_factory=dict)
    
    # Configuration overrides
    config: Annotated[Dict[str, Any], _merge_dict] = Field(default_factory=dict)
    
    def add_log(self, message: str):
        """Add a log message."""
        self.logs.append(f"[{datetime.utcnow().isoformat()}] {message}")
    
    def add_error(self, agent: str, error: str):
        """Track agent errors."""
        self.errors.append({"agent": agent, "error": error, "timestamp": datetime.utcnow().isoformat()})
        self.failed_agents.append(agent)
    
    def mark_completed(self, agent: str):
        """Mark an agent as completed."""
        if agent not in self.completed_agents:
            self.completed_agents.append(agent)
    
    def get_completion_status(self) -> Dict[str, bool]:
        """Return completion status of all agents."""
        agents = ["TECHNICAL", "FUNDAMENTAL", "NEWS", "QUANT", "RISK"]
        return {
            agent: agent in self.completed_agents
            for agent in agents
        }
