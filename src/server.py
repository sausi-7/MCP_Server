from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import uvicorn

from .config import settings
from .tools import price, historical, indicators, company, compare


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="Stock Analysis MCP Server - Provides real-time stock data, historical analysis, and technical indicators"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic models for MCP protocol
class ToolCall(BaseModel):
    name: str
    arguments: Dict[str, Any]


class MCPRequest(BaseModel):
    method: str
    params: Optional[Dict[str, Any]] = None


class MCPResponse(BaseModel):
    result: Optional[Any] = None
    error: Optional[str] = None


class IndicatorsRequest(BaseModel):
    indicators: List[str] = Field(..., description="List of indicators to calculate")
    period: str = Field(default="3mo", description="Time period for calculations")


class CompareRequest(BaseModel):
    symbols: List[str] = Field(..., min_items=2, description="List of stock symbols to compare")
    period: str = Field(default="1mo", description="Comparison period")


# Tool registry
TOOLS = {
    "get_stock_price": {
        "metadata": price.TOOL_METADATA,
        "function": price.get_stock_price_tool
    },
    "get_historical_data": {
        "metadata": historical.TOOL_METADATA,
        "function": historical.get_historical_data_tool
    },
    "calculate_indicators": {
        "metadata": indicators.TOOL_METADATA,
        "function": indicators.calculate_indicators_tool
    },
    "get_company_info": {
        "metadata": company.TOOL_METADATA,
        "function": company.get_company_info_tool
    },
    "compare_stocks": {
        "metadata": compare.TOOL_METADATA,
        "function": compare.compare_stocks_tool
    }
}


@app.get("/")
async def root():
    """Root endpoint with server information."""
    return {
        "name": settings.APP_NAME,
        "version": settings.VERSION,
        "description": "Stock Analysis MCP Server",
        "tools": list(TOOLS.keys())
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/mcp/list_tools")
async def list_tools():
    """MCP: List all available tools."""
    tools_list = [tool["metadata"] for tool in TOOLS.values()]
    return {"tools": tools_list}


@app.post("/mcp/call_tool")
async def call_tool(request: ToolCall):
    """MCP: Execute a tool."""
    tool_name = request.name
    
    if tool_name not in TOOLS:
        raise HTTPException(status_code=404, detail=f"Tool '{tool_name}' not found")
    
    try:
        tool_function = TOOLS[tool_name]["function"]
        result = tool_function(**request.arguments)
        
        return {
            "content": [
                {
                    "type": "text",
                    "text": str(result)
                }
            ]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/mcp")
async def mcp_endpoint(request: MCPRequest):
    """
    Main MCP endpoint handler.
    """
    method = request.method
    params = request.params or {}
    
    if method == "tools/list":
        tools_list = [tool["metadata"] for tool in TOOLS.values()]
        return MCPResponse(result={"tools": tools_list})
    
    elif method == "tools/call":
        tool_name = params.get("name")
        arguments = params.get("arguments", {})
        
        if tool_name not in TOOLS:
            return MCPResponse(error=f"Tool '{tool_name}' not found")
        
        try:
            tool_function = TOOLS[tool_name]["function"]
            result = tool_function(**arguments)
            return MCPResponse(result=result)
        
        except Exception as e:
            return MCPResponse(error=str(e))
    
    else:
        return MCPResponse(error=f"Unknown method: {method}")


# Convenience REST endpoints for direct access
@app.get("/api/price/{symbol}")
async def api_get_price(symbol: str):
    """REST API: Get stock price."""
    return price.get_stock_price_tool(symbol)


@app.get("/api/historical/{symbol}")
async def api_get_historical(
    symbol: str,
    period: str = "1mo",
    interval: str = "1d"
):
    """REST API: Get historical data."""
    return historical.get_historical_data_tool(symbol, period, interval)


@app.get("/api/company/{symbol}")
async def api_get_company(symbol: str):
    """REST API: Get company info."""
    return company.get_company_info_tool(symbol)


class IndicatorsRequest(BaseModel):
    indicators: List[str] = Field(..., description="List of indicators to calculate")
    period: str = Field(default="3mo", description="Time period for calculations")


@app.post("/api/indicators/{symbol}")
async def api_calculate_indicators(symbol: str, request: IndicatorsRequest):
    """REST API: Calculate indicators."""
    return indicators.calculate_indicators_tool(
        symbol, 
        request.indicators, 
        request.period
    )


@app.post("/api/compare")
async def api_compare_stocks(request: CompareRequest):
    """REST API: Compare stocks."""
    return compare.compare_stocks_tool(request.symbols, request.period)


def main():
    """Run the server."""
    uvicorn.run(
        "src.server:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )


if __name__ == "__main__":
    main()