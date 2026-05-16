from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Region, FloodRiskEvent
from app.schemas import FloodRiskResponse, RiskQueryParams
from app.utils.cache import get_cached_risk_data, cache_risk_data
from app.utils.geospatial import GeospatialAnalyzer
from app.utils.risk_engine import FloodRiskEngine
from typing import Optional
from datetime import datetime, timedelta

router = APIRouter(prefix="/flood-risk", tags=["Flood Risk"])


@router.get("/current", response_model=FloodRiskResponse)
async def get_current_risk(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    db: Session = Depends(get_db)
):
  """
  Get current flood risk for a specific location (latitude/longitude)
  """
  # Find region containing the point
  geospatial = GeospatialAnalyzer()
  region = geospatial.find_region_by_point(db, lat, lon)

  if not region:
    raise HTTPException(status_code=404, detail="Location not within monitored regions")

  # Check cache first
  cached_risk = get_cached_risk_data(region.id)
  if cached_risk:
    return FloodRiskResponse(
      region_id=region.id,
      region_name=region.name,
      district=region.district,
      risk_score=cached_risk["risk_score"],
      risk_level=cached_risk["risk_level"],
      rainfall_24h_mm=cached_risk.get("rainfall_24h"),
      soil_saturation_index=cached_risk.get("soil_saturation"),
      timestamp=datetime.now(),
      recommendation=cached_risk["recommendation"]
    )

  # Get latest risk event from database
  latest_risk = db.query(FloodRiskEvent).filter(
    FloodRiskEvent.region_id == region.id
  ).order_by(FloodRiskEvent.timestamp.desc()).first()

  if not latest_risk:
    raise HTTPException(status_code=404, detail="No risk data available for this region")

  return FloodRiskResponse(
    region_id=region.id,
    region_name=region.name,
    district=region.district,
    risk_score=latest_risk.risk_score,
    risk_level=latest_risk.risk_level,
    rainfall_24h_mm=latest_risk.rainfall_24h_mm,
    soil_saturation_index=latest_risk.soil_saturation_index,
    timestamp=latest_risk.timestamp,
    recommendation="Based on latest analysis" if latest_risk.risk_level == "LOW" else "Monitor local conditions"
  )


@router.get("/historical/{region_id}")
async def get_historical_risk(
    region_id: int,
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db)
):
  """
  Get historical flood risk data for a region (last N days)
  """
  cutoff_date = datetime.now() - timedelta(days=days)

  risks = db.query(FloodRiskEvent).filter(
    region_id == FloodRiskEvent.region_id,
    FloodRiskEvent.timestamp >= cutoff_date
  ).order_by(FloodRiskEvent.timestamp).all()

  return [
    {
      "timestamp": risk.timestamp,
      "risk_score": risk.risk_score,
      "risk_level": risk.risk_level,
      "rainfall_24h_mm": risk.rainfall_24h_mm
    }
    for risk in risks
  ]


@router.get("/region/{region_id}")
async def get_region_risk(
    region_id: int,
    db: Session = Depends(get_db)
):
  """
  Get current risk for a specific region by ID
  """
  region = db.query(Region).filter(Region.id == region_id).first()
  if not region:
    raise HTTPException(status_code=404, detail="Region not found")

  cached_risk = get_cached_risk_data(region_id)
  if cached_risk:
    return {
      "region_id": region.id,
      "region_name": region.name,
      "district": region.district,
      **cached_risk
    }

  latest_risk = db.query(FloodRiskEvent).filter(
    region_id == FloodRiskEvent.region_id
  ).order_by(FloodRiskEvent.timestamp.desc()).first()

  if not latest_risk:
    raise HTTPException(status_code=404, detail="No risk data available")

  return {
    "region_id": region.id,
    "region_name": region.name,
    "district": region.district,
    "risk_score": latest_risk.risk_score,
    "risk_level": latest_risk.risk_level,
    "timestamp": latest_risk.timestamp
  }