"""
CRUD operations for database models.
(Simplified – you can use direct SQLAlchemy queries in endpoints.)
"""
from sqlalchemy.orm import Session
from app import models, schemas

def get_region(db: Session, region_id: int):
    return db.query(models.Region).filter(region_id == models.Region.id).first()

def get_regions(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Region).offset(skip).limit(limit).all()

def create_alert(db: Session, alert: schemas.AlertResponse):
    db_alert = models.Alert(**alert.dict())
    db.add(db_alert)
    db.commit()
    db.refresh(db_alert)
    return db_alert