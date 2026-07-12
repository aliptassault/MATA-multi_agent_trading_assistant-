# System Architecture

## High-Level Flow

```
User Request
     ↓
Market Scanner
     ├─ Select candidate symbols
     ├─ Fetch market data
     └─ Load fundamentals, news
          ↓
     Parallel Agent Nodes (LangGraph)
     ├─ Technical Analysis Agent
     │  └─ Analyzes price action, momentum, trends
     ├─ Fundamental Analysis Agent
     │  └─ Evaluates valuation, growth, profitability
     ├─ News & Sentiment Agent
     │  └─ Processes headlines, events, sentiment
     └─ Quantitative Analysis Agent
        └─ Statistical models, factor analysis
          ↓
     Signal Aggregation
     ├─ Collect signals from all agents
     ├─ Weighted average (configurable)
     └─ Output: Composite BUY/HOLD/SELL + Confidence
          ↓
     Deterministic Risk Gate
     ├─ Position sizing (volatility-adjusted)
     ├─ Portfolio concentration limits
     ├─ Daily loss limits
     └─ Compute stop loss, take profit
          ↓
     Decision Maker
     ├─ Create trade decision
     ├─ Record reasoning
     └─ Ready for paper trading or human approval
          ↓
     Paper Trading / Execution
     └─ Test on simulated fills
          ↓
     Evaluation
     ├─ Track signal accuracy
     ├─ Measure portfolio returns
     └─ Attribute to each agent
```

## Component Details

### LangGraph State Machine

The core of the system is a LangGraph `StateGraph` that maintains shared state across agent nodes:

```python
TradingAgentState
├─ market_snapshot: Current OHLCV data
├─ fundamental_data: Valuation, growth metrics
├─ recent_news: News events with sentiment
├─ historical_prices: Time series for technical analysis
├─ technical_signal: Signal from technical agent
├─ fundamental_signal: Signal from fundamental agent
├─ news_signal: Signal from news agent
├─ quant_signal: Signal from quant agent
├─ aggregated_signal: Combined signal
├─ trade_decision: Final trade (if signal passed risk gate)
└─ logs, errors: Execution metadata
```

### Agent Nodes

Each agent node:
1. Receives state
2. Extracts relevant data (prices, fundamentals, news, etc.)
3. Calls LLM with specialized prompt
4. Generates `AgentSignal` (BUY/HOLD/SELL + confidence)
5. Returns updated state

```python
# Example: Technical Agent
async def technical_agent_node(state):
    prompt = format_technical_prompt(state.market_snapshot, ...)
    response = llm.invoke(prompt)
    signal = parse_signal(response)  # BUY/HOLD/SELL + score
    state.technical_signal = signal
    return state
```

### Signal Aggregation

Combines all agent signals into a single decision:

```python
composite_score = (
    0.25 * technical_signal.score +
    0.30 * fundamental_signal.score +
    0.20 * news_signal.score +
    0.25 * quant_signal.score
)

if composite_score > 65:
    signal = BUY
elif composite_score < 35:
    signal = SELL
else:
    signal = HOLD
```

Weights are configurable based on:
- Historical performance of each agent
- Current market regime
- Risk tolerance

### Risk Gate (Deterministic)

This is **not** an LLM - it's pure deterministic logic:

```python
def compute_position_size(signal, volatility, portfolio_value):
    if signal == HOLD:
        return 0
    
    base_size = 0.03  # 3% per trade
    
    # Adjust down for high volatility
    if volatility > 30:
        base_size *= 0.7
    
    # Enforce max exposure limits
    current_exposure = compute_portfolio_exposure()
    available = max_exposure - current_exposure
    
    return min(base_size * portfolio_value, available)

def compute_stop_loss(entry_price, volatility):
    # Stop 2x volatility below entry
    return entry_price - (2.0 * volatility * entry_price)
```

### Database Schema

