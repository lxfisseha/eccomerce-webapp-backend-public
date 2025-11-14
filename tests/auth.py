from services.auth import UserCreate, create_customer_account, get_user_by_phone, get_user_by_id, AdminCreate, AdminLogin, create_admin_account, verify_admin_credentials, get_admin_by_id
from db_models.models import OTP
from sqlmodel import select
from db_connection import get_test_session
from services.otp import request_otp, verify_otp
from services.token import generate_token, verify_access_token, generate_admin_token

# def test_admin_signup():
#     with get_test_session() as session:

def test_admin_signup():
    with get_test_session() as session:
        user_data = AdminCreate(
            full_name="Bernando silva",
            username="Bersi",
            password = "password"
        )
        new_admin = create_admin_account(user_data, session)
        print("Created Admin:", new_admin)
def test_admin_login():
    with get_test_session() as session:
        admin = verify_admin_credentials(AdminLogin(username="Bersi", password="password"),session)
        print("Verified Admin: ", admin)
        if admin:
            token = generate_admin_token(admin)
            print("Generated Token: ", token)

            verified_token_data = verify_access_token(token)
            print("Verified Token: ", verified_token_data)

            verified_admin = get_admin_by_id(verified_token_data.id, session)
            print("Logged in admin: ", verified_admin)

# test_admin_signup()
test_admin_login()


def test_user_signup():
    with get_test_session() as session:
        user_data = UserCreate(
            full_name="Bernando silva",
            phone_number="0968954920"
        )
        new_user = create_customer_account(user_data, session)
        print("Created User:", new_user)

        request_otp(new_user, session)

        otp_statement = select(OTP).where(OTP.user_id == new_user.id)
        otp_sent: OTP = session.exec(otp_statement).first()

        verify_otp(otp_sent.otp_code, new_user, session)
        print("OTP verified for user:", new_user.phone_number)

        token = generate_token(new_user)
        print("Generated Token:", token)

        verified_token = verify_access_token(token)
        print("Verified Token Data:", verified_token,"\n\n\n")

        verified_user = get_user_by_id(verified_token.id, session)
        print("Verified User from Token:", verified_user)


def test_user_login():
    with get_test_session() as session:
        phone_number = "0968954921"
        user = get_user_by_phone(phone_number, session)
        request_otp(user, session)

        print("Login OTP sent to user:", user.phone_number)

        otp_statement = select(OTP).where(OTP.user_id == user.id)
        otp_sent: OTP = session.exec(otp_statement).first()

        verify_otp(otp_sent.otp_code, user, session)

        print("OTP verified for user:", user.phone_number)

        token = generate_token(user)

        print("Generated Token:", token)

        verified_token = verify_access_token(token)
        print("Verified Token Data:", verified_token,"\n\n\n")

        verified_user = get_user_by_id(verified_token.id, session)
        print("Verified User from Token:", verified_user)

# test_user_signup()
# test_user_login()