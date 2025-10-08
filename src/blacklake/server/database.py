"""Database connection and session management."""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from blacklake.config import PostgresConfig
from blacklake.server.models import Base


def get_engine(config: PostgresConfig):
    """Create database engine."""
    return create_engine(config.connection_string, echo=False)


def init_db(config: PostgresConfig) -> None:
    """Initialize database tables."""
    engine = get_engine(config)
    Base.metadata.create_all(engine)


def get_session_maker(config: PostgresConfig):
    """Get session maker for database connections."""
    engine = get_engine(config)
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db(config: PostgresConfig) -> Generator[Session, None, None]:
    """Dependency for getting database sessions."""
    session_local = get_session_maker(config)
    db = session_local()
    try:
        yield db
    finally:
        db.close()
