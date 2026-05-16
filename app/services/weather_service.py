import httpx
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class WeatherService:
  def __init__(self):
    self.base_url = "https://api.open-meteo.com/v1"

  async def get_rainfall_forecast(self, lat: float, lon: float) -> Dict[str, Any]:
    """
    Fetch rainfall data (last 72h and forecast next 24h)
    """
    params = {
      "latitude": lat,
      "longitude": lon,
      "hourly": "rain",
      "past_days": 3,
      "forecast_days": 1,
      "timezone": "Africa/Nairobi"
    }

    async with httpx.AsyncClient() as client:
      response = await client.get(f"{self.base_url}/forecast", params=params)
      response.raise_for_status()
      data = response.json()

    # Calculate rainfall accumulations
    hourly_rain = data.get("hourly", {}).get("rain", [])
    if not hourly_rain:
      return {"rainfall_24h": 0, "rainfall_48h": 0, "rainfall_72h": 0}

    # Last 24 hours (most recent 24 entries)
    rain_24h = sum(hourly_rain[-24:]) if len(hourly_rain) >= 24 else sum(hourly_rain)
    # Last 48 hours
    rain_48h = sum(hourly_rain[-48:]) if len(hourly_rain) >= 48 else sum(hourly_rain)
    # Last 72 hours
    rain_72h = sum(hourly_rain[-72:]) if len(hourly_rain) >= 72 else sum(hourly_rain)

    return {
      "rainfall_24h": round(rain_24h, 1),
      "rainfall_48h": round(rain_48h, 1),
      "rainfall_72h": round(rain_72h, 1),
      "timestamp": datetime.utcnow().isoformat()
    }

  # Synchronous wrapper for Celery tasks
  def get_rainfall_forecast_sync(self, lat: float, lon: float) -> Dict[str, Any]:
    import asyncio
    return asyncio.run(self.get_rainfall_forecast(lat, lon))