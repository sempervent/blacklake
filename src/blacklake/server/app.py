"""FastAPI application for blacklake server."""

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from fastapi import Depends, FastAPI, HTTPException  # type: ignore[import-not-found]
    from sqlalchemy.orm import Session  # type: ignore[import-not-found]
else:
    try:
        from fastapi import Depends, FastAPI, HTTPException
        from sqlalchemy.orm import Session
    except ImportError:
        # Optional dependencies
        class FastAPI:  # type: ignore[no-redef]
            """Dummy FastAPI for when fastapi is not installed."""
            def __init__(self, *args: Any, **kwargs: Any) -> None:
                pass
        class HTTPException(Exception):  # type: ignore[no-redef]  # noqa: N818
            """Dummy HTTPException."""
            pass
        def Depends(*args: Any, **kwargs: Any) -> Any:  # type: ignore[misc]  # noqa: N802
            """Dummy Depends."""
            return None
        Session = Any  # type: ignore[misc, assignment]

from pydantic import BaseModel

from blacklake import __version__
from blacklake.config import BlacklakeConfig, load_config
from blacklake.server.database import get_db
from blacklake.server.models import Commit, Repository

app = FastAPI(
    title="Blacklake API",
    description="Git-like data storage and retrieval system API",
    version=__version__,
)


# Pydantic schemas
class RepositoryCreate(BaseModel):
    """Schema for creating a repository."""
    name: str
    description: str | None = None


class RepositoryResponse(BaseModel):
    """Schema for repository response."""
    id: int
    name: str
    description: str | None

    model_config = {"from_attributes": True}


class CommitCreate(BaseModel):
    """Schema for creating a commit."""
    message: str
    author: str
    repository_id: int
    parent_sha: str | None = None


class CommitResponse(BaseModel):
    """Schema for commit response."""
    id: int
    sha: str
    message: str
    author: str
    repository_id: int
    parent_sha: str | None

    model_config = {"from_attributes": True}


# Dependency to get config
def get_config() -> BlacklakeConfig:
    """Get application configuration."""
    config = load_config()
    if not config or not config.postgres:
        raise HTTPException(status_code=500, detail="Server configuration not found")
    return config


@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint."""
    return {
        "name": "Blacklake API",
        "version": __version__,
        "status": "operational"
    }


@app.get("/health")
async def health() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/repositories", response_model=RepositoryResponse)
async def create_repository(
    repo: RepositoryCreate,
    db: Any = Depends(lambda: next(get_db(get_config().postgres)))  # type: ignore[arg-type]
) -> Any:
    """Create a new repository."""
    db_repo = Repository(name=repo.name, description=repo.description)
    db.add(db_repo)
    db.commit()
    db.refresh(db_repo)
    return db_repo


@app.get("/repositories", response_model=list[RepositoryResponse])
async def list_repositories(
    db: Any = Depends(lambda: next(get_db(get_config().postgres)))  # type: ignore[arg-type]
) -> Any:
    """List all repositories."""
    return db.query(Repository).all()


@app.get("/repositories/{repo_id}", response_model=RepositoryResponse)
async def get_repository(
    repo_id: int,
    db: Any = Depends(lambda: next(get_db(get_config().postgres)))  # type: ignore[arg-type]
) -> Any:
    """Get a repository by ID."""
    repo = db.query(Repository).filter(Repository.id == repo_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")
    return repo


@app.post("/commits", response_model=CommitResponse)
async def create_commit(
    commit: CommitCreate,
    db: Any = Depends(lambda: next(get_db(get_config().postgres)))  # type: ignore[arg-type]
) -> Any:
    """Create a new commit."""
    import hashlib
    from datetime import datetime

    # Generate SHA for commit
    sha_input = f"{commit.message}{commit.author}{datetime.utcnow().isoformat()}"
    sha = hashlib.sha256(sha_input.encode()).hexdigest()

    db_commit = Commit(
        sha=sha,
        message=commit.message,
        author=commit.author,
        repository_id=commit.repository_id,
        parent_sha=commit.parent_sha
    )
    db.add(db_commit)
    db.commit()
    db.refresh(db_commit)
    return db_commit


@app.get("/commits", response_model=list[CommitResponse])
async def list_commits(
    repository_id: int | None = None,
    db: Any = Depends(lambda: next(get_db(get_config().postgres)))  # type: ignore[arg-type]
) -> Any:
    """List commits, optionally filtered by repository."""
    query = db.query(Commit)
    if repository_id:
        query = query.filter(Commit.repository_id == repository_id)
    return query.order_by(Commit.created_at.desc()).all()


if __name__ == "__main__":
    try:
        import uvicorn  # type: ignore[import-not-found]
        uvicorn.run(app, host="0.0.0.0", port=8000)
    except ImportError:
        print("uvicorn not installed. Install with: pip install 'blacklake[server]'")
