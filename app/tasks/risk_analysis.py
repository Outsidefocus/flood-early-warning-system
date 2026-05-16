from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Region, FloodRiskEvent, Alert
from app.utils.risk_engine import FloodRiskEngine
from app.utils.cache import get_cached_weather_data, cache_risk_data
from app.tasks.celery_app import celery_app
from app.utils.geospatial import GeospatialAnalyzer
from geoalchemy2.shape import to_shape
import logging

logger = logging.getLogger(__name__)


@celery_app.task(name="app.tasks.risk_analysis.compute_regional_risk")
def compute_regional_risk():
  """
  Compute flood risk scores for all regions based on latest weather data
  and static risk factors
  """
  logger.info("Starting regional flood risk computation")
  db = SessionLocal()

  try:
    regions = db.query(Region).all()
    results = []

    for region in regions:
      # Get cached weather data
      weather_data = get_cached_weather_data(region.id)

      if not weather_data:
        logger.warning(f"No weather data for region {region.id}, skipping")
        continue

      # Get region geometry for terrain analysis
      geom = to_shape(region.geometry)
      centroid = geom.centroid

      # Calculate soil saturation based on recent rainfall
      recent_rainfall = [
        (24, weather_data.get("rainfall_24h", 0)),
        (48, weather_data.get("rainfall_48h", 0)),
        (72, weather_data.get("rainfall_72h", 0))
      ]
      soil_saturation = FloodRiskEngine.calculate_soil_saturation(recent_rainfall)

      # Compute risk score
      risk_result = FloodRiskEngine.calculate_risk_score(
        rainfall_24h_mm=weather_data.get("rainfall_24h", 0),
        rainfall_72h_mm=weather_data.get("rainfall_72h", 0),
        soil_moisture_index=soil_saturation,
        base_risk_factor=region.base_risk_factor,
        slope_deg=region.avg_slope_deg or 5.0,
        distance_to_water_km=region.distance_to_water_km or 2.0
      )

      # Store risk event in database
      risk_event = FloodRiskEvent(
        region_id=region.id,
        risk_score=risk_result["risk_score"],
        risk_level=risk_result["risk_level"],
        rainfall_24h_mm=weather_data.get("rainfall_24h"),
        rainfall_72h_mm=weather_data.get("rainfall_72h"),
        soil_saturation_index=soil_saturation
      )
      db.add(risk_event)
      db.flush()

      # Cache current risk for fast API access
      cache_risk_data(region.id, risk_result)

      # Create alert if risk is HIGH or CRITICAL
      if risk_result["risk_level"] in ["HIGH", "CRITICAL"]:
        alert = Alert(
          region_id=region.id,
          risk_event_id=risk_event.id,
          severity=risk_result["risk_level"],
          message=risk_result["recommendation"],
          delivery_status="PENDING"
        )
        db.add(alert)

      results.append({
        "region_id": region.id,
        "region_name": region.name,
        "risk_level": risk_result["risk_level"],
        "risk_score": risk_result["risk_score"]
      })

      logger.info(f"Risk computed for {region.name}: {risk_result['risk_level']}")

    db.commit()
    return {"status": "SUCCESS", "regions_processed": len(results), "results": results}

  except Exception as e:
    logger.error(f"Risk computation failed: {str(e)}")
    db.rollback()
    return {"status": "FAILED", "error": str(e)}
  finally:
    db.close()