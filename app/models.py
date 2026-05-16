from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, Index, ForeignKey
from sqlalchemy.sql import func
from geoalchemy2 import Geometry
from app.database import Base


class Region(Base):
  __tablename__ = "regions"

  id = Column(Integer, primary_key=True, index=True)
  name = Column(String(100), nullable=False)
  district = Column(String(100), nullable=False)
  population = Column(Integer)
  area_km2 = Column(Float)

  # Geospatial data
  geometry = Column(Geometry('POLYGON', srid=4326))
  centroid = Column(Geometry('POINT', srid=4326))

  # Risk factors (pre-computed static)
  base_risk_factor = Column(Float, default=0.5)  # 0-1 based on terrain
  avg_elevation_m = Column(Float)
  avg_slope_deg = Column(Float)
  distance_to_water_km = Column(Float)

  created_at = Column(DateTime(timezone=True), server_default=func.now())
  updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class FloodRiskEvent(Base):
  __tablename__ = "flood_risk_events"
  __table_args__ = (
    Index('idx_risk_region_time', 'region_id', 'timestamp'),
  )

  id = Column(Integer, primary_key=True, index=True)
  region_id = Column(Integer, ForeignKey('regions.id'), nullable=False)

  risk_score = Column(Float, nullable=False)  # 0-100
  risk_level = Column(String(20), nullable=False)  # Low, Medium, High, Critical

  # Contributing factors
  rainfall_24h_mm = Column(Float)
  rainfall_72h_mm = Column(Float)
  soil_saturation_index = Column(Float)  # 0-1
  river_discharge_cms = Column(Float)  # Optional
  water_level_m = Column(Float)  # Optional

  timestamp = Column(DateTime(timezone=True), server_default=func.now())
  forecast_hours = Column(Integer, default=0)  # 0 for current, >0 for forecast


class Alert(Base):
  __tablename__ = "alerts"

  id = Column(Integer, primary_key=True, index=True)
  region_id = Column(Integer, ForeignKey('regions.id'), nullable=False)
  risk_event_id = Column(Integer, ForeignKey('flood_risk_events.id'), nullable=False)

  alert_type = Column(String(50), default="FLOOD_WARNING")
  severity = Column(String(20), nullable=False)  # High, Critical
  message = Column(Text, nullable=False)

  sent_at = Column(DateTime(timezone=True), server_default=func.now())
  delivery_status = Column(String(20), default="PENDING")  # PENDING, SENT, FAILED
  recipients_count = Column(Integer, default=0)


class Subscription(Base):
  __tablename__ = "subscriptions"

  id = Column(Integer, primary_key=True, index=True)
  phone_number = Column(String(20), nullable=False, index=True)
  region_id = Column(Integer, ForeignKey('regions.id'), nullable=False)
  is_active = Column(Boolean, default=True)

  # Preferred language and channels
  language = Column(String(10), default="en")
  sms_enabled = Column(Boolean, default=True)

  created_at = Column(DateTime(timezone=True), server_default=func.now())
  last_alert_at = Column(DateTime(timezone=True))


class HistoricalFloodData(Base):
  __tablename__ = "historical_flood_data"

  id = Column(Integer, primary_key=True, index=True)
  region_id = Column(Integer, ForeignKey('regions.id'), nullable=False)
  event_date = Column(DateTime(timezone=True), nullable=False)
  flood_extent_km2 = Column(Float)
  affected_population = Column(Integer)
  damage_estimate_usd = Column(Float)

  # Source and reliability
  data_source = Column(String(100))
  reliability_score = Column(Float, default=0.8)

  recorded_at = Column(DateTime(timezone=True), server_default=func.now())


class User(Base):
  __tablename__ = "users"

  id = Column(Integer, primary_key=True, index=True)
  email = Column(String(100), unique=True, index=True, nullable=False)
  hashed_password = Column(String(200), nullable=False)
  full_name = Column(String(100))
  role = Column(String(50), default="government")  # admin, government, emergency

  is_active = Column(Boolean, default=True)
  created_at = Column(DateTime(timezone=True), server_default=func.now())