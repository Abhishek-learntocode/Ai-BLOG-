from typing import Generator
from sqlalchemy.orm import sessionmaker, Session
from src.persistence.database import engine

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db_session() -> Generator[Session, None, None]:
    """Provides a database session context."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
