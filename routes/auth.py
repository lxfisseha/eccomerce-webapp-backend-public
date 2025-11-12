from fastapi import APIRouter
from services.auth import current_user_dep,  UserCreate, create_customer_account, get_user_by_phone
from db_connection import SessionDep
from db_models.models import User
from services.otp import request_otp, verify_otp
from services.token import Token, generate_token



router = APIRouter()

@router.post("/signup")
def signup(user_data: UserCreate, session: SessionDep):
    new_user = create_customer_account(user_data, session)
    return new_user

@router.post("/request-otp")
def otp_request(session: SessionDep, phone_number: str):
    user = get_user_by_phone(phone_number, session)
    request_otp(user, session)
    return {"detail": "OTP sent successfully"}

@router.post("/token")
def request_token_by_otp_verification(session: SessionDep, phone_number: str, otp_code: str):
    user = get_user_by_phone(phone_number, session)
    if verify_otp(otp_code, user, session):
        token: Token = generate_token(user)
        return {"detail": "OTP verified successfully", "token": token}

    return {"detail": "OTP verification failed"}

@router.get("/me")
async def read_current_user (current_user: current_user_dep):
     return current_user
