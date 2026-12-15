import os
from contextlib import contextmanager

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
url = os.environ["DATABASE_URL"].replace("postgresql://", "postgresql+psycopg://")

engine = create_engine(url, pool_pre_ping=True)   # connection to PostgreSQL
SessionLocal = sessionmaker(bind=engine)          # creates sessions


class Base(DeclarativeBase):
    pass


@contextmanager              # FastMCP needs this line to close the session
def get_db():
    db = SessionLocal()   # open a session
    try:
        yield db          # give it to the route
    finally:
        db.close()        # close it after the route finishes
