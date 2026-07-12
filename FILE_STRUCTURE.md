"""
Project structure and file organization guide.
Run: tree trading_agents/ -L 3 -I '__pycache__'
"""

trading_agents/
│
├── src/                              # Main application code
│   ├── __init__.py
│   ├── agents/                       # Specialist agent implementations
│   │   ├── __init__.py
│   │   ├── technical_agent.py        # Price action, momentum, trends
│   │   ├── fundamental_agent.py      # Valuation, growth, profitability
│   │   ├── news_agent.py             # Sentiment, events, headlines
│   │   └── quant_agent.py            # Factor models, statistics
│   │
│   ├── core/                         # Core orchestration and models
│   │   ├── __init__.py
│   │   ├── models.py                 # Pydantic data models (Signal, MarketSnapshot, etc.)
│   │   ├── state.py                  # LangGraph state machine definition
│   │   ├── orchestrator.py           # Main LangGraph graph and supervisor
│   │   └── config.py                 # Configuration management (env vars, settings)
│   │
│   ├── api/                          # FastAPI REST service
│   │   ├── __init__.py
│   │   └── main.py                   # FastAPI app with endpoints
│   │
│   ├── data/                         # Data access and market data
│   │   ├── __init__.py
│   │   ├── market_data.py            # Market data providers (Alpaca, etc.)
│   │   └── models.py                 # SQLAlchemy ORM models for persistence
│   │
│   ├── evaluation/                   # Performance evaluation framework
│   │   ├── __init__.py
│   │   └── framework.py              # Signal quality, portfolio metrics, attribution
│   │
│   └── prompts/                      # LLM prompt templates
│       ├── __init__.py
│       └── agent_prompts.py          # Prompts for each agent type
│
├── config/                           # Configuration files
│   ├── universe.py                   # Stock universe definitions
│   └── settings.yaml                 # (Planned) YAML configuration
│
├── tests/                            # Unit and integration tests
│   └── test_integration.py           # Integration test examples
│
├── notebooks/                        # Jupyter notebooks
│   └── example_analysis.py           # Example analysis workflow
│
├── logs/                             # (Created at runtime) Application logs
│
├── data/                             # (Created at runtime) Data directory
│   ├── raw/                          # Raw market data
│   └── processed/                    # Processed data
│
│
├── pyproject.toml                    # Poetry dependencies and project config
├── .env.example                      # Environment variables template
├── .env                              # (Local) Actual environment variables
├── .gitignore                        # Git ignore rules
│
├── main.py                           # CLI entry point
├── setup.py                          # Setup helper script
│
├── README.md                         # Main documentation
├── QUICKSTART.md                     # 5-minute setup guide
├── DEVELOPMENT.md                    # Development workflow
├── ARCHITECTURE.md                   # System design details
├── ROADMAP.md                        # Phase-by-phase implementation plan
├── IMPLEMENTATION_SUMMARY.md         # What was built in v0.1
│
└── requirements.txt                  # (Optional) Pip requirements


## File Organization by Concern

### Data Models
- src/core/models.py - Domain objects (Signal, Trade, MarketSnapshot, etc.)
- src/data/models.py - Database ORM models
- src/core/state.py - LangGraph state definition

### Agent Logic
- src/agents/*.py - Agent implementations
- src/prompts/agent_prompts.py - LLM prompts for agents
- src/core/orchestrator.py - Agent coordination

### External Integration
- src/data/market_data.py - Alpaca API, market data provider
- src/api/main.py - REST API endpoints
- src/core/config.py - Configuration and secrets

### Analysis & Evaluation
- src/evaluation/framework.py - Signal quality and portfolio metrics
- notebooks/example_analysis.py - Example Jupyter workflow

### Configuration & Setup
- config/universe.py - Stock universe definitions
- .env.example - Environment variables template
- pyproject.toml - Dependencies
- setup.py - Setup automation


## Dependencies by Layer

### External Services
- OpenAI (GPT-4 for reasoning)
- Alpaca Markets (market data, paper trading)
- PostgreSQL (persistent storage)
- Redis (caching)

### Python Core
- langgraph - Multi-agent orchestration
- langchain - LLM framework
- fastapi - REST API
- sqlalchemy - ORM
- pydantic - Data validation

### Development
- pytest - Testing
- black - Code formatting
- ruff - Linting


## Common Operations

### Find files related to a feature
```bash
find src/ -name "*.py" -exec grep -l "feature_name" {} \;
```

### Search for TODOs
```bash
grep -r "TODO:" src/
```

### View project metrics
```bash
find src/ -name "*.py" | xargs wc -l | tail -1
```

### Run tests
```bash
pytest tests/ -v
```

### Start API server
```bash
uvicorn src.api.main:app --reload --port 8000
```

### Run analysis
```bash
python main.py
```


## Adding New Files

### New Agent
1. Create `src/agents/my_agent.py` (inherit from or follow structure of existing)
2. Add prompt template to `src/prompts/agent_prompts.py`
3. Import and add to orchestrator in `src/core/orchestrator.py`
4. Create test in `tests/test_my_agent.py`

### New API Endpoint
1. Add function to `src/api/main.py`
2. Use `@app.route()` decorator
3. Document with docstring
4. Add request/response models as needed
5. Test with pytest or curl

### New Database Table
1. Create SQLAlchemy model in `src/data/models.py`
2. Run Alembic migration: `alembic revision --autogenerate -m "Add table"`
3. Update evaluation framework if needed
4. Add test

### New Analysis Feature
1. Create Jupyter notebook in `notebooks/`
2. Use examples from `example_analysis.py`
3. Document cells with markdown
4. Save and commit


## Environment Hierarchy

1. **Defaults** - hardcoded in code
2. **.env file** - local overrides (not committed)
3. **Environment variables** - OS level
4. **Runtime config** - passed at execution time

Load order: Code defaults → .env → env vars → runtime


## Documentation Quick Links

| Question | Where to Look |
|----------|---------------|
| How do I set up? | README.md or QUICKSTART.md |
| How does it work? | ARCHITECTURE.md |
| What's next? | ROADMAP.md |
| Development workflow? | DEVELOPMENT.md |
| What files do what? | This file (FILE_STRUCTURE.md) |
| How to add an agent? | DEVELOPMENT.md: "Adding a New Agent" |
| API endpoints? | src/api/main.py (docstrings) or README.md |


## Code Style

- **Formatting**: black src/
- **Linting**: ruff check src/
- **Type hints**: Full coverage
- **Docstrings**: All public functions
- **Tests**: Async tests with pytest
- **Async**: All I/O should be async
