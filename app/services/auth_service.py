from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models import User
from app.security import hash_password, verify_password, create_access_token


def register_user(db: Session, data: dict) -> User:
    existing_user = db.query(User).filter(User.username == data["username"]).first()
    if existing_user:
        raise HTTPException(status_code=409, detail="Username already exists")

    new_user = User(
        username=data["username"],
        hashed_password=hash_password(data["password"]),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


def login_user(db: Session, data: dict) -> str:
    user = db.query(User).filter(User.username == data["username"]).first()
    if not user or not verify_password(data["password"], user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    return create_access_token(user.username)
