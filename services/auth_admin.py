from typing import Annotated

from fastapi import Depends, HTTPException, security
from sqlmodel import Session, SQLModel, select

from db_connection import SessionDep
from db_models.models import Admin, User
from services.auth import get_current_user
from utils.hash import get_password_hash, verify_password
from utils.token import Token, TokenData, verify_access_token


class AdminPublic(SQLModel):
    id: int
    username: str
    full_name: str


class AdminCreate(SQLModel):
    username: str
    full_name: str
    password: str


class AdminUpdate(SQLModel):
    username: str | None = None
    full_name: str | None = None
    password: str | None = None


class AdminLogin(SQLModel):
    username: str
    password: str


OAUTH2_SCHEME = security.OAuth2PasswordBearer(tokenUrl="admin/login")


def get_admin_by_id(admin_id: int, session: Session) -> User | None:
    admin: Admin | None = session.get(Admin, admin_id)
    if not admin:
        raise HTTPException(status_code=404, detail="Admin not found")
    return admin


async def get_current_admin(
    token: Annotated[str, Depends(OAUTH2_SCHEME)], session: SessionDep
) -> Admin:
    token_data: TokenData = verify_access_token(Token(access_token=token))
    admin: Admin = get_admin_by_id(token_data.id, session)
    if not admin:
        raise HTTPException(status_code=400, detail="Counldn`t validate credentials")
    if token_data.role != "admin":
        raise HTTPException(status_code=400, detail="Counldn`t validate credentials")
    return admin


current_admin_dep = Annotated[Admin, Depends(get_current_admin)]


async def get_current_admin_or_user(
    token: Annotated[str, Depends(OAUTH2_SCHEME)], session: SessionDep
) -> Admin | User:
    token_data: TokenData = verify_access_token(Token(access_token=token))
    if token_data.role == "admin":
        admin: Admin = get_current_admin(token, session)
        return admin
    elif token_data.role == "customer":
        user: User = get_current_user(token, session)
        return user
    else:
        raise HTTPException(status_code=400, detail="Counldn`t validate credentials")


current_admin_or_user_dep = Annotated[Admin | User, Depends(get_current_admin_or_user)]


def create_admin_account(admin_data: AdminCreate, session: Session) -> Admin:
    excisting_admin_stmnt = select(Admin).where(Admin.username == admin_data.username)
    existing_admin = session.exec(excisting_admin_stmnt).first()
    if existing_admin:
        raise HTTPException(401, "Admin username already exists")

    new_admin = Admin.model_validate(
        admin_data, update={"hashed_password": get_password_hash(admin_data.password)}
    )
    session.add(new_admin)
    session.commit()
    session.refresh(new_admin)

    return new_admin


def verify_admin_credentials(admin_data: AdminLogin, session: Session) -> Admin | None:
    admin_stmt = select(Admin).where(Admin.username == admin_data.username)
    admin: Admin | None = session.exec(admin_stmt).first()
    if not admin:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not verify_password(admin_data.password, admin.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return admin


def update_admin(
    admin_id: int, admin_data: AdminUpdate, current_admin: Admin, session: Session
):
    admin = session.get(Admin, admin_id)
    if not admin:
        raise HTTPException(status_code=404, detail="User not found")
    if not current_admin:
        raise HTTPException(status_code=401, detail="Not enough permission")
    if admin_data.username:
        existing_admin_username_stmt = select(Admin).where(
            Admin.username == admin_data.username
        )
        existing_admin = session.exec(existing_admin_username_stmt).first()
        if existing_admin is not None:
            if existing_admin.id != admin_id:
                raise HTTPException(status_code=401, detail="Username already in use")

    admin_data_dict = admin_data.model_dump(exclude_unset=True)
    if admin_data.password:
        admin_data_dict.update(
            {"hashed_password": get_password_hash(admin_data.password)}
        )
    admin_data_dict.pop("password", None)
    for key, value in admin_data_dict.items():
        setattr(admin, key, value)

    session.add(admin)
    session.commit()
    session.refresh(admin)
    return admin


def delete_admin(admin_id, session: Session):
    admin = session.get(Admin, admin_id)
    if not admin:
        raise HTTPException(status_code=404, detail="User not found")

    session.delete(admin)
    session.commit()
    return True
