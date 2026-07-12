"""
Comprehensive evaluation framework for the trading system.
Tracks signal quality, portfolio metrics, and agent attribution.
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional

from ..core.models import EvaluationMetrics, AgentType

logger = logging.getLogger(__name__)


class EvaluationFramework:
    """
    Evaluates agent performance and system quality.
    
    Key metrics:
    1. Signal Quality: precision, hit rate, forward returns
    2. Portfolio Quality: CAGR, Sharpe, Sortino, max drawdown
    3. Agent Attribution: contribution of each agent to returns
    4. Execution Quality: slippage, spread, fill rates
    """
    
    def __init__(self, lookback_days: int = 20):
        self.lookback_days = lookback_days
    
    def compute_signal_metrics(
        self,
        trades: List[Dict],
        agent_type: AgentType,
    ) -> EvaluationMetrics:
        """
        Compute signal quality metrics for an agent.
        
        Args:
            trades: List of executed trades
            agent_type: The agent to evaluate
            
        Returns:
            EvaluationMetrics with signal-level stats
        """
        # Filter trades by agent
        agent_trades = [t for t in trades if t.get("agent") == agent_type]
        
        if not agent_trades:
            logger.warning(f"No trades found for {agent_type}")
            return EvaluationMetrics(
                agent_type=agent_type,
                evaluation_period=f"{self.lookback_days}d",
            )
        
        buy_signals = [t for t in agent_trades if t["signal"] == "BUY"]
        sell_signals = [t for t in agent_trades if t["signal"] == "SELL"]
        
        # Compute hit rate: % of BUY signals where forward return > 0
        buy_hit_rate = None
        if buy_signals:
            hits = sum(1 for t in buy_signals if t.get("pnl", 0) > 0)
            buy_hit_rate = hits / len(buy_signals)
        
        # Compute forward returns
        forward_1d_return = self._compute_forward_return(agent_trades, 1)
        forward_5d_return = self._compute_forward_return(agent_trades, 5)
        forward_20d_return = self._compute_forward_return(agent_trades, 20)
        
        # Information coefficient (correlation of signal score and realized return)
        ic = self._compute_information_coefficient(agent_trades)
        
        return EvaluationMetrics(
            agent_type=agent_type,
            evaluation_period=f"{self.lookback_days}d",
            buy_signals_generated=len(buy_signals),
            sell_signals_generated=len(sell_signals),
            buy_hit_rate=buy_hit_rate,
            forward_1d_return=forward_1d_return,
            forward_5d_return=forward_5d_return,
            forward_20d_return=forward_20d_return,
            information_coefficient=ic,
        )
    
    def compute_portfolio_metrics(self, snapshots: List[Dict]) -> Dict:
        """
        Compute portfolio-level performance metrics.
        
        Args:
            snapshots: List of portfolio state snapshots over time
            
        Returns:
            Dict with CAGR, Sharpe, Sortino, max drawdown, etc.
        """
        if not snapshots:
            return {}
        
        # Sort by timestamp
        snapshots = sorted(snapshots, key=lambda x: x["timestamp"])
        
        # Compute returns
        returns = []
        for i in range(1, len(snapshots)):
            prev_value = snapshots[i-1]["total_value"]
            curr_value = snapshots[i]["total_value"]
            ret = (curr_value - prev_value) / prev_value if prev_value > 0 else 0
            returns.append(ret)
        
        # CAGR
        total_return = (snapshots[-1]["total_value"] / snapshots[0]["total_value"]) - 1
        days = (snapshots[-1]["timestamp"] - snapshots[0]["timestamp"]).days
        years = days / 365.0
        cagr = ((1 + total_return) ** (1 / years) - 1) if years > 0 else 0
        
        # Sharpe ratio
        import numpy as np
        returns_array = np.array(returns)
        sharpe = (np.mean(returns_array) / np.std(returns_array)) * np.sqrt(252) if np.std(returns_array) > 0 else 0
        
        # Max drawdown
        cumulative = np.cumprod(1 + returns_array)
        running_max = np.maximum.accumulate(cumulative)
        drawdown = (cumulative - running_max) / running_max
        max_drawdown = np.min(drawdown) if len(drawdown) > 0 else 0
        
        return {
            "total_return": total_return,
            "cagr": cagr,
            "sharpe_ratio": sharpe,
            "max_drawdown": max_drawdown,
            "volatility": np.std(returns_array),
            "avg_daily_return": np.mean(returns_array),
        }
    
    def compute_agent_attribution(self, trades: List[Dict]) -> Dict[AgentType, float]:
        """
        Ablation study: what happens when you remove each agent?
        
        Args:
            trades: List of trades with agent attribution
            
        Returns:
            Dict mapping agent type to its contribution to returns
        """
        # For each trade, compute its contribution to total P&L
        # Then attribute to the agent that generated the signal
        
        total_pnl = sum(t.get("pnl", 0) for t in trades)
        
        attribution = {}
        for agent_type in AgentType:
            agent_trades = [t for t in trades if t.get("agent") == agent_type]
            agent_pnl = sum(t.get("pnl", 0) for t in agent_trades)
            
            attribution[agent_type] = (
                agent_pnl / total_pnl if total_pnl != 0 else 0
            )
        
        return attribution
    
    def _compute_forward_return(self, trades: List[Dict], days: int) -> Optional[float]:
        """Compute average forward return N days after signal."""
        valid_trades = [t for t in trades if "forward_return_" + str(days) + "d" in t]
        if not valid_trades:
            return None
        return sum(t[f"forward_return_{days}d"] for t in valid_trades) / len(valid_trades)
    
    def _compute_information_coefficient(self, trades: List[Dict]) -> Optional[float]:
        """Compute correlation between signal score and realized return."""
        if len(trades) < 3:
            return None
        
        scores = [t.get("score", 0) for t in trades]
        returns = [t.get("return_pct", 0) for t in trades]
        
        import numpy as np
        return float(np.corrcoef(scores, returns)[0, 1]) if len(scores) > 1 else None
