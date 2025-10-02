import yfinance as yf
import pandas as pd
import pandas_ta as ta
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta


class StockService:
    """Service for fetching and processing stock data."""
    
    @staticmethod
    def get_stock_price(symbol: str) -> Dict[str, Any]:
        """
        Get current stock price and basic information.
        
        Args:
            symbol: Stock ticker symbol
            
        Returns:
            Dictionary with price information
        """
        ticker = yf.Ticker(symbol)
        info = ticker.info
        
        # Get the most recent price data
        hist = ticker.history(period="1d")
        
        if hist.empty:
            raise ValueError(f"No data available for symbol: {symbol}")
        
        latest = hist.iloc[-1]
        
        return {
            "symbol": symbol.upper(),
            "price": round(float(latest['Close']), 2),
            "open": round(float(latest['Open']), 2),
            "high": round(float(latest['High']), 2),
            "low": round(float(latest['Low']), 2),
            "volume": int(latest['Volume']),
            "previous_close": round(float(info.get('previousClose', latest['Close'])), 2),
            "change": round(float(latest['Close'] - info.get('previousClose', latest['Close'])), 2),
            "change_percent": round(
                ((float(latest['Close']) - info.get('previousClose', latest['Close'])) / 
                 info.get('previousClose', latest['Close'])) * 100, 2
            ) if info.get('previousClose') else 0,
            "timestamp": datetime.now().isoformat()
        }
    
    @staticmethod
    def get_historical_data(
        symbol: str, 
        period: str = "1mo", 
        interval: str = "1d"
    ) -> Dict[str, Any]:
        """
        Get historical stock data.
        
        Args:
            symbol: Stock ticker symbol
            period: Data period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            interval: Data interval (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)
            
        Returns:
            Dictionary with historical data
        """
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=period, interval=interval)
        
        if hist.empty:
            raise ValueError(f"No historical data available for symbol: {symbol}")
        
        # Convert to records format
        data = []
        for index, row in hist.iterrows():
            data.append({
                "date": index.strftime("%Y-%m-%d"),
                "open": round(float(row['Open']), 2),
                "high": round(float(row['High']), 2),
                "low": round(float(row['Low']), 2),
                "close": round(float(row['Close']), 2),
                "volume": int(row['Volume'])
            })
        
        return {
            "symbol": symbol.upper(),
            "period": period,
            "interval": interval,
            "data": data,
            "count": len(data)
        }
    
    @staticmethod
    def get_company_info(symbol: str) -> Dict[str, Any]:
        """
        Get company information.
        
        Args:
            symbol: Stock ticker symbol
            
        Returns:
            Dictionary with company information
        """
        ticker = yf.Ticker(symbol)
        info = ticker.info
        
        return {
            "symbol": symbol.upper(),
            "name": info.get('longName', 'N/A'),
            "sector": info.get('sector', 'N/A'),
            "industry": info.get('industry', 'N/A'),
            "description": info.get('longBusinessSummary', 'N/A'),
            "market_cap": info.get('marketCap', 0),
            "employees": info.get('fullTimeEmployees', 0),
            "website": info.get('website', 'N/A'),
            "country": info.get('country', 'N/A'),
            "currency": info.get('currency', 'USD'),
            "exchange": info.get('exchange', 'N/A')
        }
    
    @staticmethod
    def calculate_indicators(
        symbol: str, 
        indicators: List[str], 
        period: str = "3mo"
    ) -> Dict[str, Any]:
        """
        Calculate technical indicators.
        
        Args:
            symbol: Stock ticker symbol
            indicators: List of indicators to calculate (rsi, macd, sma_20, sma_50, sma_200, ema_12, ema_26)
            period: Data period for calculations
            
        Returns:
            Dictionary with calculated indicators
        """
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period)
        
        if df.empty:
            raise ValueError(f"No data available for symbol: {symbol}")
        
        results = {
            "symbol": symbol.upper(),
            "period": period,
            "indicators": {}
        }
        
        for indicator in indicators:
            indicator = indicator.lower()
            
            if indicator == "rsi":
                df['RSI'] = ta.rsi(df['Close'], length=14)
                results["indicators"]["rsi"] = {
                    "current": round(float(df['RSI'].iloc[-1]), 2),
                    "description": "Relative Strength Index (14-period)"
                }
            
            elif indicator == "macd":
                macd = ta.macd(df['Close'])
                results["indicators"]["macd"] = {
                    "macd": round(float(macd['MACD_12_26_9'].iloc[-1]), 2),
                    "signal": round(float(macd['MACDs_12_26_9'].iloc[-1]), 2),
                    "histogram": round(float(macd['MACDh_12_26_9'].iloc[-1]), 2),
                    "description": "MACD (12, 26, 9)"
                }
            
            elif indicator.startswith("sma_"):
                period_length = int(indicator.split("_")[1])
                df[f'SMA_{period_length}'] = ta.sma(df['Close'], length=period_length)
                results["indicators"][indicator] = {
                    "current": round(float(df[f'SMA_{period_length}'].iloc[-1]), 2),
                    "description": f"Simple Moving Average ({period_length}-period)"
                }
            
            elif indicator.startswith("ema_"):
                period_length = int(indicator.split("_")[1])
                df[f'EMA_{period_length}'] = ta.ema(df['Close'], length=period_length)
                results["indicators"][indicator] = {
                    "current": round(float(df[f'EMA_{period_length}'].iloc[-1]), 2),
                    "description": f"Exponential Moving Average ({period_length}-period)"
                }
        
        return results
    
    @staticmethod
    def compare_stocks(symbols: List[str], period: str = "1mo") -> Dict[str, Any]:
        """
        Compare multiple stocks.
        
        Args:
            symbols: List of stock ticker symbols
            period: Comparison period
            
        Returns:
            Dictionary with comparison data
        """
        comparison = {
            "period": period,
            "stocks": []
        }
        
        for symbol in symbols:
            try:
                ticker = yf.Ticker(symbol)
                hist = ticker.history(period=period)
                info = ticker.info
                
                if hist.empty:
                    continue
                
                first_price = float(hist['Close'].iloc[0])
                last_price = float(hist['Close'].iloc[-1])
                change_percent = ((last_price - first_price) / first_price) * 100
                
                comparison["stocks"].append({
                    "symbol": symbol.upper(),
                    "name": info.get('longName', 'N/A'),
                    "current_price": round(last_price, 2),
                    "period_return": round(change_percent, 2),
                    "high": round(float(hist['High'].max()), 2),
                    "low": round(float(hist['Low'].min()), 2),
                    "average_volume": int(hist['Volume'].mean()),
                    "market_cap": info.get('marketCap', 0)
                })
            
            except Exception as e:
                comparison["stocks"].append({
                    "symbol": symbol.upper(),
                    "error": str(e)
                })
        
        return comparison