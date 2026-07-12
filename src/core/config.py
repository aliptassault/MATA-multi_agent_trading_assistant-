"""
Configuration management using Pydantic Settings.
Loads from environment variables, .env file, and config/settings.yaml.
"""

from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    
    # LLM Configuration
    llm_provider: str = "openai"  # "openai" or "groq"
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4"
    groq_api_key: Optional[str] = None
    groq_model: str = "Llama-3.3-70B-Versatile"
    llm_temperature: float = 0.2
    
    # Database Configuration
    database_url: str = "postgresql://user:password@localhost:5432/trading_agents_db"
    redis_url: str = "redis://localhost:6379/0"
    
    # Alpaca API Configuration
    alpaca_api_key: str
    alpaca_secret_key: str
    alpaca_base_url: str = "https://paper-api.alpaca.markets/v2"
    alpaca_data_base_url: str = "https://data.alpaca.markets/v2"
    fmp_api_key: str
    newsapi_key: Optional[str] = None
    
    # Market Data Configuration
    market_data_provider: str = "alpaca"
    universe_file: str = "config/universe.yaml"
    
    # Trading Configuration
    paper_trading_enabled: bool = True
    max_position_size: float = 0.03  # 3% of portfolio
    max_daily_loss_pct: float = 0.02  # 2% daily loss limit
    review_horizon_days: int = 5
    stop_loss_pct: float = 0.02  # 2% stop loss
    take_profit_pct: float = 0.05  # 5% take profit

    
    # AWS Configuration
    aws_region: str = "us-east-1"
    aws_profile: Optional[str] = None
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/trading_agents.log"
    
    # Feature Flags
    enable_news_agent: bool = True
    enable_fundamental_agent: bool = True
    enable_technical_agent: bool = True
    enable_quant_agent: bool = True
    enable_risk_gate: bool = True
    
    # LangGraph Configuration
    langgraph_debug: bool = False
    
    # Signal Aggregation Weights
    weight_technical: float = 0.25
    weight_fundamental: float = 0.30
    weight_news: float = 0.20
    weight_quant: float = 0.25
    
    # Evaluation
    evaluation_lookback_days: int = 20
    min_signal_confidence_threshold: float = 50.0
    
    class Config:
        env_file = ".env"
        case_sensitive = False


def get_settings() -> Settings:
    """Get application settings."""
    return Settings()
