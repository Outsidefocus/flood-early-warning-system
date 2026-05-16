#!/usr/bin/env python
"""
Download Digital Elevation Model (DEM) data for the country/region.
Uses OpenTopography or Copernicus GLO-30 API.
"""
import os
import sys
import requests
from pathlib import Path


def download_dem_for_region(min_lat, max_lat, min_lon, max_lon, output_path="data/dem/dem.tif"):
  """
  Download DEM data for bounding box.
  This is a placeholder - in production, use OpenTopography API or similar.
  """
  # Create directory
  Path(output_path).parent.mkdir(parents=True, exist_ok=True)

  # Example using OpenTopography API (requires API key)
  # api_key = os.getenv("OPENTOPOGRAPHY_API_KEY")
  # url = f"https://portal.opentopography.org/API/globaldem?demtype=SRTMGL3&south={min_lat}&north={max_lat}&west={min_lon}&east={max_lon}&outputFormat=GTiff&API_Key={api_key}"

  # For demo, we'll create a dummy file (in production, download real DEM)
  print(f"Downloading DEM for bounding box: {min_lat},{max_lat},{min_lon},{max_lon}")
  print("NOTE: In production, implement actual DEM download from OpenTopography or NASA Earthdata.")

  # Create a placeholder file
  with open(output_path, "wb") as f:
    f.write(b"Dummy DEM data - replace with real download")

  print(f"DEM saved to {output_path}")


if __name__ == "__main__":
  # Uganda bounding box (approx)
  download_dem_for_region(-1.5, 4.5, 29.5, 35.5)