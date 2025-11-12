from db_models.models import User, Role
from sqlmodel import Session, SQLModel, select
from datetime import datetime
from fastapi import HTTPException, Depends, security
from db_connection import SessionDep

from typing import Annotated

from services.token import Token, TokenData, verify_access_token


OAUTH2_SCHEME = security.OAuth2PasswordBearer(tokenUrl="token")

class UserCreate(SQLModel):
    full_name: str
    phone_number: str

async def get_current_user(token: Annotated[str, Depends(OAUTH2_SCHEME)], session: SessionDep) -> User:
    token_data: TokenData = verify_access_token(Token(access_token=token), session)
    user: User = get_user_by_id(token_data.id, session)

    if user.is_active is False:
        raise HTTPException(status_code=400, detail="Inactive user")
    
    return user

current_user_dep = Annotated[User, Depends(get_current_user)]

def create_customer_account(user_data: UserCreate, session: Session) -> User:
    existing_user_stmt = select(User).where(User.phone_number == user_data.phone_number)
    existing_user: User|None = session.exec(existing_user_stmt).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User with this phone number already exists")
    
    new_user = User.model_validate(user_data, update={"role": Role.customer,"created_at": None, "is_verified": False})
    session.add(new_user)
    session.commit()
    session.refresh(new_user)

    return new_user

def get_user_by_phone(phone_number: str, session: Session) -> User | None:
    statement = select(User).where(User.phone_number == phone_number)
    user: User|None = session.exec(statement).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

def get_user_by_id(user_id: int, session: Session) -> User | None:
    user: User|None = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
