#  JWT Creation and verification


from datetime import datetime, timedelta, timezone
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt, ExpiredSignatureError
from sqlalchemy.orm import Session
from app import models
from app.config import settings
from ..database import get_db
from ..schemas import TokenData

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


def create_access_token(data: dict):
    to_encode = data.copy()
    print("to_encode", to_encode)

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.access_token_expire_minutes
    )

    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def verify_access_token(token: str):
    try:
        payload = jwt.decode(
            token, settings.secret_key, algorithms=[settings.algorithm]
        )
        user_id = payload.get("sub")
        role = payload.get("role")

        if user_id is None:
            return None

        print("Payload:", payload)
        return TokenData(user_id=int(user_id), role=role)
    except ExpiredSignatureError:
        print("TOKEN EXPIRED")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has expired"
        )
    except JWTError as e:
        print("JWT ERROR:", e)
        credentials_exception = HTTPException(
            status_code=401,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
        raise credentials_exception


def get_current_user(
    token: str | None = Depends(oauth2_scheme), db: Session = Depends(get_db)
):
    print("token::", token)
    if token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Please login first."
        )
    token_data = verify_access_token(token=token)

    user = db.query(models.User).filter(models.User.id == token_data.user_id).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="User Not Found"
        )

    return user
