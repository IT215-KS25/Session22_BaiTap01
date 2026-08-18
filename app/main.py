from datetime import datetime, timezone

import jwt
from fastapi import FastAPI, Depends, Header, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.schemas import RegisterRequest, LoginRequest
from app.services.auth_service import register_user, login_user
from app.security import decode_access_token

Base.metadata.create_all(bind=engine)

app = FastAPI(title="DevConnect Auth")


def envelope(success: bool, status_code: int, message: str, data=None, error=None):
    return {
        "success": success,
        "status_code": status_code,
        "message": message,
        "data": data,
        "error": error,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    body = envelope(False, exc.status_code, "Request failed", error=exc.detail)
    return JSONResponse(status_code=exc.status_code, content=body)


@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exc: RequestValidationError):
    body = envelope(False, 422, "Validation error", error=jsonable_encoder(exc.errors()))
    return JSONResponse(status_code=422, content=body)


@app.exception_handler(Exception)
def generic_exception_handler(request: Request, exc: Exception):
    body = envelope(False, 500, "Internal server error", error=str(exc))
    return JSONResponse(status_code=500, content=body)


@app.post("/api/register", status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    user = register_user(db, payload.model_dump())
    return envelope(True, 201, "Register successful", data={"username": user.username})


@app.post("/api/login", status_code=200)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    token = login_user(db, payload.model_dump())
    return envelope(True, 200, "Login successful", data={"access_token": token, "token_type": "bearer"})


@app.get("/api/profile", status_code=200)
def profile(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")

    token = authorization.removeprefix("Bearer ").strip()

    try:
        payload = decode_access_token(token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

    username = payload["sub"]
    return envelope(True, 200, f"Welcome, {username}!")
