from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import Region
from app.schemas import RegionResponse

router = APIRouter()


@router.get("/", response_model=List[RegionResponse])
async def list_regions(
    district: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db)
):
  """List all monitored regions with optional district filter"""
  query = db.query(Region)
  if district:
    query = query.filter(district == Region.district)
  regions = query.offset(skip).limit(limit).all()
  return regions


@router.get("/{region_id}", response_model=RegionResponse)
async def get_region(region_id: int, db: Session = Depends(get_db)):
  """Get detailed information for a specific region"""
  region = db.query(Region).filter(region_id == Region.id).first()
  if not region:
    raise HTTPException(status_code=404, detail="Region not found")
  return region


@router.get("/{region_id}/stats")
async def get_region_stats(region_id: int, db: Session = Depends(get_db)):
  """Get statistics for a region (population, area, risk factors)"""
  region = db.query(Region).filter(region_id == Region.id).first()
  if not region:
    raise HTTPException(status_code=404, detail="Region not found")

  return {
    "id": region.id,
    "name": region.name,
    "district": region.district,
    "population": region.population,
    "area_km2": region.area_km2,
    "base_risk_factor": region.base_risk_factor,
    "avg_elevation_m": region.avg_elevation_m,
    "avg_slope_deg": region.avg_slope_deg,
    "distance_to_water_km": region.distance_to_water_km
  }