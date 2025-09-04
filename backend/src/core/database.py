from typing import Annotated

import sqlalchemy as sa
from fastapi import Depends
from sqlalchemy.orm import Session, sessionmaker

from src.core.config import settings

en = sa.create_engine(settings.DATABASE_URL)

SessionLocal = sessionmaker(bind=en)


def get_db_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def get_session_without_close():
    return next(get_db_session())


SessionDep = Annotated[Session, Depends(get_db_session)]
