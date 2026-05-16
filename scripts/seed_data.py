#!/usr/bin/env python
"""
Seed additional data: historical flood events, sample subscriptions, users.
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import HistoricalFloodData, Subscription, User
from passlib.context import CryptContext
from datetime import datetime, timedelta

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def seed_historical_floods(db: Session):
    """Add sample historical flood events"""
    floods = [
        {"region_id": 1, "event_date": datetime(2023, 5, 15), "flood_extent_km2": 2.5, "affected_population": 5000},
        {"region_id": 1, "event_date": datetime(2022, 11, 3), "flood_extent_km2": 1.8, "affected_population": 3200},
        {"region_id": 2, "event_date": datetime(2023, 4, 20), "flood_extent_km2": 3.2, "affected_population": 12000},
    ]
    for flood in floods:
        existing = db.query(HistoricalFloodData).filter_by(
            region_id=flood["region_id"],
            event_date=flood["event_date"]
        ).first()
        if not existing:
            db.add(HistoricalFloodData(**flood))
    db.commit()
    print("Seeded historical flood data.")

def seed_subscriptions(db: Session):
    """Add sample alert subscriptions"""
    subs = [
        {"phone_number": "+256712345678", "region_id": 1, "is_active": True},
        {"phone_number": "+256765432109", "region_id": 2, "is_active": True},
    ]
    for sub in subs:
        existing = db.query(Subscription).filter_by(
            phone_number=sub["phone_number"],
            region_id=sub["region_id"]
        ).first()
        if not existing:
            db.add(Subscription(**sub))
    db.commit()
    print("Seeded subscriptions.")

def seed_admin_user(db: Session):
    """Create admin user if not exists"""
    admin_email = "admin@floodwarning.gov"
    user = db.query(User).filter(User.email == admin_email).first()
    if not user:
        hashed = pwd_context.hash("Admin123!")
        admin = User(
            email=admin_email,
            hashed_password=hashed,
            full_name="System Administrator",
            role="admin",
            is_active=True
        )
        db.add(admin)
        db.commit()
        print("Created admin user: admin@floodwarning.gov / Admin123!")
    else:
        print("Admin user already exists.")

def main():
    db = SessionLocal()
    try:
        seed_historical_floods(db)
        seed_subscriptions(db)
        seed_admin_user(db)
        print("Database seeding completed.")
    finally:
        db.close()

if __name__ == "__main__":
    main()