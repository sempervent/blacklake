"""Database models for blacklake server."""

from datetime import datetime
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy import (  # type: ignore[import-not-found]
        DateTime,
        ForeignKey,
        String,
        Text,
    )
    from sqlalchemy.orm import (  # type: ignore[import-not-found]
        DeclarativeBase,
        Mapped,
        mapped_column,
        relationship,
    )
else:
    try:
        from sqlalchemy import DateTime, ForeignKey, String, Text
        from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
    except ImportError:
        # Optional dependency - create dummy base
        class DeclarativeBase:  # type: ignore[no-redef]
            """Dummy base for when SQLAlchemy is not installed."""

            pass

        Mapped = Any

        def mapped_column(*args: Any, **kwargs: Any) -> Any:  # type: ignore[misc]
            """Dummy mapped_column."""
            return None

        def relationship(*args: Any, **kwargs: Any) -> Any:  # type: ignore[misc]
            """Dummy relationship."""
            return None

        String = Text = DateTime = ForeignKey = None  # type: ignore[assignment]


class Base(DeclarativeBase):
    """Base class for all models."""

    pass


class Repository(Base):
    """Repository model."""

    __tablename__ = "repositories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    commits: Mapped[list["Commit"]] = relationship(back_populates="repository")
    refs: Mapped[list["Ref"]] = relationship(back_populates="repository")
    remotes: Mapped[list["Remote"]] = relationship(back_populates="repository")
    acl: Mapped[list["ACL"]] = relationship(back_populates="repository")
    events: Mapped[list["Event"]] = relationship(back_populates="repository")


class Commit(Base):
    """Commit model."""

    __tablename__ = "commits"

    id: Mapped[int] = mapped_column(primary_key=True)
    sha: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    message: Mapped[str] = mapped_column(Text)
    author: Mapped[str] = mapped_column(String(255))
    repository_id: Mapped[int] = mapped_column(ForeignKey("repositories.id"))
    parent_sha: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    repository: Mapped["Repository"] = relationship(back_populates="commits")
    objects: Mapped[list["Object"]] = relationship(back_populates="commit")


class Object(Base):
    """Object model (files/blobs)."""

    __tablename__ = "objects"

    id: Mapped[int] = mapped_column(primary_key=True)
    sha: Mapped[str] = mapped_column(String(64), index=True)
    path: Mapped[str] = mapped_column(String(1024))
    object_type: Mapped[str] = mapped_column(String(20))  # blob, tree, etc.
    size: Mapped[int] = mapped_column()
    commit_id: Mapped[int] = mapped_column(ForeignKey("commits.id"))
    s3_key: Mapped[str] = mapped_column(String(1024))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    commit: Mapped["Commit"] = relationship(back_populates="objects")


class Ref(Base):
    """Reference model (branches, tags)."""

    __tablename__ = "refs"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    ref_type: Mapped[str] = mapped_column(String(20))  # branch, tag
    target_sha: Mapped[str] = mapped_column(String(64))
    repository_id: Mapped[int] = mapped_column(ForeignKey("repositories.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    repository: Mapped["Repository"] = relationship(back_populates="refs")


class Remote(Base):
    """Remote repository model."""

    __tablename__ = "remotes"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    url: Mapped[str] = mapped_column(String(1024))
    repository_id: Mapped[int] = mapped_column(ForeignKey("repositories.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    repository: Mapped["Repository"] = relationship(back_populates="remotes")


class ACL(Base):
    """Access Control List model."""

    __tablename__ = "acl"

    id: Mapped[int] = mapped_column(primary_key=True)
    repository_id: Mapped[int] = mapped_column(ForeignKey("repositories.id"))
    user_id: Mapped[str] = mapped_column(String(255))
    permission: Mapped[str] = mapped_column(String(20))  # read, write, admin
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    repository: Mapped["Repository"] = relationship(back_populates="acl")


class Event(Base):
    """Event log model."""

    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    repository_id: Mapped[int] = mapped_column(ForeignKey("repositories.id"))
    event_type: Mapped[str] = mapped_column(String(50))  # commit, push, pull, etc.
    user_id: Mapped[str] = mapped_column(String(255))
    event_metadata: Mapped[str] = mapped_column(Text)  # JSON metadata
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    repository: Mapped["Repository"] = relationship(back_populates="events")
