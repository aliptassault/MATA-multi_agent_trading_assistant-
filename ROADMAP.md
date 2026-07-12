# Roadmap & TODO

## Phase 1: Foundation (Current)

- [x] Project structure and scaffolding
- [x] LangGraph state machine definition
- [x] Core data models (Pydantic)
- [x] Agent stubs (technical, fundamental, news, quant)
- [x] Signal aggregation framework
- [x] Risk gate deterministic logic
- [x] FastAPI service skeleton
- [x] Evaluation framework outline
- [x] Comprehensive documentation

### Phase 1 Next Steps

- [ ] Implement actual agent prompts with real market data
- [ ] Connect to Alpaca API for market data
- [ ] Implement signal aggregation logic fully
- [ ] PostgreSQL database setup and migrations
- [ ] Redis caching implementation
- [ ] Basic unit tests for all agents
- [ ] Integration tests for state machine

## Phase 2: MVP (Paper Trading)

### 2.1 Agent Implementation

- [ ] **Technical Agent**
  - [ ] Implement RSI, MACD, EMA calculations
  - [ ] Support/resistance detection
  - [ ] Trend identification
  - [ ] LLM synthesis of signals
  - [ ] Unit tests

- [ ] **Fundamental Agent**
  - [ ] Fetch valuation metrics from Alpaca/external API
  - [ ] Growth rate analysis
  - [ ] Profitability metrics
  - [ ] LLM valuation assessment
  - [ ] Unit tests

- [ ] **News Agent**
  - [ ] Integrate NewsAPI or similar
  - [ ] Sentiment analysis
  - [ ] Event impact scoring
  - [ ] LLM reasoning on news
  - [ ] Unit tests

- [ ] **Quant Agent**
  - [ ] Factor model implementation
  - [ ] Statistical mean reversion signals
  - [ ] Correlation analysis
  - [ ] LLM interpretation
  - [ ] Unit tests

### 2.2 Data Infrastructure

- [ ] PostgreSQL setup and schema
- [ ] SQLAlchemy ORM models
- [ ] Alembic migrations
- [ ] Redis caching strategy
- [ ] Market data fetch (Alpaca)
- [ ] Data validation and error handling

### 2.3 Paper Trading

- [ ] Alpaca paper trading integration
- [ ] Order submission logic
- [ ] Position tracking
- [ ] P&L calculation
- [ ] Trade history logging
- [ ] Execution reporting

### 2.4 Evaluation

- [ ] Signal accuracy tracking
- [ ] Hit rate calculation
- [ ] Forward return measurement
- [ ] Information coefficient
- [ ] Agent attribution (ablation study)
- [ ] Reporting dashboard

### 2.5 Testing & Documentation

- [ ] 80%+ code coverage
- [ ] Integration tests for full workflow
- [ ] Performance benchmarks
- [ ] Example notebooks
- [ ] Runbook for operations

**Timeline**: 4-6 weeks

## Phase 3: Production Readiness

- [ ] Error monitoring (Sentry or similar)
- [ ] Performance monitoring (CloudWatch, DataDog)
- [ ] Alerting for trade execution issues
- [ ] Audit logging for compliance
- [ ] Rate limiting on APIs
- [ ] OHLC data backfill for historical analysis
- [ ] Backtesting framework
- [ ] Portfolio rebalancing logic
- [ ] Human approval workflows

**Timeline**: 2-3 weeks

## Phase 4: Live Trading (v1.0)

- [ ] Live execution integration with Alpaca
- [ ] Real-time position management
- [ ] Compliance checks and restrictions
- [ ] Capital allocation framework
- [ ] Risk monitoring dashboards
- [ ] Drawdown protection
- [ ] Trading halt conditions

**Timeline**: 1-2 weeks (approval/compliance dependent)

## Phase 5: Advanced Features (v2.0+)

- [ ] Intraday trading strategies
- [ ] Options strategies
- [ ] Multi-market support (crypto, forex, futures)
- [ ] Machine learning ablation optimization
- [ ] Reinforcement learning for position sizing
- [ ] Ensemble meta-learner
- [ ] Natural language explanation of decisions
- [ ] Real-time model retraining
- [ ] A/B testing of agent variations

## Known Limitations & TODOs

### Code TODOs (searchable with "TODO" comment)

```bash
grep -r "TODO:" src/
```

### Architecture TODOs

- [ ] Implement proper error recovery (retry logic)
- [ ] Add circuit breaker for API failures
- [ ] Support for multiple broker APIs (not just Alpaca)
- [ ] Handling of corporate actions (splits, dividends)
- [ ] Timezone-aware scheduling
- [ ] Multi-currency support

### Data TODOs

- [ ] Complete fundamental data provider integration
- [ ] News sentiment scoring (replace placeholder)
- [ ] Add more technical indicators
- [ ] Factor model data sources
- [ ] Market regime detection

### Testing TODOs

- [ ] Property-based testing (hypothesis)
- [ ] Chaos engineering tests
- [ ] Stress testing with market edge cases
- [ ] Backtesting against historical data
- [ ] Monte Carlo simulations

## Completed Milestones

- ✅ Initial architecture and scaffolding
- ✅ LangGraph state machine design
- ✅ Data models and schemas
- ✅ Agent stubs with prompt templates
- ✅ FastAPI skeleton
- ✅ Evaluation framework outline
- ✅ Documentation and examples

## Performance Goals

| Metric | Target | Current |
|--------|--------|---------|
| Agent analysis time | <30s per symbol | TBD |
| API response time | <2s | TBD |
| Hit rate (BUY signals) | >55% | TBD |
| Portfolio Sharpe | >1.5 | TBD |
| Max drawdown | <20% | TBD |

## Breaking Changes (Future)

Planned changes that may require migration:

- [ ] v0.2: Rename `AgentSignal` fields
- [ ] v0.3: Change database schema for performance
- [ ] v1.0: API endpoint changes for compliance

---

**Last Updated**: 2024-01-15
**Current Phase**: Phase 1 (Foundation)
**Next Milestone**: Complete agent implementations with real data
