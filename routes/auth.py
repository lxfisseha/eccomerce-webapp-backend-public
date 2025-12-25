from typing import Annotated

from fastapi import APIRouter, Body

from db_connection import SessionDep
from services.auth import (UserCreate, UserPublic, UserUpdate,
                           create_customer_account, current_user_dep,
                           delete_customer, get_user_by_phone, update_customer)
from services.auth_otp import request_otp, verify_otp
from utils.token import Token, generate_token

router = APIRouter(tags=["authenthication"])


@router.post("/user/signup", response_model=UserPublic)
def signup(user_data: UserCreate, session: SessionDep):
    new_user = create_customer_account(user_data, session)
    return new_user


@router.post("/user/request-otp")
def otp_request(session: SessionDep, phone_number: Annotated[str, Body(embed=True)]):
    user = get_user_by_phone(phone_number, session)
    request_otp(user, session)
    return {"detail": "OTP sent successfully"}


@router.post("/user/token")
def request_token_by_otp_verification(
    session: SessionDep,
    phone_number: Annotated[str, Body(embed=True)],
    otp_code: Annotated[str, Body(embed=True)],
):
    user = get_user_by_phone(phone_number, session)
    if verify_otp(otp_code, user, session):
        token: Token = generate_token(user)
        return {"detail": "OTP verified successfully", "token": token}

    return {"detail": "OTP verification failed"}


@router.get("/user/me", response_model=UserPublic)
async def read_current_user(current_user: current_user_dep):
    return current_user


@router.put("/user/{user_id}", response_model=UserPublic)
async def update_current_user(
    user_id: int,
    user_data: UserUpdate,
    current_user: current_user_dep,
    session: SessionDep,
):
    user = update_customer(user_id, user_data, current_user, session)
    return user


@router.delete("/user/{user_id}")
async def delete_current_user(
    user_id: int, current_user: current_user_dep, session: SessionDep
):
    if delete_customer(user_id, current_user, session):
        return {"detail": "User deleted successfully"}
    else:
        return {"detail": "Failed to delete account"}
