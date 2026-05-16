from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from app.database import engine, Base
from app.api.v1.router import api_router
from app.config import settings
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create tables
Base.metadata.create_all(bind=engine)

# Rate limiting
limiter = Limiter(key_func=get_remote_address)
app = FastAPI(
    title="Flood & Disaster Early Warning System",
    description="Satellite-powered backend for real-time flood monitoring and alerts",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Include routers
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
@limiter.limit("100/minute")
async def root(request):
    return {
        "system": "Flood & Disaster Early Warning System",
        "status": "operational",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/api/docs",
            "flood_risk": "/api/v1/flood-risk/current",
            "alerts": "/api/v1/alerts",
            "regions": "/api/v1/regions"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": "2024-01-01T00:00:00Z"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)