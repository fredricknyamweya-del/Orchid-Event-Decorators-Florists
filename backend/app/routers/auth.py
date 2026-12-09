from datetime import datetime, timedelta, timezone
import hmac

import bcrypt
import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, EmailStr

from app.core.config import ADMIN_EMAIL, ADMIN_PASSWORD_HASH, SECRET_KEY

router = APIRouter(prefix="/api/auth", tags=["admin authentication"])
bearer = HTTPBearer(auto_error=False)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


def require_admin(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> str:
    if not credentials or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sign in required.")
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=["HS256"])
        subject = payload.get("sub")
        if subject != ADMIN_EMAIL:
            raise ValueError("Invalid token subject")
        return subject
    except (jwt.PyJWTError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session expired. Sign in again.")


@router.post("/login", response_model=LoginResponse)
def login(request: LoginRequest):
    email_matches = hmac.compare_digest(request.email.lower(), ADMIN_EMAIL.lower())
    try:
        password_matches = bcrypt.checkpw(
            request.password.encode("utf-8"), ADMIN_PASSWORD_HASH.encode("utf-8")
        )
    except ValueError:
        password_matches = False

    if not email_matches or not password_matches:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="The email or password is incorrect.",
        )

    token = jwt.encode(
        {
            "sub": ADMIN_EMAIL,
            "exp": datetime.now(timezone.utc) + timedelta(hours=8),
        },
        SECRET_KEY,
        algorithm="HS256",
    )
    return LoginResponse(access_token=token)


@router.get("/me")
def current_admin(admin: str = Depends(require_admin)):
    return {"email": admin}