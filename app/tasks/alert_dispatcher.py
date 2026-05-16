from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Alert, Subscription, Region
from app.utils.sms import sms_dispatcher
from app.tasks.celery_app import celery_app
import logging

logger = logging.getLogger(__name__)


@celery_app.task(name="app.tasks.alert_dispatcher.process_pending_alerts")
def process_pending_alerts():
  """
  Process pending alerts and send SMS notifications to subscribed users
  """
  logger.info("Processing pending alerts")
  db = SessionLocal()

  try:
    pending_alerts = db.query(Alert).filter(
      Alert.delivery_status == "PENDING"
    ).all()

    for alert in pending_alerts:
      # Get region details
      region = db.query(Region).filter(Region.id == alert.region_id).first()
      if not region:
        continue

      # Get active subscriptions for this region
      subscriptions = db.query(Subscription).filter(
        Subscription.region_id == alert.region_id,
        Subscription.is_active == True,
        Subscription.sms_enabled == True
      ).all()

      if not subscriptions:
        logger.info(f"No subscriptions for region {region.id}, marking alert as sent")
        alert.delivery_status = "SENT"
        alert.recipients_count = 0
        db.commit()
        continue

      # Prepare alert data
      alert_data = {
        "region_name": region.name,
        "risk_level": alert.severity,
        "message": alert.message
      }

      # Send SMS to all subscribers
      result = sms_dispatcher.send_bulk_alerts(subscriptions, alert_data)

      # Update alert status
      alert.delivery_status = "SENT" if result["sent"] > 0 else "FAILED"
      alert.recipients_count = result["sent"]
      db.commit()

      logger.info(f"Alert {alert.id} sent to {result['sent']} recipients")

    return {"status": "SUCCESS", "alerts_processed": len(pending_alerts)}

  except Exception as e:
    logger.error(f"Alert processing failed: {str(e)}")
    return {"status": "FAILED", "error": str(e)}
  finally:
    db.close()