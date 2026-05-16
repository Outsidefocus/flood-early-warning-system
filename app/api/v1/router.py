from fastapi import APIRouter
from app.api.v1.endpoints import flood_risk, alerts, regions, admin

api_router = APIRouter()

api_router.include_router(flood_risk.router, prefix="/flood-risk", tags=["Flood Risk"])
api_router.include_router(alerts.router, prefix="/alerts", tags=["Alerts"])
api_router.include_router(regions.router, prefix="/regions", tags=["Regions"])
api_router.include_router(admin.router, prefix="/admin", tags=["Admin"])