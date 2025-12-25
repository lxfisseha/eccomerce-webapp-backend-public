import random
from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlmodel import Session, select

from db_models.models import OTP, User


def generate_otp(user_id: int, session: Session, validity_minutes: int = 5) -> OTP:
    otp_code = str(random.randint(1000, 9999))
    expires_at = datetime.utcnow() + timedelta(minutes=validity_minutes)

    existing_otp_statement = select(OTP).where(OTP.user_id == user_id)
    existing_otp: OTP | None = session.exec(existing_otp_statement).first()

    if existing_otp:
        session.delete(existing_otp)
        session.commit()

    new_otp = OTP(user_id=user_id, otp_code=otp_code, expires_at=expires_at)
    session.add(new_otp)
    session.commit()
    session.refresh(new_otp)
    return new_otp


def request_otp(user: User, session: Session) -> User | None:
    otp = generate_otp(user.id, session)
    print(f"Generated OTP for user {user.phone_number}: {otp.otp_code}")
    # In a real application, send the OTP via SMS or email here.
    return True


def verify_otp(otp_code: str, user: User, session: Session) -> bool:
    statement = select(OTP).where(OTP.user_id == user.id)
    otp_record: OTP = session.exec(statement).first()
    if not otp_record:
        raise HTTPException(status_code=404, detail="OTP not found")
    if otp_record.otp_code != otp_code:
        raise HTTPException(status_code=400, detail="Invalid OTP code")
    if otp_record.expires_at < datetime.utcnow():
        raise HTTPException(status_code=400, detail="OTP has expired")

    user.is_verified = True
    session.add(user)
    session.delete(otp_record)
    session.commit()

    return True
