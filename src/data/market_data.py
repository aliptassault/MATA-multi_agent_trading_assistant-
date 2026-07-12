"""
Market data service for fetching real-time and historical price data.
Abstracted to support multiple providers (Alpaca, Yahoo Finance, etc.).
"""

import logging
from typing import Optional, List
from datetime import datetime, timedelta
from abc import ABC, abstractmethod
import asyncio
import requests
import os

from ..core.models import MarketSnapshot, NewsEvent, FundamentalData
from ..core.config import get_settings

logger = logging.getLogger(__name__)


class MarketDataProvider(ABC):
    """Abstract base class for market data providers."""
    
    @abstractmethod
    async def get_market_snapshot(self, symbol: str) -> Optional[MarketSnapshot]:
        """Fetch current market snapshot for a symbol."""
        pass
    
    @abstractmethod
    async def get_historical_prices(self, symbol: str, days: int = 200) -> List[dict]:
        """Fetch historical OHLCV data."""
        pass
    
    @abstractmethod
    async def get_news(self, symbol: str, limit: int = 10) -> List[NewsEvent]:
        """Fetch recent news for a symbol."""
        pass
    
    @abstractmethod
    async def get_fundamental_data(self, symbol: str) -> Optional[FundamentalData]:
        """Fetch fundamental metrics for a symbol."""
        pass


