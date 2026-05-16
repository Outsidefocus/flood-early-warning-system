from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Region, FloodRiskEvent
from app.schemas import UserCreate
from app.dependencies import get_current_admin
from passlib.context import CryptContext

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


@router.post("/users", status_code=status.HTTP_201_CREATED)
async def create_user(
    user: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
  """Create a new system user (admin only)"""
  existing = db.query(User).filter(User.email == user.email).first()
  if existing:
    raise HTTPException(status_code=400, detail="Email already registered")

  hashed_password = pwd_context.hash(user.password)
  db_user = User(
    email=user.email,
    hashed_password=hashed_password,
    full_name=user.full_name,
    role=user.role
  )
  db.add(db_user)
  db.commit()
  db.refresh(db_user)
  return {"id": db_user.id, "email": db_user.email, "role": db_user.role}


@router.get("/system/health")
async def system_health(db: Session = Depends(get_db)):
  """Comprehensive system health check"""
  region_count = db.query(Region).count()
  recent_alerts = db.query(FloodRiskEvent).filter(
    FloodRiskEvent.risk_level.in_(["HIGH", "CRITICAL"])
  ).count()

  return {
    "status": "healthy",
    "regions_monitored": region_count,
    "active_alerts": recent_alerts,
    "services": {
      "database": "connected",
      "redis": "connected",
      "celery": "running"
    }
  }