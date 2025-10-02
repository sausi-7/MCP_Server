
from typing import Dict, Any, List
from ..services.stock_service import StockService
from ..cache.file_cache import FileCache
from ..config import settings


cache = FileCache(cache_dir=settings.CACHE_DIR)


def calculate_indicators_tool(
    symbol: str,
    indicators: List[str],
    period: str = "3mo"
) -> Dict[str, Any]:
    """
    MCP Tool: Calculate technical indicators.
    
    Args:
        symbol: Stock ticker symbol
        indicators: List of indicators (rsi, macd, sma_20, sma_50, sma_200, ema_12, ema_26)
        period: Time period for calculations
        
    Returns:
        Calculated technical indicators
    """
    # Check cache
    indicators_key = "_".join(sorted(indicators))
    cache_key = f"indicators_{symbol.upper()}_{indicators_key}_{period}"
    cached_data = cache.get("indicators", cache_key)
    
    if cached_data:
        cached_data["from_cache"] = True
        return cached_data
    
    # Calculate indicators
    try:
        data = StockService.calculate_indicators(symbol, indicators, period)
        
        # Cache the result
        cache.set("indicators", cache_key, data, ttl=settings.CACHE_TTL_INDICATORS)
        data["from_cache"] = False
        
        return data
    
    except Exception as e:
        return {
            "error": str(e),
            "symbol": symbol.upper()
        }


TOOL_METADATA = {
    "name": "calculate_indicators",
    "description": "Calculate technical indicators for stock analysis (RSI, MACD, SMA, EMA)",
    "inputSchema": {
        "type": "object",
        "properties": {
            "symbol": {
                "type": "string",
                "description": "Stock ticker symbol"
            },
            "indicators": {
                "type": "array",
                "items": {
                    "type": "string",
                    "enum": ["rsi", "macd", "sma_20", "sma_50", "sma_200", "ema_12", "ema_26"]
                },
                "description": "List of technical indicators to calculate"
            },
            "period": {
                "type": "string",
                "description": "Time period for calculations",
                "enum": ["1mo", "3mo", "6mo", "1y", "2y"],
                "default": "3mo"
            }
        },
        "required": ["symbol", "indicators"]
    }
}
