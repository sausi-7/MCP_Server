
from typing import Dict, Any
from ..services.stock_service import StockService
from ..cache.file_cache import FileCache
from ..config import settings


cache = FileCache(cache_dir=settings.CACHE_DIR)


def get_historical_data_tool(
    symbol: str, 
    period: str = "1mo", 
    interval: str = "1d"
) -> Dict[str, Any]:
    """
    MCP Tool: Get historical stock data.
    
    Args:
        symbol: Stock ticker symbol
        period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
        interval: Data interval (1d, 1wk, 1mo)
        
    Returns:
        Historical price data
    """
    # Check cache
    cache_key = f"historical_{symbol.upper()}_{period}_{interval}"
    cached_data = cache.get("historical", cache_key)
    
    if cached_data:
        cached_data["from_cache"] = True
        return cached_data
    
    # Fetch fresh data
    try:
        data = StockService.get_historical_data(symbol, period, interval)
        
        # Cache the result
        cache.set("historical", cache_key, data, ttl=settings.CACHE_TTL_HISTORICAL)
        data["from_cache"] = False
        
        return data
    
    except Exception as e:
        return {
            "error": str(e),
            "symbol": symbol.upper()
        }


TOOL_METADATA = {
    "name": "get_historical_data",
    "description": "Get historical OHLCV (Open, High, Low, Close, Volume) data for a stock",
    "inputSchema": {
        "type": "object",
        "properties": {
            "symbol": {
                "type": "string",
                "description": "Stock ticker symbol"
            },
            "period": {
                "type": "string",
                "description": "Time period",
                "enum": ["1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "ytd", "max"],
                "default": "1mo"
            },
            "interval": {
                "type": "string",
                "description": "Data interval",
                "enum": ["1d", "1wk", "1mo"],
                "default": "1d"
            }
        },
        "required": ["symbol"]
    }
}
