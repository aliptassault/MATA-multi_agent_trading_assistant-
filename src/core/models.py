"""
Core data models for the trading agents system.
Uses Pydantic for validation and serialization.
"""

from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


class SignalType(str, Enum):
    """Trading signal types."""
    BUY = "BUY"
    HOLD = "HOLD"
    SELL = "SELL"


class AgentType(str, Enum):
    """Specialist agent types."""
    TECHNICAL = "TECHNICAL"
    FUNDAMENTAL = "FUNDAMENTAL"
    NEWS = "NEWS"
    QUANT = "QUANT"
    RISK = "RISK"
    SUPERVISOR = "SUPERVISOR"


class AgentSignal(BaseModel):
    """Output from a single specialist agent."""
    agent_type: AgentType
    signal: SignalType
    confidence: float = Field(ge=0, le=100, description="Confidence score 0-100")
    score: float = Field(ge=0, le=100, description="Raw score 0-100")
    reasoning: str
    factors: List[str] = Field(default_factory=list, description="Key factors considered")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    model_config = ConfigDict(use_enum_values=False)


class AggregatedSignal(BaseModel):
    """Aggregated signal from all agents."""
    symbol: str
    timestamp: datetime
    
    # Individual signals
    technical_signal: Optional[AgentSignal] = None
    fundamental_signal: Optional[AgentSignal] = None
    news_signal: Optional[AgentSignal] = None
    quant_signal: Optional[AgentSignal] = None
    risk_signal: Optional[AgentSignal] = None
    
    # Composite metrics
    composite_score: float = Field(ge=0, le=100)
    composite_signal: SignalType
    composite_confidence: float = Field(ge=0, le=100)
    
    # Position sizing (deterministic)
    position_size_pct: float = Field(ge=0, le=1)
    stop_loss_pct: float = Field(ge=0, le=1)
    take_profit_pct: Optional[float] = Field(default=None, ge=0, le=2)
    
    # Metadata
    review_horizon_days: int = Field(default=5)
    reasons: List[str] = Field(default_factory=list)
    risks: List[str] = Field(default_factory=list)
    
    model_config = ConfigDict(use_enum_values=True)


class MarketSnapshot(BaseModel):
    """Point-in-time market data for a symbol."""
    symbol: str
    timestamp: datetime
    price: float
    volume: float
    bid: float
    ask: float
    previous_close: float
    open_price: float
    high: float
    low: float
    
    # Technical indicators (pre-computed)
    rsi: Optional[float] = None
    macd: Optional[float] = None
    macd_signal: Optional[float] = None
    ema_20: Optional[float] = None
    ema_50: Optional[float] = None
    sma_200: Optional[float] = None
    
    model_config = ConfigDict(use_enum_values=True)


class FundamentalData(BaseModel):
    """Fundamental metrics for a company."""
    symbol: str
    timestamp: datetime
    market_cap: Optional[float] = None
    market_cap_b: Optional[float] = None  # Market cap in billions
    sector: Optional[str] = None
    pe_ratio: Optional[float] = None
    pb_ratio: Optional[float] = None
    peg_ratio: Optional[float] = None
    ev_ebitda: Optional[float] = None
    debt_to_equity: Optional[float] = None
    current_ratio: Optional[float] = None
    revenue_growth: Optional[float] = None
    earnings_growth: Optional[float] = None
    profit_margin: Optional[float] = None
    roe: Optional[float] = None
    roic: Optional[float] = None
    fcf: Optional[float] = None  # Free cash flow
    dividend_yield: Optional[float] = None
    
    model_config = ConfigDict(use_enum_values=True)


class NewsEvent(BaseModel):
    """News event for a symbol."""
    symbol: str
    timestamp: datetime
    headline: str
    summary: Optional[str] = None
    source: str
    sentiment: Optional[float] = Field(default=None, ge=-1, le=1, description="Sentiment -1 to 1")
    relevance: Optional[float] = Field(default=None, ge=0, le=100)
    url: Optional[str] = None
    event_type: Optional[str] = None  # e.g., "EARNINGS", "ACQUISITION", "GUIDANCE"
    
    model_config = ConfigDict(use_enum_values=True)


class TradeDecision(BaseModel):
    """Final trade decision."""
    symbol: str
    signal: SignalType
    entry_price: float
    position_size: float  # absolute dollar amount or shares
    stop_loss: float
    take_profit: Optional[float] = None
    reason: str
    confidence: float = Field(ge=0, le=100)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    model_config = ConfigDict(use_enum_values=True)


class TradeExecution(BaseModel):
    """Executed trade record."""
    symbol: str
    signal_type: SignalType
    entry_price: float
    exit_price: Optional[float] = None
    position_size: float
    stop_loss: float
    take_profit: Optional[float] = None
    
    entry_time: datetime
    exit_time: Optional[datetime] = None
    
    pnl: Optional[float] = None
    pnl_pct: Optional[float] = None
    
    status: str = Field(default="OPEN")  # OPEN, CLOSED, STOPPED, EXITED
    paper_traded: bool = Field(default=True)
    
    model_config = ConfigDict(use_enum_values=True)


class PortfolioMetrics(BaseModel):
    """Portfolio-level performance metrics."""
    timestamp: datetime
    total_value: float
    cash: float
    positions_value: float
    
    unrealized_pnl: float
    realized_pnl: float
    total_pnl: float
    
    daily_return: float
    ytd_return: float
    
    sharpe_ratio: Optional[float] = None
    sortino_ratio: Optional[float] = None
    max_drawdown: Optional[float] = None
    volatility: Optional[float] = None
    
    num_open_positions: int = Field(default=0)
    concentration: Optional[float] = None  # Herfindahl concentration
    
    model_config = ConfigDict(use_enum_values=True)


class EvaluationMetrics(BaseModel):
    """Agent performance evaluation metrics."""
    agent_type: AgentType
    evaluation_period: str  # e.g., "2024-01-01 to 2024-01-31"
    
    # Signal quality
    buy_signals_generated: int = Field(default=0)
    sell_signals_generated: int = Field(default=0)
    hold_signals_generated: int = Field(default=0)
    
    buy_hit_rate: Optional[float] = None  # % of buys that went positive
    sell_accuracy: Optional[float] = None
    
    # Returns
    forward_1d_return: Optional[float] = None
    forward_5d_return: Optional[float] = None
    forward_20d_return: Optional[float] = None
    
    # Attribution
    information_coefficient: Optional[float] = None
    avg_holding_period_days: Optional[float] = None
    
    model_config = ConfigDict(use_enum_values=True)
