from datetime import datetime, timedelta
from fastapi import HTTPException
from pydantic import BaseModel

from db_models.models import User,Admin
from sqlmodel import Session
import jwt

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    id: int
    full_name: str
    exp: datetime | None = None


SECRET_KEY = "2A88E7C65577F9F2836ABF7D9CE5CC5CDFBA41531255C1F8BDC57283C3"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def generate_token(user: User)-> Token:
    data = TokenData(id=user.id, full_name=user.full_name)
    to_encode = data.model_dump()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    token = Token(access_token=encoded_jwt, token_type="bearer")
    return token

def generate_admin_token(admin:Admin):
    data = TokenData(id=admin.id, full_name=admin.full_name)
    to_encode = data.model_dump()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    token = Token(access_token=encoded_jwt, token_type="bearer")
    return token

def verify_access_token(token: Token) -> User:
    try:
        payload = jwt.decode(token.access_token, SECRET_KEY, algorithms=[ALGORITHM])
        sub = payload.get("full_name")
        sub_id = payload.get("id")
        exp = payload.get("exp")


        if sub is None:
            raise HTTPException(status_code=401, detail="Could not validate credentials")
        if sub_id is None:
            raise HTTPException(status_code=401, detail="Could not validate credentials")
        if exp is None:
            raise HTTPException(status_code=401, detail="Could not validate credentials")
        if datetime.fromtimestamp(exp) <  datetime.utcnow():
            raise HTTPException(status_code=401, detail="Token has expired")

        return TokenData(id=sub_id, full_name=sub, exp=exp)
    
    except jwt.exceptions.InvalidTokenError as exception:
        raise HTTPException(status_code=401, detail="Could not validate credentials")

    
