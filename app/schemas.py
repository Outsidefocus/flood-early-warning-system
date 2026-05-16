from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class RegionBase(BaseModel):
  name: str
  district: str
  population: Optional[int] = None
  area_km2: Optional[float] = None


class RegionCreate(RegionBase):
  pass


class RegionResponse(RegionBase):
  id: int
  base_risk_factor: float
  avg_elevation_m: Optional[float]
  created_at: datetime

  class Config:
    from_attributes = True


class FloodRiskResponse(BaseModel):
  region_id: int
  region_name: str
  district: str
  risk_score: float
  risk_level: str  # Low, Medium, High, Critical
  rainfall_24h_mm: Optional[float]
  soil_saturation_index: Optional[float]
  timestamp: datetime
  recommendation: str


class AlertResponse(BaseModel):
  id: int
  region_id: int
  region_name: str
  severity: str
  message: str
  sent_at: datetime
  delivery_status: str


class SubscriptionCreate(BaseModel):
  phone_number: str
  region_id: int
  language: str = "en"


class SubscriptionResponse(BaseModel):
  id: int
  phone_number: str
  region_id: int
  is_active: bool
  created_at: datetime


class RiskQueryParams(BaseModel):
  lat: float = Field(..., ge=-90, le=90)
  lon: float = Field(..., ge=-180, le=180)


class Token(BaseModel):
  access_token: str
  token_type: str


class UserCreate(BaseModel):
  email: str
  password: str
  full_name: str
  role: str = "government"