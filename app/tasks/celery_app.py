from celery import Celery
from app.config import settings

celery_app = Celery(
  "flood_early_warning",
  broker=settings.celery_broker_url,
  backend=settings.celery_result_backend,
  include=[
    "app.tasks.data_ingestion",
    "app.tasks.risk_analysis",
    "app.tasks.alert_dispatcher"
  ]
)

celery_app.conf.update(
  task_serializer="json",
  accept_content=["json"],
  result_serializer="json",
  timezone="Africa/Nairobi",
  enable_utc=True,
  task_track_started=True,
  task_time_limit=30 * 60,  # 30 minutes
  task_soft_time_limit=25 * 60,
  worker_prefetch_multiplier=1,
  task_acks_late=True,

  # Periodic tasks schedule
  beat_schedule={
    "fetch-weather-data-every-3h": {
      "task": "app.tasks.data_ingestion.fetch_weather_data",
      "schedule": 10800.0,  # 3 hours
      "options": {"expires": 5400.0}
    },
    "compute-flood-risk-every-3h": {
      "task": "app.tasks.risk_analysis.compute_regional_risk",
      "schedule": 10800.0,
      "options": {"expires": 5400.0}
    },
    "send-alerts-every-hour": {
      "task": "app.tasks.alert_dispatcher.process_pending_alerts",
      "schedule": 3600.0,  # 1 hour
      "options": {"expires": 1800.0}
    }
  }
)