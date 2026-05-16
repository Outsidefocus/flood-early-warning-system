import httpx
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Region
from app.tasks.celery_app import celery_app
from app.services.weather_service import WeatherService
import logging

logger = logging.getLogger(__name__)


@celery_app.task(name="app.tasks.data_ingestion.fetch_weather_data")
def fetch_weather_data():
  """
  Fetch real-time weather data (rainfall, temperature) from Open-Meteo API
  for all regions and store in cache/database
  """
  logger.info("Starting weather data ingestion")
  db = SessionLocal()

  try:
    weather_service = WeatherService()
    regions = db.query(Region).all()

    for region in regions:
      # Get region centroid for weather data
      from geoalchemy2.shape import to_shape
      centroid = to_shape(region.centroid)
      lat, lon = centroid.y, centroid.x

      # Fetch rainfall data
      rainfall_data = weather_service.get_rainfall_forecast(lat, lon)

      # Store in Redis for fast access
      from app.utils.cache import cache_weather_data
      cache_weather_data(region.id, rainfall_data)

      logger.info(f"Weather data fetched for region {region.id}: {rainfall_data}")

    return {"status": "SUCCESS", "regions_processed": len(regions)}

  except Exception as e:
    logger.error(f"Weather ingestion failed: {str(e)}")
    return {"status": "FAILED", "error": str(e)}
  finally:
    db.close()


@celery_app.task(name="app.tasks.data_ingestion.fetch_satellite_data")
def fetch_satellite_data():
  """
  Fetch satellite-derived data (soil moisture, vegetation indices)
  from NASA POWER or other sources
  """
  logger.info("Fetching satellite data")
  # Implementation for satellite data ingestion
  # Would integrate with NASA POWER API or Earth Engine
  return {"status": "SUCCESS"}