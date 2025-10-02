
from typing import Dict, Any, List
from ..services.stock_service import StockService
from ..cache.file_cache import FileCache
from ..config import settings


cache = FileCache(cache_dir=settings.CACHE_DIR)


def compare_stocks_tool(symbols: List[str], period: str = "1mo") -> Dict[str, Any]:
    """
    MCP Tool: Compare multiple stocks.
    
    Args:
        symbols: List of stock ticker symbols to compare
        period: Time period for comparison
        
    Returns:
        Comparison data for all stocks
    """
    # Check cache
    symbols_key = "_".join(sorted([s.upper() for s in symbols]))
    cache_key = f"compare_{symbols_key}_{period}"
    cached_data = cache.get("comparisons", cache_key)
    
    if cached_data:
        cached_data["from_cache"] = True
        return cached_data
    
    # Fetch fresh data
    try:
        data = StockService.compare_stocks(symbols, period)
        
        # Cache the result
        cache.set("comparisons", cache_key, data, ttl=settings.CACHE_TTL_HISTORICAL)
        data["from_cache"] = False
        
        return data
    
    except Exception as e:
        return {
            "error": str(e),
            "symbols": [s.upper() for s in symbols]
        }


TOOL_METADATA = {
    "name": "compare_stocks",
    "description": "Compare performance and metrics of multiple stocks side-by-side",
    "inputSchema": {
        "type": "object",
        "properties": {
            "symbols": {
                "type": "array",
                "items": {"type": "string"},
                "description": "List of stock ticker symbols to compare (2-5 stocks recommended)",
                "minItems": 2
            },
            "period": {
                "type": "string",
                "description": "Time period for comparison",
                "enum": ["1d", "5d", "1mo", "3mo", "6mo", "1y"],
                "default": "1mo"
            }
        },
        "required": ["symbols"]
    }
}
