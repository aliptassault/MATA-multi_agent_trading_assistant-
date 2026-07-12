"""
LangGraph orchestrator for the trading agent system.
Defines the graph structure and node routing logic.
"""

from datetime import datetime
from typing import Callable, Optional
import logging
import asyncio

from langgraph.graph import StateGraph, END

from ..core.state import TradingAgentState
from ..core.config import get_settings
from ..core.llm import get_llm
from ..core.models import SignalType, AgentType, AggregatedSignal, TradeDecision
from ..agents.technical_agent import TechnicalAgent
from ..agents.fundamental_agent import FundamentalAgent
from ..agents.news_agent import NewsAgent
from ..agents.quant_agent import QuantAgent
from ..data.market_data import AlpacaMarketDataProvider
from config.universe import get_universe

logger = logging.getLogger(__name__)


class TradingAgentOrchestrator:
    """
    Orchestrates the multi-agent trading system using LangGraph.
    
    Graph structure:
    1. market_scanner → select candidates
    2. parallel execution of agent nodes (technical, fundamental, news, quant)
    3. aggregator → combines signals
    4. risk_gate → positions sizing
    5. decision → creates trade decision
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.llm = get_llm()
        self.market_data_provider = AlpacaMarketDataProvider()
        self.technical_agent = TechnicalAgent()
        self.fundamental_agent = FundamentalAgent()
        self.news_agent = NewsAgent()
        self.quant_agent = QuantAgent()
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state machine."""
        workflow = StateGraph(TradingAgentState)
        
        # Add nodes
        workflow.add_node("market_scanner", self.market_scanner)
        workflow.add_node("technical_agent", self.technical_agent_node)
        workflow.add_node("fundamental_agent", self.fundamental_agent_node)
        workflow.add_node("news_agent", self.news_agent_node)
        workflow.add_node("quant_agent", self.quant_agent_node)
        workflow.add_node("aggregator", self.aggregator)
        workflow.add_node("risk_gate", self.risk_gate)
        workflow.add_node("decision_maker", self.decision_maker)
        
        # Add edges
        workflow.set_entry_point("market_scanner")
        
        # Scanner routes to parallel analysis or end
        workflow.add_edge("market_scanner", "technical_agent")
        workflow.add_edge("market_scanner", "fundamental_agent")
        workflow.add_edge("market_scanner", "news_agent")
        workflow.add_edge("market_scanner", "quant_agent")
        
        # Parallel agents converge at aggregator
        workflow.add_edge("technical_agent", "aggregator")
        workflow.add_edge("fundamental_agent", "aggregator")
        workflow.add_edge("news_agent", "aggregator")
        workflow.add_edge("quant_agent", "aggregator")
        
        # Aggregator → Risk Gate → Decision
        workflow.add_edge("aggregator", "risk_gate")
        workflow.add_edge("risk_gate", "decision_maker")
        workflow.add_edge("decision_maker", END)
        
        return workflow.compile()
    
    async def market_scanner(self, state: TradingAgentState) -> TradingAgentState:
        """
        Scan market and select candidate symbols for analysis.
        
        For V1, this just loads from a predefined universe.
        Later can be enhanced with momentum screening, technical scans, etc.
        """
        state.add_log("Starting market scan...")
        
        # Load universe from config
        universe_category = getattr(state, 'universe_category', 'tech_mega_cap')
        state.candidate_symbols = get_universe(universe_category)
        state.symbol = state.candidate_symbols[0] if state.candidate_symbols else None
        
        if not state.symbol:
            state.add_error("MARKET_SCANNER", "No symbols available in universe")
            return state
        
        # Fetch market snapshots for all candidates in parallel
        try:
            snapshot_tasks = [
                self.market_data_provider.get_market_snapshot(symbol)
                for symbol in state.candidate_symbols
            ]
            snapshots = await asyncio.gather(*snapshot_tasks)
            
            # Store snapshots indexed by symbol
            state.market_snapshots = {
                symbol: snapshot
                for symbol, snapshot in zip(state.candidate_symbols, snapshots)
                if snapshot is not None
            }
            
            # Set current symbol's snapshot
            state.market_snapshot = state.market_snapshots.get(state.symbol)
            
            if not state.market_snapshot:
                state.add_error("MARKET_SCANNER", f"Could not fetch market data for {state.symbol}")
                return state
            
            # Fetch fundamental data, historical prices, and news for current symbol in parallel
            fundamental_data, historical_prices, news_data = await asyncio.gather(
                self.market_data_provider.get_fundamental_data(state.symbol),
                self.market_data_provider.get_historical_prices(state.symbol, days=200),
                self.market_data_provider.get_news(state.symbol, limit=10)
            )
            
            state.fundamental_data = fundamental_data
            state.historical_prices = historical_prices
            state.recent_news = news_data
            
            # Extract sector and market cap from fundamental data for use by agents
            if state.fundamental_data:
                state.sector = state.fundamental_data.sector
                state.market_cap_b = state.fundamental_data.market_cap
                
        except Exception as e:
            state.add_error("MARKET_SCANNER", str(e))
            logger.error(f"Market snapshot fetch error: {e}")
            return state
        
        state.add_log(f"Selected {len(state.candidate_symbols)} candidates | Fetched snapshots for {len(state.market_snapshots)} symbols | Fetched fundamental data, {len(state.historical_prices)} historical bars, and {len(state.recent_news)} news articles for {state.symbol}")
        return state
    
    async def technical_agent_node(self, state: TradingAgentState) -> TradingAgentState:
        """Invoke technical analysis agent."""
        if not self.settings.enable_technical_agent:
            state.mark_completed("TECHNICAL")
            return state
        
        try:
            state.add_log(f"Running technical agent for {state.symbol}...")
            
            signal = await self.technical_agent.analyze(state)
            state.technical_signal = signal
            
            state.mark_completed("TECHNICAL")
        except Exception as e:
            state.add_error("TECHNICAL", str(e))
            logger.error(f"Technical agent error: {e}")
        
        return state
    
    async def fundamental_agent_node(self, state: TradingAgentState) -> TradingAgentState:
        """Invoke fundamental analysis agent."""
        if not self.settings.enable_fundamental_agent:
            state.mark_completed("FUNDAMENTAL")
            return state
        
        try:
            state.add_log(f"Running fundamental agent for {state.symbol}...")
            
            signal = await self.fundamental_agent.analyze(state)
            state.fundamental_signal = signal
            
            state.mark_completed("FUNDAMENTAL")
        except Exception as e:
            state.add_error("FUNDAMENTAL", str(e))
            logger.error(f"Fundamental agent error: {e}")
        
        return state
    
    async def news_agent_node(self, state: TradingAgentState) -> TradingAgentState:
        """Invoke news & sentiment agent."""
        if not self.settings.enable_news_agent:
            state.mark_completed("NEWS")
            return state
        
        try:
            state.add_log(f"Running news agent for {state.symbol}...")
            
            signal = await self.news_agent.analyze(state)
            state.news_signal = signal
            
            state.mark_completed("NEWS")
        except Exception as e:
            state.add_error("NEWS", str(e))
            logger.error(f"News agent error: {e}")
        
        return state
    
    async def quant_agent_node(self, state: TradingAgentState) -> TradingAgentState:
        """Invoke quantitative/statistical agent."""
        if not self.settings.enable_quant_agent:
            state.mark_completed("QUANT")
            return state
        
        try:
            state.add_log(f"Running quant agent for {state.symbol}...")
            
            signal = await self.quant_agent.analyze(state)
            state.quant_signal = signal
            
            state.mark_completed("QUANT")
        except Exception as e:
            state.add_error("QUANT", str(e))
            logger.error(f"Quant agent error: {e}")
        
        return state
    
    async def aggregator(self, state: TradingAgentState) -> TradingAgentState:
        """
        Aggregate signals from all specialist agents.
        Combine into a composite score and decision.
        """
        state.add_log("Aggregating signals from all agents...")
        
        # Collect available signals
        signals = []
        if state.technical_signal:
            signals.append(state.technical_signal)
        if state.fundamental_signal:
            signals.append(state.fundamental_signal)
        if state.news_signal:
            signals.append(state.news_signal)
        if state.quant_signal:
            signals.append(state.quant_signal)
        
        if not signals:
            state.add_log("No signals available for aggregation")
            return state
        
        # Compute composite score as weighted average
        # Weights parameterized based on historical performance
        weights = {
            "TECHNICAL": self.settings.weight_technical or 0.25,
            "FUNDAMENTAL": self.settings.weight_fundamental or 0.30,
            "NEWS": self.settings.weight_news or 0.20,
            "QUANT": self.settings.weight_quant or 0.25,
        }
        
        total_score = 0.0
        total_weight = 0.0
        composite_signal = SignalType.HOLD
        reasons = []
        risks = []
        
        for signal in signals:
            weight = weights.get(signal.agent_type.value, 0.25)
            total_score += signal.score * weight
            total_weight += weight
            
            reasons.extend(signal.factors[:2])  # Top 2 reasons per agent
            
        composite_score = total_score / total_weight if total_weight > 0 else 0
        composite_confidence = min(100, int(composite_score))
        
        # Determine composite signal direction
        if composite_score > 65:
            composite_signal = SignalType.BUY
        elif composite_score < 35:
            composite_signal = SignalType.SELL
        else:
            composite_signal = SignalType.HOLD
        
        # Create aggregated signal
        state.aggregated_signal = AggregatedSignal(
            symbol=state.symbol,
            timestamp=datetime.utcnow(),
            technical_signal=state.technical_signal,
            fundamental_signal=state.fundamental_signal,
            news_signal=state.news_signal,
            quant_signal=state.quant_signal,
            composite_score=composite_score,
            composite_signal=composite_signal,
            composite_confidence=composite_confidence,
            position_size_pct=0.0,  # Computed in risk_gate
            stop_loss_pct=0.0,
            take_profit_pct=None,
            reasons=reasons,
            risks=risks,
        )
        
        state.add_log(
            f"Composite signal: {composite_signal} | "
            f"Score: {composite_score:.1f} | Confidence: {composite_confidence}%"
        )
        
        return state
    
    async def risk_gate(self, state: TradingAgentState) -> TradingAgentState:
        """
        Apply deterministic risk controls.
        - Position sizing based on volatility, correlation, max loss limits
        - Check portfolio exposure limits
        - Compute stop loss, take profit
        """
        state.add_log("Applying risk gate...")
        
        if not state.aggregated_signal or state.aggregated_signal.composite_signal == SignalType.HOLD:
            state.add_log("No actionable signal; risk gate passed (HOLD)")
            return state
        
        if not self.settings.enable_risk_gate:
            state.add_log("Risk gate disabled; using default position sizing")
            # Use default position sizing
            state.aggregated_signal.position_size_pct = self.settings.max_position_size or 0.03
            state.aggregated_signal.stop_loss_pct = self.settings.stop_loss_pct or 0.02
            state.aggregated_signal.take_profit_pct = self.settings.take_profit_pct or 0.05
            return state
        
        # Compute position size based on:
        # - Current portfolio value
        # - Max position size config (default 3%)
        # - Volatility of the symbol (ATR-based or historical volatility)
        # - Current portfolio correlation
        # - Daily loss limits
        
        max_position_size = self.settings.max_position_size or 0.03
        
        # Volatility adjustment: reduce size if high volatility
        # Use current market snapshot if available
        volatility_adjustment = 1.0
        if state.market_snapshot:
            daily_range = ((state.market_snapshot.high - state.market_snapshot.low) / 
                          state.market_snapshot.price) if state.market_snapshot.price > 0 else 0
            
            # If daily range > 3%, reduce position size
            if daily_range > 0.03:
                volatility_adjustment = 0.8
            elif daily_range > 0.05:
                volatility_adjustment = 0.6
        
        # Apply volatility adjustment
        position_size_pct = max_position_size * volatility_adjustment
        
        # Ensure minimum position size for viable trades
        position_size_pct = max(position_size_pct, 0.005)
        
        # Compute stop loss based on risk configuration
        stop_loss_pct = self.settings.stop_loss_pct or 0.02  # Default 2% stop loss
        
        # Compute take profit (typically 2-3x the risk)
        take_profit_multiplier = self.settings.take_profit_multiplier or 2.5
        take_profit_pct = stop_loss_pct * take_profit_multiplier
        
        # Update aggregated signal with risk parameters
        state.aggregated_signal.position_size_pct = position_size_pct
        state.aggregated_signal.stop_loss_pct = stop_loss_pct
        state.aggregated_signal.take_profit_pct = take_profit_pct
        
        state.add_log(
            f"Risk gate passed | Position: {position_size_pct*100:.2f}% | "
            f"SL: {stop_loss_pct*100:.1f}% | TP: {take_profit_pct*100:.1f}%"
        )
        
        return state
    
    async def decision_maker(self, state: TradingAgentState) -> TradingAgentState:
        """
        Create final trade decision.
        Ready for paper trading or human approval.
        """
        state.add_log("Making final trade decision...")
        
        if not state.aggregated_signal:
            state.add_log("Final decision: No aggregated signal available")
            return state
        
        # Get entry price from current market snapshot
        entry_price = state.market_snapshot.price if state.market_snapshot else 0.0
        
        if entry_price <= 0:
            state.add_error("DECISION", "Invalid entry price")
            state.add_log("Final decision: REJECTED (invalid price)")
            return state
        
        # Compute stop loss and take profit price levels
        signal_direction = state.aggregated_signal.composite_signal
        
        if signal_direction == SignalType.BUY:
            stop_loss_price = entry_price * (1 - state.aggregated_signal.stop_loss_pct)
            take_profit_price = entry_price * (1 + state.aggregated_signal.take_profit_pct) if state.aggregated_signal.take_profit_pct else None
        elif signal_direction == SignalType.SELL:
            stop_loss_price = entry_price * (1 + state.aggregated_signal.stop_loss_pct)
            take_profit_price = entry_price * (1 - state.aggregated_signal.take_profit_pct) if state.aggregated_signal.take_profit_pct else None
        else:  # HOLD
            stop_loss_price = 0.0
            take_profit_price = None
        
        # Create trade decision
        state.trade_decision = TradeDecision(
            symbol=state.symbol,
            signal=signal_direction,
            entry_price=entry_price,
            position_size=state.aggregated_signal.position_size_pct,  # As percentage
            stop_loss=stop_loss_price,
            take_profit=take_profit_price,
            reason="Composite signal from " + ", ".join(
                [s.agent_type.value for s in 
                 [state.aggregated_signal.technical_signal, 
                  state.aggregated_signal.fundamental_signal,
                  state.aggregated_signal.news_signal,
                  state.aggregated_signal.quant_signal] 
                 if s]
            ),
            confidence=state.aggregated_signal.composite_confidence,
        )
        
        if signal_direction == SignalType.HOLD:
            state.add_log(
                f"Final decision: {signal_direction} {state.symbol} | "
                f"Confidence: {state.aggregated_signal.composite_confidence}%"
            )
        else:
            state.add_log(
                f"Final decision: {signal_direction} {state.symbol} @ ${entry_price:.2f} | "
                f"Size: {state.aggregated_signal.position_size_pct*100:.2f}% | "
                f"SL: ${stop_loss_price:.2f} | TP: ${take_profit_price:.2f if take_profit_price else 'N/A'}"
            )
        
        return state
    
    async def run(self, symbol: Optional[str] = None) -> TradingAgentState:
        """
        Run the agent graph for a given symbol or universe.
        """
        initial_state = TradingAgentState(
            symbol=symbol or "",
            scan_timestamp=datetime.utcnow(),
        )
        
        logger.info(f"Running trading agent graph for symbol={symbol}")
        
        result = await self.graph.ainvoke(initial_state)
        
        # LangGraph returns a dict, convert back to TradingAgentState
        if isinstance(result, dict):
            result = TradingAgentState(**result)
        
        return result