```
trades (persistent execution history)
├─ id, symbol, signal_type
├─ entry_price, exit_price
├─ position_size, pnl, status
└─ created_at, updated_at

signal_logs (all generated signals)
├─ symbol, agent_type
├─ signal, score, confidence
├─ reasoning, factors
└─ created_at

evaluation_metrics (periodic performance)
├─ agent_type, evaluation_date
├─ signals_generated, hit_rate
├─ average_return, information_coefficient
└─ created_at

portfolio_snapshots (portfolio state over time)
├─ timestamp, total_value, cash
├─ daily_return, sharpe_ratio, max_drawdown
└─ created_at
```

### FastAPI Endpoints

```
GET  /health                      → System health
GET  /status                      → Config + enabled agents
POST /scan                        → Analyze universe
POST /analyze/{symbol}            → Analyze single stock
POST /paper-trade/{symbol}        → Execute test trade
GET  /trades                      → Trade history
GET  /portfolio/metrics           → Portfolio stats
GET  /evaluation/{agent_type}     → Agent performance
```

## Data Flow

```
External APIs
├─ Alpaca (market data, execution)
├─ News API (headlines, sentiment)
└─ OpenAI (LLM for agents)
     ↓
Market Data Service
├─ Caches snapshots in Redis (5 min TTL)
├─ Stores historical in PostgreSQL
└─ Feeds state machine
     ↓
LangGraph Orchestrator
├─ Runs agents in parallel
├─ Aggregates signals
├─ Applies risk gates
└─ Records decisions in PostgreSQL
     ↓
FastAPI Service
├─ Exposes REST API
├─ Triggers analysis via webhooks
└─ Serves UI/dashboards
     ↓
Evaluation Framework
├─ Tracks signal accuracy
├─ Measures portfolio returns
├─ Attributes performance to agents
└─ Stores metrics in PostgreSQL
```

## Configuration Hierarchy

```
Defaults (in code)
     ↓ (overridden by)
.env file
     ↓ (overridden by)
config/settings.yaml (planned)
     ↓ (overridden by)
Runtime config dict (in requests)
```

## Parallel Execution

LangGraph handles parallelism:

```python
# All four agents run concurrently
workflow.add_edge("market_scanner", "technical_agent")
workflow.add_edge("market_scanner", "fundamental_agent")
workflow.add_edge("market_scanner", "news_agent")
workflow.add_edge("market_scanner", "quant_agent")

# They converge at aggregator
workflow.add_edge("technical_agent", "aggregator")
workflow.add_edge("fundamental_agent", "aggregator")
workflow.add_edge("news_agent", "aggregator")
workflow.add_edge("quant_agent", "aggregator")
```

LangGraph ensures all four complete before aggregator runs.

## Error Handling

Each node gracefully degrades:

```python
try:
    signal = await technical_agent.analyze(state)
    state.technical_signal = signal
except Exception as e:
    state.add_error("TECHNICAL", str(e))
    # Continue - other agents still run
    
# In aggregator:
# Only use signals that were successfully generated
available_signals = [s for s in [technical, fundamental, news, quant] if s]
```

## Scaling Considerations

### Phase 1 (Current)
- Single-threaded, processes one symbol at a time
- Redis for caching
- PostgreSQL for persistence

### Phase 2 (Planned)
- Async processing of multiple symbols in parallel
- Scheduled scans (daily, hourly)
- Distributed workers (Celery or AWS Lambda)

### Phase 3 (Future)
- Real-time streaming data pipeline
- Intraday rebalancing
- Multi-portfolio management
- API for third-party integrations

## Security Notes

1. **Never commit .env** - use environment variables or AWS Secrets Manager
2. **API Keys in secure vault** - use AWS Secrets Manager or similar
3. **Database credentials** - rotate regularly
4. **Trade execution limits** - hard stops in code, not just settings
5. **Logging** - sanitize before storing (no passwords/keys)

---

**Last Updated**: 2024-01-15
