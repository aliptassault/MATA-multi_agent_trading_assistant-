"""
FastAPI application and endpoints for the trading agents system.
"""

import logging
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from ..core.config import get_settings
from ..core.orchestrator import TradingAgentOrchestrator
from ..core.state import TradingAgentState

logger = logging.getLogger(__name__)


# ============================================================================
# Request/Response Models
# ============================================================================

class ScanRequest(BaseModel):
    """Request to scan market and generate trade signals."""
    symbols: list[str] | None = None
    strategy: str = "daily_swing"
    max_results: int = 10


class ScanResponse(BaseModel):
    """Response from market scan."""
    timestamp: datetime
    candidates_analyzed: int
    buy_signals: int
    sell_signals: int
    hold_signals: int
    errors: list[str]
    top_candidates: list[dict]


class SignalRequest(BaseModel):
    """Request to analyze a specific symbol."""
    symbol: str
    include_paper_trade: bool = False


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: datetime
    version: str = "0.1.0"


# ============================================================================
# Application Lifecycle
# ============================================================================

settings = get_settings()
orchestrator = TradingAgentOrchestrator()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown."""
    logger.info("Trading Agents service starting...")
    
    # Startup
    yield
    
    # Shutdown
    logger.info("Trading Agents service shutting down...")


# ============================================================================
# FastAPI App
# ============================================================================

app = FastAPI(
    title="Trading Agents",
    description="Multi-agent research-and-trading system",
    version="0.1.0",
    lifespan=lifespan,
)


# ============================================================================
# Health & Status
# ============================================================================

@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow(),
    )


@app.get("/status")
async def status():
    """Get system status."""
    return {
        "status": "running",
        "timestamp": datetime.utcnow().isoformat(),
        "config": {
            "paper_trading_enabled": settings.paper_trading_enabled,
            "agents_enabled": {
                "technical": settings.enable_technical_agent,
                "fundamental": settings.enable_fundamental_agent,
                "news": settings.enable_news_agent,
                "quant": settings.enable_quant_agent,
            },
        },
    }


# ============================================================================
# Trading Endpoints
# ============================================================================

@app.post("/scan", response_model=ScanResponse)
async def scan_market(request: ScanRequest, background_tasks: BackgroundTasks):
    """
    Scan market for trading opportunities.
    
    Runs all agents on candidate symbols and returns ranked results.
    """
    try:
        logger.info(f"Received scan request for {len(request.symbols or [])} symbols")
        
        # Use provided symbols or load from universe
        if not request.symbols:
            from ..config.universe import UNIVERSE
            symbols = UNIVERSE
        else:
            symbols = request.symbols
        
        if not symbols:
            raise HTTPException(status_code=400, detail="No symbols provided and universe is empty")
        
        # Initialize orchestrator
        orchestrator = TradingAgentOrchestrator()
        
        # Analyze each symbol
        results = []
        buy_signals = 0
        sell_signals = 0
        hold_signals = 0
        errors = []
        
        logger.info(f"Scanning {len(symbols)} symbols...")
        
        for symbol in symbols[:request.max_results]:
            try:
                logger.info(f"Analyzing {symbol}...")
                
                # Run orchestrator for this symbol
                state = await orchestrator.run(symbol=symbol)
                
                # Extract aggregated signal if available
                if state.aggregated_signal:
                    signal_type = state.aggregated_signal.composite_signal.value
                    
                    result = {
                        "symbol": symbol,
                        "signal": signal_type,
                        "score": state.aggregated_signal.composite_score,
                        "confidence": state.aggregated_signal.composite_confidence,
                        "reasons": state.aggregated_signal.reasons,
                        "position_size": state.aggregated_signal.position_size_pct,
                    }
                    results.append(result)
                    
                    # Count signals
                    if signal_type == "BUY":
                        buy_signals += 1
                    elif signal_type == "SELL":
                        sell_signals += 1
                    else:
                        hold_signals += 1
                    
                    logger.info(f"Analysis complete for {symbol}: {signal_type} ({state.aggregated_signal.composite_score})")
                else:
                    logger.warning(f"No aggregated signal for {symbol}")
                    hold_signals += 1
                
            except Exception as e:
                logger.error(f"Error analyzing {symbol}: {e}")
                errors.append(f"{symbol}: {str(e)}")
                hold_signals += 1
        
        # Sort by score
        results.sort(key=lambda x: x["score"], reverse=True)
        
        logger.info(f"Scan complete: {buy_signals} BUY, {sell_signals} SELL, {hold_signals} HOLD")
        
        return ScanResponse(
            timestamp=datetime.utcnow(),
            candidates_analyzed=len(symbols),
            buy_signals=buy_signals,
            sell_signals=sell_signals,
            hold_signals=hold_signals,
            errors=errors,
            top_candidates=results,
        )
    except Exception as e:
        logger.error(f"Scan error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/analyze/{symbol}")
async def analyze_symbol(symbol: str, include_paper_trade: bool = False):
    """
    Analyze a single symbol across all agents.
    
    Returns detailed signals from each specialist agent.
    """
    try:
        logger.info(f"Analyzing symbol: {symbol}")
        
        # Run the orchestrator for this symbol
        result: TradingAgentState = await orchestrator.run(symbol=symbol)
        
        return {
            "symbol": symbol,
            "timestamp": result.scan_timestamp.isoformat(),
            "technical_signal": result.technical_signal.model_dump() if result.technical_signal else None,
            "fundamental_signal": result.fundamental_signal.model_dump() if result.fundamental_signal else None,
            "news_signal": result.news_signal.model_dump() if result.news_signal else None,
            "quant_signal": result.quant_signal.model_dump() if result.quant_signal else None,
            "aggregated_signal": result.aggregated_signal.model_dump() if result.aggregated_signal else None,
            "trade_decision": result.trade_decision.model_dump() if result.trade_decision else None,
            "errors": result.errors,
            "logs": result.logs[-10:],  # Last 10 logs
        }
    except Exception as e:
        logger.error(f"Analysis error for {symbol}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/trades")
async def get_trades(status: str | None = None, limit: int = 100):
    """
    Retrieve trade history.
    
    TODO: Integrate with database for persistent storage.
    """
    return {
        "trades": [],
        "total": 0,
        "limit": limit,
        "note": "Database integration pending",
    }


@app.post("/paper-trade/{symbol}")
async def paper_trade(symbol: str):
    """
    Execute a paper trade for testing and validation.
    """
    try:
        logger.info(f"Paper trading {symbol}")
        
        # TODO: Implement paper trading execution
        return {
            "symbol": symbol,
            "status": "not_implemented",
            "message": "Paper trading execution pending",
        }
    except Exception as e:
        logger.error(f"Paper trade error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Evaluation & Reporting
# ============================================================================

@app.get("/evaluation/{agent_type}")
async def get_agent_evaluation(agent_type: str, days: int = 20):
    """
    Get performance evaluation metrics for an agent.
    
    Returns signal accuracy, hit rates, and contribution to returns.
    """
    return {
        "agent": agent_type,
        "evaluation_period_days": days,
        "metrics": {
            "signals_generated": 0,
            "hit_rate": 0.0,
            "information_coefficient": 0.0,
            "avg_return": 0.0,
        },
        "note": "Evaluation framework pending",
    }


@app.get("/portfolio/metrics")
async def get_portfolio_metrics():
    """
    Get current portfolio performance metrics.
    """
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "total_value": 0.0,
        "cash": 0.0,
        "positions_value": 0.0,
        "daily_return": 0.0,
        "ytd_return": 0.0,
        "sharpe_ratio": None,
        "max_drawdown": None,
        "note": "Portfolio tracking pending",
    }


# ============================================================================
# Error Handling
# ============================================================================

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level=settings.log_level.lower(),
    )
