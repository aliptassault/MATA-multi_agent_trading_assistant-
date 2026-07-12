# Quick Start Guide

## 5-Minute Setup

### 1. Environment

```bash
# Install Python 3.11+
python --version

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 2. Install & Configure

```bash
# Install dependencies
pip install -e .

# Create .env
cp .env.example .env

# Edit .env - add these essential keys:
# OPENAI_API_KEY=sk-...
# ALPACA_API_KEY=PK...
# ALPACA_SECRET_KEY=...
```

### 3. Run Analysis

```bash
# Quick test
python main.py

# Expected output:
# [INFO] Trading Agents System - Starting
# [INFO] Analyzing AAPL
# [INFO] Analyzing MSFT
# ...
```

### 4. Start API

```bash
# In another terminal
uvicorn src.api.main:app --reload

# Visit http://localhost:8000/docs
```

## Next Steps

- Read [README.md](README.md) for full documentation
- Review [DEVELOPMENT.md](DEVELOPMENT.md) for development workflow
- Check [ARCHITECTURE.md](ARCHITECTURE.md) for system design details
- Run tests: `pytest tests/ -v`

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError` | Run `pip install -e .` |
| `OPENAI_API_KEY not found` | Check `.env` file exists and has key |
| `Connection refused` | Ensure Redis and PostgreSQL are running |
| Tests fail | Run `pytest -v` to see details |

## API Examples

```bash
# Health check
curl http://localhost:8000/health

# Analyze symbol
curl -X POST http://localhost:8000/analyze/AAPL

# Get portfolio metrics  
curl http://localhost:8000/portfolio/metrics
```

## Key Files

- `main.py` - CLI entry point
- `src/api/main.py` - FastAPI app
- `src/core/orchestrator.py` - LangGraph logic
- `src/agents/` - Specialist agents
- `.env` - Configuration

## Support

Stuck? See [DEVELOPMENT.md](DEVELOPMENT.md) for detailed troubleshooting.
