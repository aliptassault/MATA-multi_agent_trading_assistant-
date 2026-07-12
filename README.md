# Multi-Agent Trading Research System

A sophisticated multi-agent trading system built with **LangGraph, FastAPI, and PostgreSQL** that conducts AI-driven research and generates trading signals.

## Architecture Overview

```
                    ┌────────────────────┐
                    │   User / Scheduler │
                    └─────────┬──────────┘
                              ↓
                ┌─────────────────────────┐
                │ Portfolio Manager Agent │
                │   LangGraph Supervisor  │
                └────────────┬────────────┘
                             │
       ┌───────────────┬──────┼────────┬──────────────┐
       ↓               ↓      ↓        ↓              ↓
Technical Agent   Fundamental News    Quant Agent   Portfolio
                  Agent      Agent                   Risk Agent
       │               │      │        │              │
       └───────────────┴──────┴────────┴──────────────┘
                              ↓
                ┌─────────────────────────┐
                │ Signal Aggregation      │
                │ BUY / HOLD / SELL       │
                │ Confidence: 0–100       │
                └────────────┬────────────┘
                             ↓
                ┌─────────────────────────┐
                │ Deterministic Risk Gate │
                │ Position sizing         │
                │ Stop loss / exposure    │
                └────────────┬────────────┘
                             ↓
                    Paper Trading First
```

## Key Features

- **Multi-Agent Analysis**: Parallel technical, fundamental, news, and quantitative analysis
- **LangGraph Orchestration**: Reliable agent coordination and state management
- **Signal Aggregation**: Combines agent signals with configurable weighting
- **Deterministic Risk Gates**: Position sizing, stop-loss, and portfolio exposure limits
- **Paper Trading**: Test strategies on simulated execution before live trading
- **Evaluation Framework**: Track signal quality, portfolio metrics, and agent attribution
- **FastAPI Service**: REST API for scanning, analysis, and trade management

## Technology Stack

- **LangGraph**: Multi-agent orchestration and workflow management
- **LangChain + GPT-4**: LLM-based reasoning for agent nodes
- **FastAPI**: High-performance REST API
- **PostgreSQL + pgvector**: Market data, embeddings, and decision history
- **Redis**: Short-lived state and caching
- **Alpaca Markets**: Paper trading and market data
- **AWS**: Deployment and infrastructure (optional)

## Project Structure

```
trading_agents/
├── src/
│   ├── agents/                 # Specialist agent implementations
│   │   ├── technical_agent.py
│   │   ├── fundamental_agent.py
│   │   ├── news_agent.py
│   │   └── quant_agent.py
│   ├── core/                   # Core models and orchestration
│   │   ├── models.py          # Pydantic data models
│   │   ├── state.py           # LangGraph state machine
│   │   ├── orchestrator.py    # Main agent graph
│   │   └── config.py          # Configuration management
│   ├── api/                    # FastAPI application
│   │   └── main.py            # API endpoints
│   ├── data/                   # Data access and market data
│   │   ├── market_data.py     # Market data providers (Alpaca, etc.)
│   │   └── models.py          # SQLAlchemy ORM models
│   ├── evaluation/             # Performance evaluation framework
│   │   └── framework.py       # Signal quality, portfolio metrics, attribution
│   └── prompts/                # Prompt templates for agents
│       └── agent_prompts.py
├── config/
│   ├── universe.py            # Stock universe definitions
│   └── settings.yaml          # Configuration (TODO)
├── tests/                      # Unit and integration tests
├── notebooks/                  # Jupyter notebooks for analysis
├── pyproject.toml             # Poetry dependencies
├── .env.example               # Environment variables
├── main.py                    # CLI entry point
└── README.md
```

## Getting Started

### 1. Prerequisites

- Python 3.11+
- PostgreSQL 14+ (for persistent storage)
- Redis (for caching and state)
- OpenAI API key (GPT-4 access)
- Alpaca API keys (paper trading)

### 2. Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/trading_agents.git
cd trading_agents

# Copy environment template
cp .env.example .env

# Edit .env with your API keys
# - OPENAI_API_KEY
# - ALPACA_API_KEY
# - ALPACA_SECRET_KEY
# - DATABASE_URL
# - REDIS_URL

# Install dependencies
pip install -e .
```

### 3. Database Setup

```bash
# Create PostgreSQL database
createdb trading_agents_db

# Run migrations (TODO: add Alembic)
python -m alembic upgrade head
```

### 4. Running the System

#### Option A: CLI Analysis

```bash
# Analyze tech mega-cap universe
python main.py
```

#### Option B: FastAPI Server

```bash
# Start the API
uvicorn src.api.main:app --reload --port 8000

# Open browser to http://localhost:8000/docs for Swagger UI
```

#### Example API Calls

```bash
# Health check
curl http://localhost:8000/health

# Analyze a single symbol
curl -X POST http://localhost:8000/analyze/AAPL

# Scan market for opportunities
curl -X POST http://localhost:8000/scan \
  -H "Content-Type: application/json" \
  -d '{"symbols": ["AAPL", "MSFT", "NVDA"]}'

