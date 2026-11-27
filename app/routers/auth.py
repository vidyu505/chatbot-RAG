from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi.security import OAuth2PasswordRequestForm
from app.core.security import verify_password, create_access_token

from app.db.database import get_db
from app.models.user import User
from app.schemas.auth import TokenResponse, UserRegister, UserResponse
from app.core.security import hash_password

router = APIRouter(prefix="/auth", tags=['Authentication'])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user_data: UserRegister, db: Session = Depends(get_db)) :

    existing_user = db.scalar(select(User).where(User.email == user_data.email))
    if existing_user : 
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
    
    
    new_user = User(email=user_data.email, password_hash=hash_password(user_data.password), type=user_data.type)
    try :
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

    except Exception :
        db.rollback()
        raise
    return new_user




@router.post("/login", response_model=TokenResponse, status_code=status.HTTP_200_OK)    
def login_user(form_data: OAuth2PasswordRequestForm = Depends(), db:Session = Depends(get_db)) :
    user = db.scalar(select(User).where(User.email == form_data.username))

    if not user or not verify_password(form_data.password, user.password_hash) :
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail= "Invelid email or password",
                            headers={"WWW-Authenticate" : "Bearer"})
    
    access_token = create_access_token(data={"sub": str(user.id),"email": str(user.email), "role":user.type})
    return {"access_token": access_token,
            "token_type": "bearer"}





























