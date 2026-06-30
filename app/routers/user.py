from app.user_role import UserRole

from ..utils.oauth2 import get_current_user

from ..utils.db_utils import save
from ..utils.security import hash_password
from ..schemas import (
    UserCreate,
    UserResponse,
)
from fastapi import Depends, APIRouter, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
import app.models as models

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    hashed_password = hash_password(user.password)
    new_user = models.User(
        email=user.email, username=user.username, password_hash=hashed_password
    )
    db.add(new_user)

    save(db=db, obj=new_user)

    return new_user


@router.get("/me", response_model=UserResponse)
def get_me(current_user: models.User = Depends(get_current_user)):
    return current_user


@router.get("/{id}", response_model=UserResponse)
def get_user_by_id(
    id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Forbidden")
    user = db.query(models.User).filter(models.User.id == id).first()

    if user is None:
        raise HTTPException(status_code=404, detail="user not found")
    return user
