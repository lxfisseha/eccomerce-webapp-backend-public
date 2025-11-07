from sqlmodel import create_engine, Session
from typing import Annotated
from fastapi import Depends

DATABASE_URL = "sqlite:///./eccomerce.db"
engine = create_engine(DATABASE_URL)

def get_session()-> Session:
    session = Session(engine)
    return session

