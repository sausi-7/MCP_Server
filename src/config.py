from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings."""
    
    # Server settings
    APP_NAME: str = "Stock Analysis MCP Server"
    VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Cache settings
    CACHE_DIR: str = "cache"
    CACHE_TTL_PRICES: int = 300  # 5 minutes for prices
    CACHE_TTL_HISTORICAL: int = 3600  # 1 hour for historical data
    CACHE_TTL_COMPANY: int = 86400  # 24 hours for company info
    CACHE_TTL_INDICATORS: int = 1800  # 30 minutes for indicators
    
    # API settings
    RATE_LIMIT_CALLS: int = 100
    RATE_LIMIT_PERIOD: int = 60  # seconds
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()