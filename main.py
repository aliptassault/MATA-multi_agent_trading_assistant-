"""
Main entry point for the trading agents system.
Runs the market scan and analysis pipeline.
"""

import asyncio
import logging
from datetime import datetime

from src.core.orchestrator import TradingAgentOrchestrator
from src.core.config import get_settings
from config.universe import get_universe

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


async def main():
    """Main entry point."""
    logger.info("=" * 80)
    logger.info("Trading Agents System - Starting")
    logger.info("=" * 80)
    
    settings = get_settings()
    orchestrator = TradingAgentOrchestrator()
    
    # Get symbols to analyze
    # symbols = get_universe("tech_mega_cap")
    symbols = ["META"]
    logger.info(f"Analyzing universe: {symbols}")
    
    results = []
    
    # Analyze each symbol
    for symbol in symbols[:3]:  # Start with first 3
        logger.info(f"\n{'='*60}")
        logger.info(f"Analyzing: {symbol}")
        logger.info(f"{'='*60}")
        
        try:
            result = await orchestrator.run(symbol=symbol)
            
            logger.info(f"Completed Agents: {result.completed_agents}")
            logger.info(f"Failed Agents: {result.failed_agents}")
            logger.info(f"Aggregated Signal: {result.aggregated_signal}")
            logger.info(f"Trade Decision: {result.trade_decision}")
            
            results.append({
                "symbol": symbol,
                "status": "completed",
                "aggregated_signal": result.aggregated_signal,
                "trade_decision": result.trade_decision,
            })
        except Exception as e:
            logger.error(f"Error analyzing {symbol}: {e}")
            results.append({
                "symbol": symbol,
                "status": "failed",
                "error": str(e),
            })
    
    # Summary
    logger.info(f"\n{'='*80}")
    logger.info("Summary")
    logger.info(f"{'='*80}")
    
    completed = sum(1 for r in results if r["status"] == "completed")
    logger.info(f"Completed: {completed}/{len(results)}")
    
    for result in results:
        if result["status"] == "completed":
            logger.info(f"{result['symbol']}: {result.get('aggregated_signal', 'No signal')}")
    
    logger.info("\n✓ Trading agents scan complete")


if __name__ == "__main__":
    asyncio.run(main())
