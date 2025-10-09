"""Database connection and session management."""

from collections.abc import Generator
from typing import Any

from blacklake.config import PostgresConfig


def get_engine(config: PostgresConfig) -> Any:
    """Create database engine."""
    from sqlalchemy import create_engine  # type: ignore[import-not-found]

    return create_engine(config.connection_string, echo=False)


def init_db(config: PostgresConfig) -> None:
    """Initialize database tables."""
    from blacklake.server.models import Base

    engine = get_engine(config)
    Base.metadata.create_all(engine)


def get_session_maker(config: PostgresConfig) -> Any:
    """Get session maker for database connections."""
    from sqlalchemy.orm import sessionmaker  # type: ignore[import-not-found]

    engine = get_engine(config)
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db(config: PostgresConfig) -> Generator[Any, None, None]:
    """Dependency for getting database sessions."""
    session_local = get_session_maker(config)
    db = session_local()
    try:
        yield db
    finally:
        db.close()
