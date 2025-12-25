from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from db_connection import SessionDep
from services.auth import (UserPublic, UserUpdate, delete_customer,
                           update_customer)
from services.auth_admin import (AdminCreate, AdminLogin, AdminPublic,
                                 AdminUpdate, create_admin_account,
                                 current_admin_dep, delete_admin, update_admin,
                                 verify_admin_credentials)
from utils.token import Token, generate_admin_token

router = APIRouter(tags=["adminenthication"])


@router.post("/admin/signup", response_model=AdminPublic)
def admin_signup(
    admin_data: AdminCreate, current_admin: current_admin_dep, session: SessionDep
):
    new_admin = create_admin_account(admin_data, session)
    return new_admin


@router.post("/admin/login")
def admin_login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()], session: SessionDep
):
    admin_data = AdminLogin(username=form_data.username, password=form_data.password)
    admin = verify_admin_credentials(admin_data, session)
    if admin:
        return generate_admin_token(admin)

    return {"detail": "Verification failed"}


@router.get("/admin/me", response_model=AdminPublic)
def read_current_admin(current_admin: current_admin_dep):
    return current_admin


@router.put("/admin/{admin_id}", response_model=AdminPublic)
def update_admin_route(
    admin_id,
    admin_data: AdminUpdate,
    current_admin: current_admin_dep,
    session: SessionDep,
):
    admin = update_admin(admin_id, admin_data, current_admin, session)
    return admin


@router.delete("/admin/{admin_id}")
def delete_admin_route(admin_id, session: SessionDep, current_admin: current_admin_dep):
    if delete_admin(admin_id, session):
        return {"detail": "Admin deleted successfully"}
    else:
        return {"detail": "Failed to delete Admin"}


@router.put("/admin/update-customer/{user_id}", response_model=UserPublic)
def update_user(
    user_id: int,
    user_data: UserUpdate,
    current_admin: current_admin_dep,
    session: SessionDep,
):
    user = update_customer(
        user_id, user_data, None, session, current_admin=current_admin
    )
    return user


@router.delete("/admin/delete-customer/{user_id}")
def delete_customer_route(
    user_id: int, current_admin: current_admin_dep, session: SessionDep
):
    if delete_customer(user_id, None, session, current_admin=current_admin):
        return {"detail": "User deleted successfully"}
    else:
        return {"detail": "Failed to delete account"}
