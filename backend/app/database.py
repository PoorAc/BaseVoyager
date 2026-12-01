import os

from sqlalchemy import URL, Engine, create_engine
from sqlalchemy.orm import DeclarativeBase


# Shared metadata for BaseVoyager models
class Base(DeclarativeBase):
    """filler"""

def create_db_engine() -> Engine:
    url = URL.create(
        "postgresql+psycopg",
        username="basevoyager",
        password=os.environ["POSTGRES_PASSWORD"],
        host="127.0.0.1",
        port=5432,
        database="basevoyager",
    )
    return create_engine(url)