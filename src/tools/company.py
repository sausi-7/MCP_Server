
from typing import Dict, Any
from ..services.stock_service import StockService
from ..cache.file_cache import FileCache
from ..config import settings


cache = FileCache(cache_dir=settings.CACHE_DIR)


def get_company_info_tool(symbol: str) -> Dict[str, Any]:
    """
    MCP Tool: Get company information.
    
    Args:
        symbol: Stock ticker symbol
        
    Returns:
        Company information and fundamentals
    """
    # Check cache
    cache_key = f"company_{symbol.upper()}"
    cached_data = cache.get("company_info", cache_key)
    
    if cached_data:
        cached_data["from_cache"] = True
        return cached_data
    
    # Fetch fresh data
    try:
        data = StockService.get_company_info(symbol)
        
        # Cache the result (24 hours for company info)
        cache.set("company_info", cache_key, data, ttl=settings.CACHE_TTL_COMPANY)
        data["from_cache"] = False
        
        return data
    
    except Exception as e:
        return {
            "error": str(e),
            "symbol": symbol.upper()
        }


TOOL_METADATA = {
    "name": "get_company_info",
    "description": "Get detailed company information including sector, industry, description, and fundamentals",
    "inputSchema": {
        "type": "object",
        "properties": {
            "symbol": {
                "type": "string",
                "description": "Stock ticker symbol"
            }
        },
        "required": ["symbol"]
    }
}
