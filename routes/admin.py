from fastapi import APIRouter
from services.admin_auth import AdminCreate, AdminLogin, AdminPublic, AdminUpdate, create_admin_account, current_admin_dep, delete_admin, update_admin, verify_admin_credentials
from services.auth import UserPublic, UserUpdate, delete_customer, update_customer
from db_connection import SessionDep
from services.token import Token, generate_admin_token


router = APIRouter()


@router.post("/admin/signup", response_model=AdminPublic)
def admin_signup(admin_data: AdminCreate, session: SessionDep):
    new_admin = create_admin_account(admin_data, session)
    return new_admin

@router.post("/admin/login")
def admin_login(admin_data: AdminLogin, session:SessionDep):
    admin = verify_admin_credentials(admin_data, session)
    if admin:
       token: Token = generate_admin_token(admin)
       return {"detail": "Verified successfully", "token": token}

    return {"detail": "Verification failed"}



@router.get("/admin/me", response_model=AdminPublic)
def read_current_admin(current_admin: current_admin_dep):
    return current_admin


@router.put("/admin/{admin_id}", response_model=AdminPublic)
async def update_admin_route(admin_id, admin_data: AdminUpdate, current_admin: current_admin_dep, session: SessionDep):
    admin = update_admin(admin_id, admin_data, current_admin, session)
    return admin


@router.delete("/admin/{admin_id}")
async def delete_admin_route(admin_id, current_admin: current_admin_dep, session: SessionDep):
    if delete_admin(admin_id, current_admin, session):
        return {"detail": "Admin deleted successfully"}
    else:
        return {"detail": "Failed to delete Admin"}


@router.put("/admin/update-customer/{user_id}", response_model=UserPublic)
async def update_user(user_id: int, user_data: UserUpdate, current_admin: current_admin_dep, session: SessionDep):
    user = update_customer(user_id, user_data, None, session, current_admin=current_admin)
    return user


@router.delete("/admin/delete-customer/{user_id}")
async def delete_current_admin(user_id: int, current_admin: current_admin_dep, session: SessionDep):
    if delete_customer(user_id, None, session, current_admin=current_admin):
        return {"detail": "User deleted successfully"}
    else:
        return {"detail": "Failed to delete account"}