import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Optional
import hashlib


class FileCache:
    """Simple file-based cache system using JSON files."""
    
    def __init__(self, cache_dir: str = "cache", default_ttl: int = 3600):
        """
        Initialize file cache.
        
        Args:
            cache_dir: Directory to store cache files
            default_ttl: Default time-to-live in seconds (1 hour default)
        """
        self.cache_dir = Path(cache_dir)
        self.default_ttl = default_ttl
        self._ensure_cache_dir()
    
    def _ensure_cache_dir(self):
        """Create cache directory structure if it doesn't exist."""
        subdirs = ['prices', 'historical', 'company_info', 'indicators', 'comparisons']
        for subdir in subdirs:
            (self.cache_dir / subdir).mkdir(parents=True, exist_ok=True)
    
    def _get_cache_path(self, category: str, key: str) -> Path:
        """Generate cache file path."""
        # Create a safe filename from the key
        safe_key = hashlib.md5(key.encode()).hexdigest()[:16]
        return self.cache_dir / category / f"{safe_key}.json"
    
    def get(self, category: str, key: str) -> Optional[Any]:
        """
        Retrieve data from cache.
        
        Args:
            category: Cache category (e.g., 'prices', 'historical')
            key: Cache key
            
        Returns:
            Cached data if valid, None otherwise
        """
        cache_path = self._get_cache_path(category, key)
        
        if not cache_path.exists():
            return None
        
        try:
            with open(cache_path, 'r') as f:
                cache_data = json.load(f)
            
            # Check if cache is expired
            expires_at = datetime.fromisoformat(cache_data['expires_at'])
            if datetime.now() > expires_at:
                # Cache expired, delete it
                cache_path.unlink()
                return None
            
            return cache_data['data']
        
        except (json.JSONDecodeError, KeyError, ValueError):
            # Corrupted cache file, delete it
            cache_path.unlink()
            return None
    
    def set(self, category: str, key: str, data: Any, ttl: Optional[int] = None):
        """
        Store data in cache.
        
        Args:
            category: Cache category
            key: Cache key
            data: Data to cache
            ttl: Time-to-live in seconds (uses default if None)
        """
        cache_path = self._get_cache_path(category, key)
        ttl = ttl or self.default_ttl
        
        cache_data = {
            'key': key,
            'data': data,
            'cached_at': datetime.now().isoformat(),
            'expires_at': (datetime.now() + timedelta(seconds=ttl)).isoformat()
        }
        
        with open(cache_path, 'w') as f:
            json.dump(cache_data, f, indent=2, default=str)
    
    def invalidate(self, category: str, key: str):
        """Invalidate a specific cache entry."""
        cache_path = self._get_cache_path(category, key)
        if cache_path.exists():
            cache_path.unlink()
    
    def clear_category(self, category: str):
        """Clear all cache entries in a category."""
        category_path = self.cache_dir / category
        if category_path.exists():
            for cache_file in category_path.glob('*.json'):
                cache_file.unlink()
    
    def clear_all(self):
        """Clear all cache entries."""
        for category_path in self.cache_dir.iterdir():
            if category_path.is_dir():
                for cache_file in category_path.glob('*.json'):
                    cache_file.unlink()