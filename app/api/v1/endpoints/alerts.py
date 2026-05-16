from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import Alert, Region, Subscription
from app.schemas import AlertResponse, SubscriptionCreate, SubscriptionResponse
from app.utils.sms import sms_dispatcher
from datetime import datetime

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get("/", response_model=List[AlertResponse])
async def get_alerts(
    region_id: Optional[int] = Query(None),
    severity: Optional[str] = Query(None, regex="^(HIGH|CRITICAL)$"),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db)
):
  """
  Get recent alerts with optional filtering
  """
  query = db.query(Alert)

  if region_id:
    query = query.filter(region_id == Alert.region_id)
  if severity:
    query = query.filter(severity == Alert.severity)

  alerts = query.order_by(Alert.sent_at.desc()).limit(limit).all()

  # Join with region names
  result = []
  for alert in alerts:
    region = db.query(Region).filter(Region.id == alert.region_id).first()
    result.append(AlertResponse(
      id=alert.id,
      region_id=alert.region_id,
      region_name=region.name if region else "Unknown",
      severity=alert.severity,
      message=alert.message,
      sent_at=alert.sent_at,
      delivery_status=alert.delivery_status
    ))

  return result


@router.post("/subscribe", response_model=SubscriptionResponse)
async def subscribe_to_alerts(
    subscription: SubscriptionCreate,
    db: Session = Depends(get_db)
):
  """
  Subscribe a phone number to receive flood alerts for a specific region
  """
  # Verify region exists
  region = db.query(Region).filter(Region.id == subscription.region_id).first()
  if not region:
    raise HTTPException(status_code=404, detail="Region not found")

  # Check if subscription already exists
  existing = db.query(Subscription).filter(
    Subscription.phone_number == subscription.phone_number,
    Subscription.region_id == subscription.region_id
  ).first()

  if existing:
    # Reactivate if inactive
    if not existing.is_active:
      existing.is_active = True
      db.commit()
      db.refresh(existing)
    return SubscriptionResponse(
      id=existing.id,
      phone_number=existing.phone_number,
      region_id=existing.region_id,
      is_active=existing.is_active,
      created_at=existing.created_at
    )

  # Create new subscription
  new_sub = Subscription(
    phone_number=subscription.phone_number,
    region_id=subscription.region_id,
    language=subscription.language
  )
  db.add(new_sub)
  db.commit()
  db.refresh(new_sub)

  # Send confirmation SMS
  sms_dispatcher.send_alert(
    subscription.phone_number,
    region.name,
    "INFO",
    f"You've subscribed to flood alerts for {region.name}. You'll receive notifications during high flood risk."
  )

  return SubscriptionResponse(
    id=new_sub.id,
    phone_number=new_sub.phone_number,
    region_id=new_sub.region_id,
    is_active=new_sub.is_active,
    created_at=new_sub.created_at
  )


@router.delete("/unsubscribe/{subscription_id}")
async def unsubscribe(
    subscription_id: int,
    db: Session = Depends(get_db)
):
  """
  Unsubscribe from alerts (soft delete)
  """
  subscription = db.query(Subscription).filter(Subscription.id == subscription_id).first()
  if not subscription:
    raise HTTPException(status_code=404, detail="Subscription not found")

  subscription.is_active = False
  db.commit()

  return {"message": "Unsubscribed successfully"}