# Get portfolio metrics
curl http://localhost:8000/portfolio/metrics
```

## V1 Target: Daily Swing-Trading Research Agent

The initial release focuses on a daily research workflow:

1. **Market Scanner** → Select top candidates from universe
2. **Parallel Analysis** → Run technical, fundamental, news, quant agents
3. **Signal Aggregation** → Combine signals with confidence scoring
4. **Risk Filter** → Apply position sizing and portfolio constraints
5. **Paper Trading** → Simulate execution for validation
6. **Record Outcome** → Track results for evaluation

### Example Workflow

```python
# Load universe
symbols = get_universe("tech_mega_cap")  # ["AAPL", "MSFT", ...]

# Analyze each symbol
for symbol in symbols:
    result = await orchestrator.run(symbol=symbol)
    
    # Aggregate signals
    composite_signal = result.aggregated_signal
    # Output: BUY (confidence 73%), HOLD (45%), or SELL (28%)
    
    # Apply risk gate
    position_size = compute_position_size(
        signal=composite_signal,
        portfolio_value=current_portfolio_value,
        volatility=symbol_volatility,
    )
    
    # Create paper trade
    if position_size > 0:
        trade = create_trade(
            symbol=symbol,
            signal=composite_signal,
            size=position_size,
            stop_loss=model_derived_stop,
        )
        paper_trade(trade)
```

## Agent Responsibilities

| Agent | Inputs | Output |
|-------|--------|--------|
| **Technical** | Price, volume, indicators | BUY/HOLD/SELL + trend, momentum |
| **Fundamental** | Valuation, growth, margins | BUY/HOLD/SELL + value score |
| **News** | Recent headlines, events | BUY/HOLD/SELL + sentiment |
| **Quant** | Factor scores, statistics | BUY/HOLD/SELL + factor analysis |
| **Risk** | Portfolio state, volatility | Position size, stop loss, limits |
| **Supervisor** | All agent signals | Final decision + reasoning |

## Evaluation Framework

The system tracks agent performance continuously:

### Signal Quality Metrics

- **Precision**: % of BUY signals where forward return > 0
- **Hit Rate**: Correlation of signal score to realized return
- **Forward Returns**: 1-day, 5-day, 20-day returns post-signal
- **Information Coefficient**: Statistical significance of signal

### Portfolio Quality Metrics

- **CAGR**: Compound annual growth rate
- **Sharpe Ratio**: Risk-adjusted returns
- **Sortino Ratio**: Return per downside volatility
- **Max Drawdown**: Largest peak-to-trough decline
- **Volatility**: Daily return standard deviation

### Agent Attribution (Ablation)

- What happens when you remove each agent?
- Does technical analysis add value?
- Is news sentiment predictive?
- Which factors drive returns?

### Example Output

```json
{
  "agent": "technical",
  "evaluation_period": "20d",
  "signals_generated": 12,
  "buy_hit_rate": 0.67,
  "forward_5d_return": 0.032,
  "information_coefficient": 0.24,
  "contribution_to_returns": 0.35
}
```

## Configuration

Edit `.env` or `config/settings.yaml` to control:

```env
# LLM
OPENAI_MODEL=gpt-4
llm_temperature=0.2

# Trading
MAX_POSITION_SIZE=0.03          # 3% of portfolio
MAX_DAILY_LOSS_PCT=0.02         # 2% daily loss limit
PAPER_TRADING_ENABLED=true

# Agents
ENABLE_TECHNICAL_AGENT=true
ENABLE_FUNDAMENTAL_AGENT=true
ENABLE_NEWS_AGENT=true
ENABLE_QUANT_AGENT=true
ENABLE_RISK_GATE=true

# Evaluation
EVALUATION_LOOKBACK_DAYS=20
MIN_SIGNAL_CONFIDENCE=50
```

## Important Design Principles

1. **Use LLMs for reasoning, not calculations**: Agents generate insights; deterministic code handles position sizing and risk.
2. **Paper trading first**: Test all logic on simulated fills before live execution.
3. **Evaluation-driven development**: Measure whether each agent contributes to returns.
4. **Transparency**: Every trade decision includes reasoning and supporting factors.
5. **Risk management**: Hard stops on position size, daily loss, and portfolio concentration.

## Phase 2 Roadmap

- [ ] Complete agent implementations with real data integration
- [ ] PostgreSQL + pgvector for embeddings and memory
- [ ] Alpaca paper trading integration
- [ ] Redis state management
- [ ] Backtesting framework
- [ ] Scheduler for daily scans
- [ ] Evaluation dashboard
- [ ] AWS deployment (Lambda, RDS, SageMaker)
- [ ] Human approval workflows
- [ ] Live trading (v2.0)

## Development

### Running Tests

```bash
pytest tests/ -v
```

### Code Style

```bash
black src/
ruff check src/
```

### Jupyter Notebooks

```bash
jupyter notebook notebooks/
```

## Troubleshooting

**Issue**: LangGraph not installing
```bash
pip install langgraph --upgrade
```

**Issue**: PostgreSQL connection error
```bash
# Check DATABASE_URL in .env
# Ensure PostgreSQL is running
psql -c "CREATE DATABASE trading_agents_db;"
```

**Issue**: OpenAI API errors
```bash
# Verify OPENAI_API_KEY in .env
# Check quota at https://platform.openai.com/account/usage/overview
```

## Contributing

1. Create a feature branch
2. Implement changes with tests
3. Ensure all tests pass: `pytest`
4. Submit a pull request

## License

MIT

## Contact
email - aliptassault@gmail.com
Built with ❤️ for the trading research community.