class AlpacaMarketDataProvider(MarketDataProvider):
    """Alpaca market data provider using direct REST API calls."""
    
    def __init__(self):
        self.settings = get_settings()
        self.api_key = self.settings.alpaca_api_key
        self.secret_key = self.settings.alpaca_secret_key
        self.base_url = self.settings.alpaca_data_base_url or "https://data.alpaca.markets/v2"
        self.headers = {
            "APCA-API-KEY-ID": self.api_key,
            "APCA-API-SECRET-KEY": self.secret_key,
        }
    
    async def get_market_snapshot(self, symbol: str) -> Optional[MarketSnapshot]:
        """
        Fetch current market snapshot from Alpaca REST API.
        """
        try:
            def _fetch_snapshot():
                url = f"{self.base_url}/stocks/{symbol}/snapshot"
                response = requests.get(url, headers=self.headers, timeout=10)
                response.raise_for_status()
                return response.json()
            
            data = await asyncio.to_thread(_fetch_snapshot)
            logger.info(f"Market snapshot for {symbol}: {data}")
            if not data:
                logger.error(f"No snapshot data available for {symbol}")
                return None
            
            snapshot = data
            
            # Extract data from snapshot
            latest_trade = snapshot.get("latestTrade", {})
            latest_quote = snapshot.get("latestQuote", {})
            prev_daily_bar = snapshot.get("prevDailyBar", {})
            minute_bar = snapshot.get("minuteBar", {})
            
            return MarketSnapshot(
                symbol=symbol,
                timestamp=datetime.utcnow(),
                price=latest_trade.get("p", 0.0),
                volume=latest_trade.get("s", 0),
                bid=latest_quote.get("bp", 0.0),
                ask=latest_quote.get("ap", 0.0),
                previous_close=prev_daily_bar.get("c", 0.0),
                open_price=minute_bar.get("o", 0.0),
                high=minute_bar.get("h", 0.0),
                low=minute_bar.get("l", 0.0),
            )
        except Exception as e:
            logger.error(f"Error fetching market snapshot for {symbol}: {e}")
            return None
    
    async def get_historical_prices(self, symbol: str, days: int = 200) -> List[dict]:
        """
        Fetch historical daily OHLCV data from Alpaca REST API.
        """
        try:
            start_date = datetime.utcnow() - timedelta(days=days)
            start_str = start_date.strftime("%Y-%m-%d")
            
            def _fetch_bars():
                url = f"{self.base_url}/stocks/bars"
                params = {
                    "symbols": symbol,
                    "timeframe": "1Day",
                    "start": start_str,
                    "limit": 10000,
                }
                response = requests.get(url, headers=self.headers, params=params, timeout=10)
                response.raise_for_status()
                return response.json()
            
            bars_data = await asyncio.to_thread(_fetch_bars)
            
            if not bars_data or "bars" not in bars_data or symbol not in bars_data["bars"]:
                logger.error(f"No historical data available for {symbol}")
                return []
            
            bars = bars_data["bars"][symbol]
            return [
                {
                    "timestamp": bar["t"],
                    "open": bar["o"],
                    "high": bar["h"],
                    "low": bar["l"],
                    "close": bar["c"],
                    "volume": bar["v"],
                }
                for bar in bars
            ]
        except Exception as e:
            logger.error(f"Error fetching historical prices for {symbol}: {e}")
            return []
    
    async def get_news(self, symbol: str, limit: int = 10) -> List[NewsEvent]:
        """
        Fetch recent news from NewsAPI.
        """
        try:
            api_key = self.settings.newsapi_key
            if not api_key:
                logger.warning("NewsAPI key not configured, skipping news fetch")
                return []
            
            def _fetch_news():
                url = "https://newsapi.org/v2/everything"
                params = {
                    "q": f"{symbol} stock",
                    "sortBy": "publishedAt",
                    "language": "en",
                    "pageSize": limit,
                    "apiKey": api_key,
                }
                response = requests.get(url, params=params, timeout=10)
                response.raise_for_status()
                return response.json()
            
            data = await asyncio.to_thread(_fetch_news)
            
            if not data or data.get("status") != "ok":
                logger.warning(f"NewsAPI returned error for {symbol}: {data.get('message', 'Unknown error')}")
                return []
            
            articles = data.get("articles", [])
            news_events = []
            
            for article in articles[:limit]:
                news_event = NewsEvent(
                    symbol=symbol,
                    timestamp=datetime.fromisoformat(article.get("publishedAt", "").replace("Z", "+00:00")),
                    headline=article.get("title", ""),
                    summary=article.get("description", ""),
                    source=article.get("source", {}).get("name", "Unknown"),
                    sentiment=None,  # Would need sentiment analysis model
                    relevance=None,
                    url=article.get("url", ""),
                    event_type=None,
                )
                news_events.append(news_event)
            
            logger.info(f"Fetched {len(news_events)} news events for {symbol}")
            return news_events
            
        except Exception as e:
            logger.error(f"Error fetching news for {symbol}: {e}")
            return []
    
    async def get_fundamental_data(self, symbol: str) -> Optional[FundamentalData]:
        """
        Fetch comprehensive fundamental metrics for a symbol using multiple Financial Modeling Prep APIs.
        
        Combines data from:
        1. Ratios endpoint - PE, PB, PEG, Debt-to-Equity, dividend yield
        2. Income Statement Growth endpoint - Revenue growth, earnings growth
        3. Key Metrics TTM endpoint - Market cap, ROE, ROIC, profit margin
        """
        try:
            logger.info(f"Fetching fundamental data for {symbol} from Financial Modeling Prep...")
            
            # Financial Modeling Prep API key
            api_key = self.settings.fmp_api_key
            # Fetch ratios data
            def _fetch_ratios():
                url = f"https://financialmodelingprep.com/stable/ratios?symbol={symbol}&apikey={api_key}"
                response = requests.get(url, timeout=10)
                response.raise_for_status()
                return response.json()
            
            # Fetch growth data
            def _fetch_growth():
                url = f"https://financialmodelingprep.com/stable/income-statement-growth?symbol={symbol}&apikey={api_key}"
                response = requests.get(url, timeout=10)
                response.raise_for_status()
                return response.json()
            
            # Fetch key metrics TTM data
            def _fetch_key_metrics():
                url = f"https://financialmodelingprep.com/stable/key-metrics-ttm?symbol={symbol}&apikey={api_key}"
                response = requests.get(url, timeout=10)
                response.raise_for_status()
                return response.json()
            
            def _fetch_profile():
                url = f"https://financialmodelingprep.com/stable/profile?symbol={symbol}&apikey={api_key}"
                response = requests.get(url, timeout=10)
                response.raise_for_status()
                return response.json()
            
            # Fetch all three in parallel
            ratios_data, growth_data, key_metrics_data, profile_data = await asyncio.gather(
                asyncio.to_thread(_fetch_ratios),
                asyncio.to_thread(_fetch_growth),
                asyncio.to_thread(_fetch_key_metrics),
                asyncio.to_thread(_fetch_profile)
            )
            
            logger.debug(f"Ratios data for {symbol}: {ratios_data}")
            logger.debug(f"Growth data for {symbol}: {growth_data}")
            logger.debug(f"Key metrics data for {symbol}: {key_metrics_data}")
            logger.debug(f"Profile data for {symbol}: {profile_data}")
            
            # Initialize all with None defaults
            market_cap = None
            pe_ratio = None
            pb_ratio = None
            peg_ratio = None
            debt_to_equity = None
            profit_margin = None
            dividend_yield = None
            roe = None
            roic = None
            revenue_growth = None
            earnings_growth = None
            
            # Parse ratios data (most recent entry)
            if ratios_data and isinstance(ratios_data, list) and len(ratios_data) > 0:
                ratio = ratios_data[0]
                pe_ratio = ratio.get("priceToEarningsRatio")
                pb_ratio = ratio.get("priceToBookRatio")
                peg_ratio = ratio.get("priceToEarningsGrowthRatio")
                debt_to_equity = ratio.get("debtToEquityRatio")
                dividend_yield = ratio.get("dividendYield")
            
            # Parse growth data (most recent year)
            if growth_data and isinstance(growth_data, list) and len(growth_data) > 0:
                growth = growth_data[0]
                revenue_growth = growth.get("growthRevenue")
                earnings_growth = growth.get("growthNetIncome")
            
            # Parse key metrics TTM data
            if key_metrics_data and isinstance(key_metrics_data, list) and len(key_metrics_data) > 0:
                metrics = key_metrics_data[0]
                market_cap = metrics.get("marketCap")
                roe = metrics.get("returnOnEquityTTM")
                roic = metrics.get("returnOnInvestedCapitalTTM")
                profit_margin = metrics.get("earningsYieldTTM")

            if profile_data and isinstance(profile_data, list) and len(profile_data) > 0:
                profile = profile_data[0]
                sector = profile.get("sector")
            
            fundamental_data = FundamentalData(
                symbol=symbol,
                timestamp=datetime.utcnow(),
                market_cap=market_cap,
                pe_ratio=pe_ratio,
                pb_ratio=pb_ratio,
                peg_ratio=peg_ratio,
                debt_to_equity=debt_to_equity,
                revenue_growth=revenue_growth,
                earnings_growth=earnings_growth,
                profit_margin=profit_margin,
                roe=roe,
                roic=roic,
                dividend_yield=dividend_yield,
                sector=sector,
            )
            
            logger.info(f"Successfully fetched fundamental data for {symbol}: PE={pe_ratio}, PB={pb_ratio}, PEG={peg_ratio}, D/E={debt_to_equity}, Revenue Growth={revenue_growth}, Earnings Growth={earnings_growth}, ROE={roe}, ROIC={roic}, Market Cap={market_cap}")
            return fundamental_data
            
        except Exception as e:
            logger.error(f"Error fetching fundamental data for {symbol}: {e}")
            return None


class MarketDataService:
    """Service for accessing market data."""
    
    def __init__(self):
        self.settings = get_settings()
        provider_name = self.settings.market_data_provider.lower()
        
        if provider_name == "alpaca":
            self.provider = AlpacaMarketDataProvider()
        else:
            raise ValueError(f"Unknown market data provider: {provider_name}")
    
    async def get_market_snapshot(self, symbol: str) -> Optional[MarketSnapshot]:
        """Get current market snapshot."""
        return await self.provider.get_market_snapshot(symbol)
    
    async def get_historical_prices(self, symbol: str, days: int = 200) -> List[dict]:
        """Get historical prices."""
        return await self.provider.get_historical_prices(symbol, days)
    
    async def get_news(self, symbol: str, limit: int = 10) -> List[NewsEvent]:
        """Get recent news."""
        return await self.provider.get_news(symbol, limit)
    
    async def get_fundamental_data(self, symbol: str) -> Optional[FundamentalData]:
        """Get fundamental metrics."""
        return await self.provider.get_fundamental_data(symbol)
