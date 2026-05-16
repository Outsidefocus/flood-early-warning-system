#!/usr/bin/env python
"""
Initialize regions in the database with geospatial boundaries.
This script loads GeoJSON polygons for each region and stores them in PostGIS.
"""
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models import Region, Base
from geoalchemy2 import Geometry
from geoalchemy2.shape import from_shape
from shapely.geometry import Polygon, Point
import json

# Sample region data (replace with actual GeoJSON file for your country)
SAMPLE_REGIONS = [
  {
    "name": "Kampala Central",
    "district": "Kampala",
    "population": 350000,
    "area_km2": 12.5,
    "boundary": [[32.57, 0.31], [32.59, 0.31], [32.59, 0.33], [32.57, 0.33], [32.57, 0.31]],
    "centroid": [32.58, 0.32],
    "avg_elevation_m": 1190,
    "distance_to_water_km": 1.2
  },
  {
    "name": "Entebbe",
    "district": "Wakiso",
    "population": 70000,
    "area_km2": 8.0,
    "boundary": [[32.45, 0.05], [32.48, 0.05], [32.48, 0.07], [32.45, 0.07], [32.45, 0.05]],
    "centroid": [32.465, 0.06],
    "avg_elevation_m": 1180,
    "distance_to_water_km": 0.5
  }
]


def init_regions():
  print("Creating tables...")
  Base.metadata.create_all(bind=engine)

  db = SessionLocal()
  try:
    # Clear existing regions (optional)
    db.query(Region).delete()

    for reg_data in SAMPLE_REGIONS:
      # Create polygon
      polygon = Polygon(reg_data["boundary"])
      point = Point(reg_data["centroid"])

      region = Region(
        name=reg_data["name"],
        district=reg_data["district"],
        population=reg_data["population"],
        area_km2=reg_data["area_km2"],
        geometry=from_shape(polygon, srid=4326),
        centroid=from_shape(point, srid=4326),
        avg_elevation_m=reg_data["avg_elevation_m"],
        distance_to_water_km=reg_data["distance_to_water_km"],
        base_risk_factor=0.6  # Will be updated by geospatial analyzer
      )
      db.add(region)

    db.commit()
    print(f"Initialized {len(SAMPLE_REGIONS)} regions.")

    # Optionally run geospatial analyzer to update risk factors
    from app.utils.geospatial import GeospatialAnalyzer
    analyzer = GeospatialAnalyzer()
    analyzer.update_region_risk_factors(db)
    print("Updated region risk factors using DEM.")

  finally:
    db.close()


if __name__ == "__main__":
  init_regions()