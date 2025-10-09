"""Database session management with PgBouncer and HA support."""

import logging
import os
from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool

logger = logging.getLogger(__name__)


def get_database_url() -> str:
    """Get database URL with PgBouncer configuration."""
    # Default to PgBouncer if available, fallback to direct connection
    url = os.getenv("DATABASE_URL_PGBOUNCER")
    if not url:
        url = os.getenv("DATABASE_URL")
    if not url:
        # Default PgBouncer connection
        url = "postgresql+psycopg://app_user:app123@pgbouncer:6432/blacklake"
    
    # Add PgBouncer-specific parameters
    if url and ("pgbouncer" in url or "6432" in url):
        # Disable prepared statements for transaction pooling
        url += "?prepare_threshold=0"
    
    return url or "postgresql+psycopg://app_user:app123@pgbouncer:6432/blacklake"


def create_database_engine():
    """Create SQLAlchemy engine with PgBouncer configuration."""
    url = get_database_url()

    # PgBouncer-specific configuration
    connect_args = {
        "options": (
            "-c statement_timeout=30000 "
            "-c idle_in_transaction_session_timeout=30000 "
            "-c lock_timeout=5000"
        )
    }

    # Use NullPool since PgBouncer handles connection pooling
    engine = create_engine(
        url,
        poolclass=NullPool,
        future=True,
        connect_args=connect_args,
        echo=os.getenv("SQLALCHEMY_ECHO", "false").lower() == "true",
    )

    return engine


# Global engine instance
engine = create_database_engine()

# Session factory
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    """Get database session with proper cleanup."""
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Database session error: {e}")
        db.rollback()
        raise
    finally:
        db.close()


def check_database_health() -> bool:
    """Check database health with timeout."""
    try:
        with engine.connect() as conn:
            # Simple health check with timeout
            result = conn.execute(text("SELECT 1"))
            return result.fetchone()[0] == 1
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        return False


def check_ha_health() -> bool:
    """Check Patroni HA cluster health."""
    try:
        import requests  # type: ignore[import-untyped]
        
        # Check both Patroni nodes
        for node in ["patroni-pg0:8008", "patroni-pg1:8008"]:
            try:
                response = requests.get(f"http://{node}/health", timeout=5)
                if response.status_code != 200:
                    return False
            except requests.RequestException:
                # If we can't reach a node, that's OK for HA
                continue
        
        return True
    except ImportError:
        logger.warning("requests not available for HA health check")
        return True
    except Exception as e:
        logger.error(f"HA health check failed: {e}")
        return False
