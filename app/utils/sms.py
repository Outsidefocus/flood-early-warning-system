import africastalking
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class SMSDispatcher:
  def __init__(self):
    if settings.africastalking_api_key:
      africastalking.initialize(
        username=settings.africastalking_username,
        api_key=settings.africastalking_api_key
      )
      self.sms = africastalking.SMS
      self.enabled = True
    else:
      self.enabled = False
      logger.warning("Africa's Talking API key not configured. SMS disabled.")

  def send_alert(self, phone_number: str, region_name: str, risk_level: str, message: str) -> dict:
    """
    Send flood alert SMS to a single recipient
    """
    if not self.enabled:
      logger.info(f"[MOCK SMS] To: {phone_number}, Region: {region_name}, Risk: {risk_level}, Msg: {message}")
      return {"status": "MOCKED", "recipient": phone_number}

    try:
      # Format message for SMS (concise)
      sms_text = f"FLOOD ALERT: {region_name} - {risk_level} Risk. {message[:120]}"

      response = self.sms.send(sms_text, [phone_number], sender_id=settings.africastalking_sender_id)

      logger.info(f"SMS sent to {phone_number}: {response}")
      return {"status": "SENT", "response": response}
    except Exception as e:
      logger.error(f"SMS failed for {phone_number}: {str(e)}")
      return {"status": "FAILED", "error": str(e)}

  def send_bulk_alerts(self, subscriptions: list, alert_data: dict) -> dict:
    """
    Send bulk alerts to multiple subscribers
    """
    results = {"sent": 0, "failed": 0, "details": []}

    for sub in subscriptions:
      result = self.send_alert(
        sub.phone_number,
        alert_data["region_name"],
        alert_data["risk_level"],
        alert_data["message"]
      )
      if result["status"] in ["SENT", "MOCKED"]:
        results["sent"] += 1
      else:
        results["failed"] += 1
      results["details"].append(result)

    return results


sms_dispatcher = SMSDispatcher()