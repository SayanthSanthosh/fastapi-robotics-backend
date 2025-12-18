from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import or_

from database import SessionLocal, engine
import models

# ----------------------------
# CREATE TABLES
# ----------------------------
models.Base.metadata.create_all(bind=engine)

# ----------------------------
# FASTAPI APP
# ----------------------------
app = FastAPI(title="User CRUD API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # OK for dev / APK
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------------
# DB DEPENDENCY
# ----------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ----------------------------
# SCHEMAS
# ----------------------------
class UserIn(BaseModel):
    name: str
    email: str
    phone: str
    age: Optional[int] = None
    city: Optional[str] = None

class UserOut(UserIn):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class PaginatedUsers(BaseModel):
    total_records: int
    page_size: int
    users: List[UserOut]

# ----------------------------
# GET USERS (PAGINATION + SEARCH)
# ----------------------------
@app.get("/users", response_model=PaginatedUsers)
def get_users(
    limit: int = Query(20, ge=1),
    offset: int = Query(0, ge=0),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(models.User)

    if search:
        search_value = f"%{search.strip()}%"
        query = query.filter(
            or_(
                models.User.name.ilike(search_value),
                models.User.email.ilike(search_value),
                models.User.phone.ilike(search_value),
                models.User.city.ilike(search_value),
            )
        )

    total_records = query.count()

    users = (
        query
        .order_by(models.User.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return {
        "total_records": total_records,
        "page_size": len(users),
        "users": users,
    }

# ----------------------------
# CREATE USER
# ----------------------------
@app.post("/users", response_model=UserOut, status_code=201)
def create_user(user: UserIn, db: Session = Depends(get_db)):
    new_user = models.User(**user.dict())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

# ----------------------------
# UPDATE USER
# ----------------------------
@app.put("/users/{user_id}", response_model=UserOut)
def update_user(user_id: int, data: UserIn, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.id == user_id).first()

    if not existing:
        raise HTTPException(status_code=404, detail="User not found")

    for key, value in data.dict().items():
        setattr(existing, key, value)

    db.commit()
    db.refresh(existing)
    return existing

# ----------------------------
# DELETE USER
# ----------------------------
@app.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.id == user_id).first()

    if not existing:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(existing)
    db.commit()
    return {"message": "User deleted successfully"}
