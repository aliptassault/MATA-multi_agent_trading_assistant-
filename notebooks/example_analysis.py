"""
Example notebook showing trading agents analysis workflow.
This is a template for Jupyter notebooks analyzing agent outputs.
"""

# %% [markdown]
# # Trading Agents Analysis
# 
# This notebook demonstrates how to use the trading agents system
# to analyze stocks and generate trading signals.

# %% 
# Import required libraries
import asyncio
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

from src.core.orchestrator import TradingAgentOrchestrator
from src.data.market_data import MarketDataService
from config.universe import get_universe

# %%
# Initialize services
orchestrator = TradingAgentOrchestrator()
market_data = MarketDataService()

# %%
# Get universe of stocks to analyze
symbols = get_universe("tech_mega_cap")
print(f"Analyzing universe: {symbols}")

# %%
# [markdown]
# ## Single Symbol Analysis
# 
# Analyze a single stock across all agents

# %%
# Analyze AAPL
symbol = "AAPL"
print(f"\nAnalyzing {symbol}...")

async def analyze_stock(symbol):
    result = await orchestrator.run(symbol=symbol)
    return result

# Run analysis
result = asyncio.run(analyze_stock("AAPL"))

# %%
# Display results
print(f"\nAnalysis Timestamp: {result.scan_timestamp}")
print(f"Symbol: {result.symbol}")
print(f"\nCompleted Agents:")
for agent, completed in result.get_completion_status().items():
    status = "✓" if completed else "✗"
    print(f"  {status} {agent}")

if result.errors:
    print(f"\nErrors:")
    for error in result.errors:
        print(f"  - {error['agent']}: {error['error']}")

print(f"\nLogs (last 5):")
for log in result.logs[-5:]:
    print(f"  {log}")

# %%
# [markdown]
# ## Market Snapshot
# 
# Show current market data for the symbol

# %%
async def get_market_data(symbol):
    snapshot = await market_data.get_market_snapshot(symbol)
    return snapshot

snapshot = asyncio.run(get_market_data("AAPL"))

if snapshot:
    print(f"\nMarket Snapshot for {snapshot.symbol}:")
    print(f"  Price: ${snapshot.price:.2f}")
    print(f"  Bid/Ask: ${snapshot.bid:.2f} / ${snapshot.ask:.2f}")
    print(f"  Volume: {snapshot.volume:,.0f}")
    print(f"  Open: ${snapshot.open_price:.2f}")
    print(f"  High: ${snapshot.high:.2f}")
    print(f"  Low: ${snapshot.low:.2f}")
    
    if snapshot.rsi:
        print(f"  RSI(14): {snapshot.rsi:.1f}")
    if snapshot.ema_20:
        print(f"  EMA(20): ${snapshot.ema_20:.2f}")

# %%
# [markdown]
# ## Portfolio Analysis
# 
# Analyze multiple stocks and create ranked list

# %%
async def analyze_universe(symbols):
    results = []
    for symbol in symbols[:5]:  # Analyze first 5
        print(f"Analyzing {symbol}...", end=" ")
        try:
            result = await orchestrator.run(symbol=symbol)
            print("✓")
            results.append(result)
        except Exception as e:
            print(f"✗ ({e})")
    return results

results = asyncio.run(analyze_universe(symbols))

# %%
# Create summary DataFrame
summary_data = []
for result in results:
    if result.aggregated_signal:
        summary_data.append({
            "Symbol": result.symbol,
            "Signal": result.aggregated_signal.composite_signal,
            "Score": result.aggregated_signal.composite_score,
            "Confidence": result.aggregated_signal.composite_confidence,
        })

df = pd.DataFrame(summary_data)
df = df.sort_values("Score", ascending=False)

print("\nSignal Summary:")
print(df.to_string(index=False))

# %%
# [markdown]
# ## Visualization
# 
# Plot signal scores across analyzed stocks

# %%
if not df.empty:
    plt.figure(figsize=(10, 6))
    plt.bar(df["Symbol"], df["Score"], color=["green" if s == "BUY" else "red" if s == "SELL" else "gray" 
                                                 for s in df["Signal"]])
    plt.xlabel("Symbol")
    plt.ylabel("Composite Score")
    plt.title("Trading Agents - Composite Signal Scores")
    plt.ylim(0, 100)
    plt.axhline(y=65, color="green", linestyle="--", alpha=0.5, label="Buy Threshold")
    plt.axhline(y=35, color="red", linestyle="--", alpha=0.5, label="Sell Threshold")
    plt.legend()
    plt.tight_layout()
    plt.show()

# %%
# [markdown]
# ## Export Results
# 
# Save analysis results to CSV

# %%
output_file = f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
df.to_csv(output_file, index=False)
print(f"\nResults saved to {output_file}")
