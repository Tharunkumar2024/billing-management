"""
This module provides database configurations for PostgreSQL.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy_utils import database_exists, create_database
from .config import env_vars


def get_engine():
    try:
        url = env_vars.DATABASE_URL
        print(f"Connecting to database: {url}")
        if not database_exists(url):
            create_database(url)
            print(f"Database created: {env_vars.DATABASE_NAME}")
        engine = create_engine(url, pool_size=50, echo=False)
        return engine
    except Exception as e:
        raise ValueError(f"Error connecting to the database: {e}")


engine = get_engine()


def get_session():
    session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return session()


Base = declarative_base()


def get_db():
    db = get_session()
    try:
        yield db
    finally:
        db.close()
