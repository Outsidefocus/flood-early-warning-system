from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
  # Database
  database_url: str
  postgres_user: str
  postgres_password: str
  postgres_db: str

  # Redis
  redis_url: str

  # Celery
  celery_broker_url: str
  celery_result_backend: str

  # Security
  secret_key: str
  jwt_algorithm: str = "HS256"
  access_token_expire_minutes: int = 30

  # SMS
  africastalking_username: str = "sandbox"
  africastalking_api_key: Optional[str] = None
  africastalking_sender_id: str = "FLODWARN"

  # External APIs
  open_meteo_base_url: str = "https://api.open-meteo.com/v1"
  nasa_power_base_url: str = "https://power.larc.nasa.gov/api"

  # System config
  risk_update_interval_hours: int = 3
  alert_threshold_high: int = 60
  alert_threshold_critical: int = 80

  class Config:
    env_file = ".env"
    case_sensitive = False


settings = Settings()