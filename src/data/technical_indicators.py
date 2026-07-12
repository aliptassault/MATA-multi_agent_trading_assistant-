"""
Technical Indicators Calculator
Calculates RSI, MACD, EMA, SMA from historical price data.
"""

from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


def calculate_rsi(prices: List[float], period: int = 14) -> Optional[float]:
    """
    Calculate Relative Strength Index (RSI).
    
    Args:
        prices: List of closing prices in chronological order
        period: RSI period (default 14)
    
    Returns:
        RSI value (0-100) or None if insufficient data
    """
    if not prices or len(prices) < period + 1:
        return None
    
    try:
        # Calculate price changes
        deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
        
        # Separate gains and losses
        gains = [d if d > 0 else 0 for d in deltas]
        losses = [-d if d < 0 else 0 for d in deltas]
        
        # Calculate average gain and loss
        avg_gain = sum(gains[-period:]) / period
        avg_loss = sum(losses[-period:]) / period
        
        if avg_loss == 0:
            return 100.0 if avg_gain > 0 else 50.0
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return round(rsi, 2)
    except Exception as e:
        logger.error(f"Error calculating RSI: {e}")
        return None


def calculate_macd(prices: List[float], fast: int = 12, slow: int = 26, signal: int = 9) -> tuple[Optional[float], Optional[float]]:
    """
    Calculate MACD (Moving Average Convergence Divergence).
    
    Args:
        prices: List of closing prices in chronological order
        fast: Fast EMA period (default 12)
        slow: Slow EMA period (default 26)
        signal: Signal line EMA period (default 9)
    
    Returns:
        Tuple of (MACD value, Signal line) or (None, None) if insufficient data
    """
    if not prices or len(prices) < slow:
        return None, None
    
    try:
        # Calculate EMAs
        ema_fast = calculate_ema(prices, fast)
        ema_slow = calculate_ema(prices, slow)
        
        if ema_fast is None or ema_slow is None:
            return None, None
        
        # MACD line
        macd_line = ema_fast - ema_slow
        
        # Signal line (EMA of MACD)
        # For signal line, we need to calculate MACD values for all prices
        # and then apply EMA to get the most recent signal value
        macd_values = []
        for i in range(slow - 1, len(prices)):
            ema_f = calculate_ema(prices[:i+1], fast)
            ema_s = calculate_ema(prices[:i+1], slow)
            if ema_f and ema_s:
                macd_values.append(ema_f - ema_s)
        
        if not macd_values or len(macd_values) < signal:
            signal_line = macd_line
        else:
            signal_line = calculate_ema(macd_values, signal)
        
        return round(macd_line, 4), round(signal_line, 4) if signal_line else None
    
    except Exception as e:
        logger.error(f"Error calculating MACD: {e}")
        return None, None


def calculate_ema(prices: List[float], period: int) -> Optional[float]:
    """
    Calculate Exponential Moving Average (EMA).
    
    Args:
        prices: List of closing prices in chronological order
        period: EMA period
    
    Returns:
        EMA value or None if insufficient data
    """
    if not prices or len(prices) < period:
        return None
    
    try:
        # Calculate simple moving average for first period
        sma = sum(prices[:period]) / period
        
        # Multiplier for exponential smoothing
        multiplier = 2.0 / (period + 1)
        
        # Calculate EMA
        ema = sma
        for price in prices[period:]:
            ema = (price - ema) * multiplier + ema
        
        return round(ema, 2)
    except Exception as e:
        logger.error(f"Error calculating EMA: {e}")
        return None


def calculate_sma(prices: List[float], period: int) -> Optional[float]:
    """
    Calculate Simple Moving Average (SMA).
    
    Args:
        prices: List of closing prices in chronological order
        period: SMA period
    
    Returns:
        SMA value or None if insufficient data
    """
    if not prices or len(prices) < period:
        return None
    
    try:
        sma = sum(prices[-period:]) / period
        return round(sma, 2)
    except Exception as e:
        logger.error(f"Error calculating SMA: {e}")
        return None


def get_52w_high_low(historical_prices: List[Dict[str, Any]]) -> tuple[float, float]:
    """
    Extract 52-week high and low from historical price data.
    
    Args:
        historical_prices: List of price dictionaries with 'high' and 'low' keys
    
    Returns:
        Tuple of (52w_high, 52w_low)
    """
    if not historical_prices:
        return 0.0, 0.0
    
    try:
        highs = [p.get("high", 0) for p in historical_prices if p.get("high")]
        lows = [p.get("low", 0) for p in historical_prices if p.get("low")]
        
        if not highs or not lows:
            return 0.0, 0.0
        
        return max(highs), min(lows)
    except Exception as e:
        logger.error(f"Error calculating 52w high/low: {e}")
        return 0.0, 0.0


def extract_closing_prices(historical_prices: List[Dict[str, Any]]) -> List[float]:
    """
    Extract closing prices from historical price data.
    
    Args:
        historical_prices: List of price dictionaries with 'close' key
    
    Returns:
        List of closing prices in chronological order
    """
    if not historical_prices:
        return []
    
    return [p.get("close", 0) for p in historical_prices if p.get("close")]
