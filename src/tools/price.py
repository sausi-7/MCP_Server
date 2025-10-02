
from typing import Dict, Any
from ..services.stock_service import StockService
from ..cache.file_cache import FileCache
from ..config import settings


cache = FileCache(cache_dir=settings.CACHE_DIR)


def get_stock_price_tool(symbol: str) -> Dict[str, Any]:
    """
    MCP Tool: Get current stock price.
    
    Args:
        symbol: Stock ticker symbol (e.g., AAPL, TSLA)
        
    Returns:
        Current price information
    """
    # Check cache
    cache_key = f"price_{symbol.upper()}"
    cached_data = cache.get("prices", cache_key)
    
    if cached_data:
        cached_data["from_cache"] = True
        return cached_data
    
    # Fetch fresh data
    try:
        data = StockService.get_stock_price(symbol)
        
        # Cache the result
        cache.set("prices", cache_key, data, ttl=settings.CACHE_TTL_PRICES)
        data["from_cache"] = False
        
        return data
    
    except Exception as e:
        return {
            "error": str(e),
            "symbol": symbol.upper()
        }


# Tool metadata for MCP
TOOL_METADATA = {
    "name": "get_stock_price",
    "description": "Get current stock price and basic trading information for a given ticker symbol",
    "inputSchema": {
        "type": "object",
        "properties": {
            "symbol": {
                "type": "string",
                "description": "Stock ticker symbol (e.g., AAPL, TSLA, GOOGL)"
            }
        },
        "required": ["symbol"]
    }
}

