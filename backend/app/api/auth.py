from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password, create_access_token
from app.db.session import get_db
from app.db import models

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register")
def register(email: str, password: str, name: str, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == email).first():
        raise HTTPException(400, "email already registered")
    u = models.User(email=email, password_hash=hash_password(password), name=name)
    db.add(u)
    db.commit()
    db.refresh(u)
    return {"id": u.id, "email": u.email, "name": u.name}


@router.post("/login")
def login(email: str, password: str, db: Session = Depends(get_db)):
    u = db.query(models.User).filter(models.User.email == email).first()
    if not u or not verify_password(password, u.password_hash):
        raise HTTPException(401, "invalid credentials")
    token = create_access_token(u.id)
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me")
def me():
    return {"status": "implement auth middleware"}
