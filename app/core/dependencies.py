from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
import jwt
from jwt.exceptions import InvalidTokenError


from app.core.config import settings
from app.db.database import get_db
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


# def get_current_user(token: str = Depends(oauth2_scheme),db : Session = Depends(get_db)) :
    
#     credentials_exception = HTTPException(status_code= status.HTTP_401_UNAUTHORIZED,
#         detail="Could not vlidate credentials", headers={"WWW-Authenticate": "Bearer"})

#     try :
#         payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
#         user_id = payload.get("sub")

#         if user_id is None :
#             raise credentials_exception
        
#     except InvalidTokenError :
#         raise credentials_exception
    
#     user = db.get(User, int(user_id))

#     if user is None :
#         raise credentials_exception
    
#     return user

def get_current_token_payload(token: str = Depends(oauth2_scheme)) :

    try :
        payload = jwt.decode(token, settings.SECRET_KEY,algorithms=[settings.ALGORITHM])

        if not payload.get("sub") or payload.get("role") not in (0,1) :
            raise HTTPException(status_code=401, detail="Invalid Token")
        return payload
    except InvalidTokenError :
        raise HTTPException(status_code=401, detail="Invalid Token")


def require_role(required_role: int):
 def role_checker(payload: dict = Depends(get_current_token_payload)) :
     if payload["role"] != required_role :
         raise HTTPException(status_code=403, detail="Insufficient Permissions")
     return payload
 return role_checker






























