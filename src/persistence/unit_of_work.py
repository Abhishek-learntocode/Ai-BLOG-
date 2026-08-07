"""
Unit of Work pattern for managing database session lifecycle and transaction boundaries.
Ensures atomic commits, clean rollbacks, and session isolation across persistence operations.
"""

import logging
from typing import Optional
from sqlalchemy.orm import Session
from src.persistence.session import SessionLocal

logger = logging.getLogger(__name__)


class UnitOfWork:
    """Encapsulates a database session and atomic transaction context manager."""

    def __init__(self, session_factory=SessionLocal):
        self.session_factory = session_factory
        self.session: Optional[Session] = None

    def __enter__(self) -> "UnitOfWork":
        """Opens database session and enters transaction boundary."""
        self.session = self.session_factory()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Closes session and performs automatic rollback on unhandled exception."""
        if exc_type is not None:
            self.rollback()
        if self.session:
            self.session.close()
            self.session = None

    def commit(self) -> None:
        """Commits current transaction."""
        if self.session:
            try:
                self.session.commit()
            except Exception as exc:
                self.rollback()
                logger.error(f"Error committing UnitOfWork transaction: {exc}")
                raise exc

    def rollback(self) -> None:
        """Rolls back current transaction."""
        if self.session:
            try:
                self.session.rollback()
            except Exception as exc:
                logger.error(f"Error rolling back UnitOfWork transaction: {exc}")
