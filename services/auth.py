from db_models.models import User, Role, Admin
from sqlmodel import Session, SQLModel, select
from datetime import datetime
from fastapi import HTTPException, Depends, security
from db_connection import SessionDep

from typing import Annotated

from services.token import Token, TokenData, verify_access_token
from services.otp import request_otp


OAUTH2_SCHEME = security.OAuth2PasswordBearer(tokenUrl="/user/token")
class UserCreate(SQLModel):
    full_name: str
    phone_number: str

class UserUpdate(SQLModel):
    full_name: str | None = None

class UserPublic(SQLModel):
    id: int
    full_name: str
    role: Role

async def get_current_user(token: Annotated[str, Depends(OAUTH2_SCHEME)], session: SessionDep) -> User:
    token_data: TokenData = verify_access_token(Token(access_token=token))
    user: User = get_user_by_id(token_data.id, session)

    if user.is_active is False:
        raise HTTPException(status_code=400, detail="Inactive user")
    if user.is_verified is False:
        raise HTTPException(status_code=400, detail="Unverified user")
    if not token_data.role == "customer":
        raise HTTPException(status_code=400, detail="Couldn`t validate credentials")
    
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

def update_customer(user_id: int, user_data: UserUpdate, current_user: User | None, session: Session, current_admin:Admin|None = None)-> User:
    user = session.get(User, user_id)
    if not user:
        print(user_id)
        raise HTTPException(status_code=404, detail="User not found")

    if not (current_user or current_admin):
        raise HTTPException(status_code=401, detail="Not enough permission")
    if current_user and not current_admin:
        if user.id != current_user.id:
            raise HTTPException(status_code=401, detail="Not enough permission")


    user_data_dict = user_data.model_dump(exclude_unset=True)
    for key, value in user_data_dict.items():
        setattr(user, key, value)

    session.add(user)
    session.commit()
    session.refresh(user)

    return user



def delete_customer(user_id, current_user:User|None, session:Session, current_admin: Admin|None = None):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if not (current_user or current_admin):
        raise HTTPException(status_code=401, detail="Not enough permission")
    if current_user and not current_admin:
        if user.id != current_user.id:
            raise HTTPException(status_code=401, detail="Not enough permission")

    session.delete(user)
    session.commit()
    return True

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

