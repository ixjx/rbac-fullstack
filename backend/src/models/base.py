import sqlalchemy as sa
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class BaseModel(Base):
    __abstract__ = True
    create_time = sa.Column(sa.DateTime, default=sa.func.now())
    update_time = sa.Column(sa.DateTime, default=sa.func.now(), onupdate=sa.func.now())
    created_by = sa.Column(sa.String(50), default="system")
    updated_by = sa.Column(sa.String(50), default="system")
