import redis
import json
from app.config import settings
from typing import Dict, Any, Optional

redis_client = redis.Redis.from_url(settings.redis_url, decode_responses=True)

def cache_weather_data(region_id: int, data: Dict[str, Any], ttl: int = 3600):
    """Cache weather data for a region (TTL 1 hour)"""
    key = f"weather:{region_id}"
    redis_client.setex(key, ttl, json.dumps(data))

def get_cached_weather_data(region_id: int) -> Optional[Dict[str, Any]]:
    """Retrieve cached weather data"""
    key = f"weather:{region_id}"
    data = redis_client.get(key)
    return json.loads(data) if data else None

def cache_risk_data(region_id: int, data: Dict[str, Any], ttl: int = 1800):
    """Cache risk data (TTL 30 minutes)"""
    key = f"risk:{region_id}"
    redis_client.setex(key, ttl, json.dumps(data))

def get_cached_risk_data(region_id: int) -> Optional[Dict[str, Any]]:
    """Retrieve cached risk data"""
    key = f"risk:{region_id}"
    data = redis_client.get(key)
    return json.loads(data) if data else None

def invalidate_region_cache(region_id: int):
    """Invalidate all cached data for a region"""
    redis_client.delete(f"weather:{region_id}", f"risk:{region_id}")