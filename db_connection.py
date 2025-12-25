from typing import Annotated

from fastapi import Depends
from sqlmodel import Session, create_engine

DATABASE_URL = "sqlite:///./eccomerce.db"
engine = create_engine(DATABASE_URL)


def get_test_session():
    with Session(engine) as session:
        return session


def get_session():
    try:
        with Session(engine) as session:
            yield session
    except:
        raise
    finally:
        session.close()


SessionDep = Annotated[Session, Depends(get_session)]
