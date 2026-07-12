"""
Example integration test showing how to use the trading agents system.
"""

import asyncio
import pytest
from datetime import datetime

from src.core.orchestrator import TradingAgentOrchestrator
from src.core.state import TradingAgentState
from src.core.models import (
    MarketSnapshot, FundamentalData, NewsEvent,
    AgentSignal, SignalType, AgentType
)


@pytest.mark.asyncio
async def test_orchestrator_initialization():
    """Test that orchestrator initializes without errors."""
    orchestrator = TradingAgentOrchestrator()
    assert orchestrator is not None
    assert orchestrator.graph is not None


@pytest.mark.asyncio
async def test_agent_state():
    """Test that agent state works correctly."""
    state = TradingAgentState(
        symbol="AAPL",
        candidate_symbols=["AAPL", "MSFT"],
    )
    
    assert state.symbol == "AAPL"
    assert len(state.candidate_symbols) == 2
    
    # Test logging
    state.add_log("Test message")
    assert len(state.logs) == 1
    assert "Test message" in state.logs[0]
    
    # Test marking completion
    state.mark_completed("TECHNICAL")
    assert "TECHNICAL" in state.completed_agents
    
    # Test error tracking
    state.add_error("FUNDAMENTAL", "Test error")
    assert len(state.errors) == 1
    assert "FUNDAMENTAL" in state.failed_agents


@pytest.mark.asyncio
async def test_market_snapshot_creation():
    """Test creating a market snapshot."""
    snapshot = MarketSnapshot(
        symbol="AAPL",
        timestamp=datetime.utcnow(),
        price=150.0,
        volume=1_000_000,
        bid=149.99,
        ask=150.01,
        previous_close=149.50,
        open_price=149.75,
        high=151.0,
        low=149.25,
        rsi=65.5,
    )
    
    assert snapshot.symbol == "AAPL"
    assert snapshot.price == 150.0
    assert snapshot.rsi == 65.5


@pytest.mark.asyncio
async def test_agent_signal_creation():
    """Test creating an agent signal."""
    signal = AgentSignal(
        agent_type=AgentType.TECHNICAL,
        signal=SignalType.BUY,
        confidence=75,
        score=75,
        reasoning="Price above 200-day MA with positive momentum",
        factors=["Price above MA", "Positive RSI", "Volume confirmation"],
    )
    
    assert signal.agent_type == AgentType.TECHNICAL
    assert signal.signal == SignalType.BUY
    assert signal.confidence == 75
    assert len(signal.factors) == 3


@pytest.mark.asyncio
async def test_orchestrator_run():
    """Test running the orchestrator for a single symbol."""
    orchestrator = TradingAgentOrchestrator()
    
    # Run analysis for a test symbol
    result = await orchestrator.run(symbol="AAPL")
    
    assert isinstance(result, TradingAgentState)
    assert result.symbol == "AAPL"
    # Should have some logs
    assert len(result.logs) > 0


def test_models_serialization():
    """Test that Pydantic models serialize to JSON correctly."""
    signal = AgentSignal(
        agent_type=AgentType.FUNDAMENTAL,
        signal=SignalType.HOLD,
        confidence=50,
        score=50,
        reasoning="Fairly valued at current levels",
        factors=["P/E near historical average"],
    )
    
    # Should serialize without errors
    json_data = signal.model_dump_json()
    assert "FUNDAMENTAL" in json_data
    assert "HOLD" in json_data


if __name__ == "__main__":
    # Run a simple test
    asyncio.run(test_agent_state())
    print("✓ Agent state test passed")
    
    asyncio.run(test_market_snapshot_creation())
    print("✓ Market snapshot test passed")
    
    asyncio.run(test_agent_signal_creation())
    print("✓ Agent signal test passed")
    
    test_models_serialization()
    print("✓ Model serialization test passed")
    
    print("\n✓ All tests passed!")
