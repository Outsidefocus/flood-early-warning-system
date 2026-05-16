import numpy as np
from typing import Dict, Tuple
from math import exp


class FloodRiskEngine:
  """
  Advanced flood risk calculation engine combining multiple factors:
  - Rainfall intensity (short-term and cumulative)
  - Soil saturation (antecedent precipitation index)
  - Terrain characteristics (slope, elevation)
  - Proximity to water bodies
  - Historical flood frequency
  """

  @staticmethod
  def calculate_risk_score(
      rainfall_24h_mm: float,
      rainfall_72h_mm: float,
      soil_moisture_index: float,
      base_risk_factor: float,
      slope_deg: float,
      distance_to_water_km: float
  ) -> Dict:
    """
    Calculate comprehensive flood risk score (0-100)
    """
    # 1. Rainfall impact factor (0-1)
    rainfall_factor = min(1.0, (rainfall_24h_mm / 100) + (rainfall_72h_mm / 200))

    # 2. Soil saturation factor (0-1)
    soil_factor = soil_moisture_index

    # 3. Terrain vulnerability (inverse relationship with slope)
    terrain_factor = max(0, min(1, 1 - (slope_deg / 30)))

    # 4. Proximity to water (closer = higher risk)
    proximity_factor = max(0, min(1, 1 - (distance_to_water_km / 5)))

    # Weighted combination
    weighted_risk = (
                        rainfall_factor * 0.35 +
                        soil_factor * 0.25 +
                        terrain_factor * 0.20 +
                        proximity_factor * 0.20
                    ) * base_risk_factor

    # Scale to 0-100
    risk_score = weighted_risk * 100

    # Apply non-linear transformation for better sensitivity at high ranges
    if risk_score > 60:
      risk_score = 60 + (risk_score - 60) ** 1.2

    risk_score = min(100, max(0, risk_score))

    # Determine risk level
    if risk_score >= 80:
      risk_level = "CRITICAL"
      recommendation = "Immediate evacuation required. Emergency services dispatched."
    elif risk_score >= 60:
      risk_level = "HIGH"
      recommendation = "Prepare for flooding. Move to higher ground."
    elif risk_score >= 30:
      risk_level = "MEDIUM"
      recommendation = "Monitor water levels. Stay informed."
    else:
      risk_level = "LOW"
      recommendation = "Normal conditions. Routine monitoring ongoing."

    return {
      "risk_score": round(risk_score, 2),
      "risk_level": risk_level,
      "recommendation": recommendation,
      "components": {
        "rainfall_factor": round(rainfall_factor, 3),
        "soil_factor": round(soil_factor, 3),
        "terrain_factor": round(terrain_factor, 3),
        "proximity_factor": round(proximity_factor, 3)
      }
    }

  @staticmethod
  def calculate_soil_saturation(
      recent_rainfall: list,
      decay_constant: float = 0.8
  ) -> float:
    """
    Calculate soil saturation index using exponential decay
    recent_rainfall: list of (hours_ago, rainfall_mm)
    """
    saturation = 0.0
    for hours_ago, rainfall in recent_rainfall:
      weight = decay_constant ** (hours_ago / 24)
      saturation += rainfall * weight

    # Normalize to 0-1 (assuming max saturation at 150mm)
    return min(1.0, saturation / 150)

  @staticmethod
  def calculate_flash_flood_potential(
      rainfall_intensity_mm_per_hour: float,
      slope_deg: float,
      urbanization_factor: float = 0.5
  ) -> float:
    """
    Calculate flash flood potential (0-100)
    Higher intensity + steeper slopes + urbanization = higher flash flood risk
    """
    intensity_factor = min(1.0, rainfall_intensity_mm_per_hour / 50)
    slope_factor = min(1.0, slope_deg / 15)

    flash_risk = (intensity_factor * 0.6 + slope_factor * 0.4) * (1 + urbanization_factor)
    return min(100, flash_risk * 100)