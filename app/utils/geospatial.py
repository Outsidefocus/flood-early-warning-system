import geopandas as gpd
import rasterio
from rasterio.mask import mask
from shapely.geometry import Point, Polygon
from sqlalchemy.orm import Session
import numpy as np
from app.models import Region
from geoalchemy2.shape import to_shape


class GeospatialAnalyzer:
  """Handles all geospatial operations including DEM analysis and region queries"""

  def __init__(self, dem_path: str = "/app/data/dem/dem.tif"):
    self.dem_path = dem_path

  def find_region_by_point(self, db: Session, lat: float, lon: float) -> Region:
    """Find which region contains the given coordinates"""
    point = f"POINT({lon} {lat})"
    region = db.query(Region).filter(
      func.ST_Within(func.ST_GeomFromText(point, 4326), Region.geometry)
    ).first()
    return region

  def get_region_centroid(self, region: Region) -> tuple:
    """Get centroid coordinates of a region"""
    geom = to_shape(region.geometry)
    centroid = geom.centroid
    return (centroid.y, centroid.x)

  def calculate_slope_from_dem(self, geometry: Polygon) -> float:
    """Calculate average slope within a polygon area from DEM"""
    try:
      with rasterio.open(self.dem_path) as src:
        out_image, out_transform = mask(src, [geometry], crop=True)
        elevation_data = out_image[0]

        # Calculate slope using gradient
        y, x = np.gradient(elevation_data)
        slope = np.arctan(np.sqrt(x ** 2 + y ** 2)) * (180 / np.pi)
        avg_slope = np.mean(slope[np.isfinite(slope)])

        return float(avg_slope)
    except Exception as e:
      print(f"Error calculating slope: {e}")
      return 5.0  # Default moderate slope

  def calculate_distance_to_water(self, geometry: Polygon, water_bodies_gdf: gpd.GeoDataFrame) -> float:
    """Calculate minimum distance from region to nearest water body"""
    try:
      min_distance = float('inf')
      region_centroid = geometry.centroid

      for _, water_body in water_bodies_gdf.iterrows():
        distance = region_centroid.distance(water_body.geometry)
        if distance < min_distance:
          min_distance = distance

      # Convert to kilometers (assuming degrees to km approximation)
      distance_km = min_distance * 111
      return distance_km
    except:
      return 2.0  # Default 2km distance

  def update_region_risk_factors(self, db: Session):
    """Update static risk factors for all regions based on DEM and water bodies"""
    # Load water bodies data (would be pre-processed)
    try:
      water_bodies = gpd.read_file("/app/data/waterways/water_bodies.geojson")
    except:
      water_bodies = gpd.GeoDataFrame()

    regions = db.query(Region).all()

    for region in regions:
      geom = to_shape(region.geometry)

      # Calculate slope
      slope = self.calculate_slope_from_dem(geom)
      region.avg_slope_deg = slope

      # Calculate distance to water
      if not water_bodies.empty:
        distance = self.calculate_distance_to_water(geom, water_bodies)
        region.distance_to_water_km = distance

      # Calculate base risk factor (inverse of slope + proximity)
      terrain_risk = max(0, min(1, 1 - (slope / 30)))
      proximity_risk = max(0, min(1, 1 - (distance / 5)))
      region.base_risk_factor = (terrain_risk * 0.6 + proximity_risk * 0.4)

      db.add(region)

    db.commit()