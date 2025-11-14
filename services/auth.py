from db_models.models import User, Role, Admin
from sqlmodel import Session, SQLModel, select
from datetime import datetime
from fastapi import HTTPException, Depends, security
from db_connection import SessionDep

from typing import Annotated

from services.hash import get_password_hash, verify_password
from services.token import Token, TokenData, verify_access_token


OAUTH2_SCHEME = security.OAuth2PasswordBearer(tokenUrl="token")
hello = "hello"
class UserCreate(SQLModel):
    full_name: str
    phone_number: str

class AdminCreate(SQLModel):
    username: str
    full_name: str
    password: str

class AdminLogin(SQLModel):
    username: str
    password: str

async def get_current_user(token: Annotated[str, Depends(OAUTH2_SCHEME)], session: SessionDep) -> User:
    token_data: TokenData = verify_access_token(Token(access_token=token))
    user: User = get_user_by_id(token_data.id, session)

    if user.is_active is False:
        raise HTTPException(status_code=400, detail="Inactive user")
    if not user.full_name == token_data.full_name:
        raise HTTPException(status_code=400, detail="Couldn`t validate credentials")

    
    return user

async def get_current_admin(token: Annotated[str, Depends(OAUTH2_SCHEME)], session: SessionDep)-> Admin:
    token_data: TokenData = verify_access_token(Token(access_token=token))
    admin: Admin = get_admin_by_id(token_data.id, session)
    if not admin:
        raise HTTPException(status_code=400, detail="Counldn`t validate credentials")
    if token_data.full_name != admin.full_name:
        raise HTTPException(status_code=400, detail="Counldn`t validate credentials")

    return admin

current_user_dep = Annotated[User, Depends(get_current_user)]
current_admin_dep = Annotated[Admin, Depends(get_current_admin)]

def create_admin_account(admin_data: AdminCreate, session: Session) -> Admin:
    excisting_admin_stmnt = select(Admin).where(Admin.username == admin_data.username)
    existing_admin = session.exec(excisting_admin_stmnt).first()
    if existing_admin:
        raise HTTPException(401, "Admin username already exists")
    
    new_admin = Admin.model_validate(admin_data, update={"hashed_password": get_password_hash(admin_data.password)})
    session.add(new_admin)
    session.commit()
    session.refresh(new_admin)

    return new_admin

def verify_admin_credentials(admin_data: AdminLogin, session: Session) -> Admin | None:
    admin_stmt = select(Admin).where(Admin.username == admin_data.username)
    admin: Admin|None = session.exec(admin_stmt).first()
    if not admin:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not verify_password(admin_data.password, admin.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    return admin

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

def get_admin_by_id(admin_id: int, session: Session) -> User | None:
    admin: Admin|None = session.get(Admin, admin_id)
    if not admin:
        raise HTTPException(status_code=404, detail="Admin not found")
    return admin