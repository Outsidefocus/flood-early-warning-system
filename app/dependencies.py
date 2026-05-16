from typing import Any

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.config import settings

security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> type[User]:
  """Validate JWT token and return current user"""
  token = credentials.credentials
  try:
    payload = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
    user_email: str = payload.get("sub")
    if user_email is None:
      raise HTTPException(status_code=401, detail="Invalid token")
  except JWTError:
    raise HTTPException(status_code=401, detail="Invalid token")

  user = db.query(User).filter(user_email == User.email).first()
  if user is None:
    raise HTTPException(status_code=401, detail="User not found")
  return user


def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
  """Ensure current user has admin role"""
  if current_user.role != "admin":
    raise HTTPException(status_code=403, detail="Admin privileges required")
  return current_user