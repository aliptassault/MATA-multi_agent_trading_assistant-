"""
Universe configuration for the trading system.
Defines the stock symbols to monitor and scan.
"""

# V1: Tech mega-cap universe
UNIVERSE = {
    "tech_mega_cap": {
        "symbols": ["AAPL", "MSFT", "NVDA", "GOOGL", "META", "AMZN", "TSLA"],
        "description": "Technology mega-cap stocks",
        "sector": "Technology",
    },
    "growth_leaders": {
        "symbols": ["AVGO", "CHIPS", "CRM", "ADBE", "INTU", "NFLX", "SHOP"],
        "description": "High-growth technology and software",
        "sector": "Technology / Software",
    },
    "financial": {
        "symbols": ["JPM", "BAC", "WFC", "GS", "MS", "BLK"],
        "description": "Large financial institutions",
        "sector": "Financials",
    },
    "healthcare": {
        "symbols": ["JNJ", "UNH", "PFE", "ABBV", "TMO", "AMGN"],
        "description": "Large-cap healthcare",
        "sector": "Healthcare",
    },
}

def get_universe(category: str = "tech_mega_cap") -> list[str]:
    """Get symbols for a given universe category."""
    return UNIVERSE.get(category, {}).get("symbols", [])

def get_all_symbols() -> list[str]:
    """Get all symbols across all categories."""
    symbols = []
    for category in UNIVERSE.values():
        symbols.extend(category["symbols"])
    return list(set(symbols))  # Remove duplicates
