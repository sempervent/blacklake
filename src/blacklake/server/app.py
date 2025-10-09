"""FastAPI application for blacklake server."""

import logging
from datetime import datetime
from typing import TYPE_CHECKING, Any

logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from fastapi import (  # type: ignore[import-not-found]
        Depends,
        FastAPI,
        HTTPException,
    )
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
from blacklake.server.models import Commit, Ref, Remote, Repository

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


class RefCreate(BaseModel):
    """Schema for creating a reference."""

    name: str
    ref_type: str
    target_sha: str
    repository_id: int


class RefResponse(BaseModel):
    """Schema for reference response."""

    id: int
    name: str
    ref_type: str
    target_sha: str
    repository_id: int

    model_config = {"from_attributes": True}


class RemoteCreate(BaseModel):
    """Schema for creating a remote."""

    name: str
    url: str
    repository_id: int


class RemoteResponse(BaseModel):
    """Schema for remote response."""

    id: int
    name: str
    url: str
    repository_id: int

    model_config = {"from_attributes": True}


class SearchRequest(BaseModel):
    """Schema for search request."""

    query: str
    repository_id: int | None = None
    limit: int = 10
    offset: int = 0


class SearchResponse(BaseModel):
    """Schema for search response."""

    results: list[dict[str, Any]]
    total: int
    limit: int
    offset: int


class MetadataRequest(BaseModel):
    """Schema for metadata request."""

    metadata: dict[str, Any]


class MetadataResponse(BaseModel):
    """Schema for metadata response."""

    id: str
    metadata: dict[str, Any]
    created: datetime
    updated: datetime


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
    return {"name": "Blacklake API", "version": __version__, "status": "operational"}


@app.get("/health")
async def health() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/repositories", response_model=RepositoryResponse)
async def create_repository(
    repo: RepositoryCreate,
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
) -> Any:
    """Create a new repository."""
    db_repo = Repository(name=repo.name, description=repo.description)
    db.add(db_repo)
    db.commit()
    db.refresh(db_repo)
    return db_repo


@app.get("/repositories", response_model=list[RepositoryResponse])
async def list_repositories(
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
) -> Any:
    """List all repositories."""
    return db.query(Repository).all()


@app.get("/repositories/{repo_id}", response_model=RepositoryResponse)
async def get_repository(
    repo_id: int,
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
) -> Any:
    """Get a repository by ID."""
    repo = db.query(Repository).filter(Repository.id == repo_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")
    return repo


@app.post("/commits", response_model=CommitResponse)
async def create_commit(
    commit: CommitCreate,
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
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
        parent_sha=commit.parent_sha,
    )
    db.add(db_commit)
    db.commit()
    db.refresh(db_commit)
    return db_commit


@app.get("/commits", response_model=list[CommitResponse])
async def list_commits(
    repository_id: int | None = None,
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
) -> Any:
    """List commits, optionally filtered by repository."""
    query = db.query(Commit)
    if repository_id:
        query = query.filter(Commit.repository_id == repository_id)
    return query.order_by(Commit.created_at.desc()).all()


@app.get("/commits/{commit_id}", response_model=CommitResponse)
async def get_commit(
    commit_id: int,
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
) -> Any:
    """Get a commit by ID."""
    commit = db.query(Commit).filter(Commit.id == commit_id).first()
    if not commit:
        raise HTTPException(status_code=404, detail="Commit not found")
    return commit


@app.post("/refs", response_model=RefResponse)
async def create_ref(
    ref: RefCreate,
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
) -> Any:
    """Create a new reference."""
    db_ref = Ref(
        name=ref.name,
        ref_type=ref.ref_type,
        target_sha=ref.target_sha,
        repository_id=ref.repository_id,
    )
    db.add(db_ref)
    db.commit()
    db.refresh(db_ref)
    return db_ref


@app.get("/refs", response_model=list[RefResponse])
async def list_refs(
    repository_id: int | None = None,
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
) -> Any:
    """List references, optionally filtered by repository."""
    query = db.query(Ref)
    if repository_id:
        query = query.filter(Ref.repository_id == repository_id)
    return query.all()


@app.get("/refs/{ref_id}", response_model=RefResponse)
async def get_ref(
    ref_id: int,
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
) -> Any:
    """Get a reference by ID."""
    ref = db.query(Ref).filter(Ref.id == ref_id).first()
    if not ref:
        raise HTTPException(status_code=404, detail="Reference not found")
    return ref


@app.post("/remotes", response_model=RemoteResponse)
async def create_remote(
    remote: RemoteCreate,
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
) -> Any:
    """Create a new remote."""
    db_remote = Remote(name=remote.name, url=remote.url, repository_id=remote.repository_id)
    db.add(db_remote)
    db.commit()
    db.refresh(db_remote)
    return db_remote


@app.get("/remotes", response_model=list[RemoteResponse])
async def list_remotes(
    repository_id: int | None = None,
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
) -> Any:
    """List remotes, optionally filtered by repository."""
    query = db.query(Remote)
    if repository_id:
        query = query.filter(Remote.repository_id == repository_id)
    return query.all()


@app.get("/remotes/{remote_id}", response_model=RemoteResponse)
async def get_remote(
    remote_id: int,
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
) -> Any:
    """Get a remote by ID."""
    remote = db.query(Remote).filter(Remote.id == remote_id).first()
    if not remote:
        raise HTTPException(status_code=404, detail="Remote not found")
    return remote


@app.post("/search", response_model=SearchResponse)
async def search(
    request: SearchRequest,
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
) -> Any:
    """Search for data using Solr."""
    # TODO: Implement actual Solr search integration
    # For now, return empty results
    return SearchResponse(results=[], total=0, limit=request.limit, offset=request.offset)


@app.get("/objects/{sha256}")
async def get_object(
    sha256: str,
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
) -> Any:
    """Get object by SHA-256 hash."""
    # TODO: Implement object retrieval from S3
    raise HTTPException(status_code=404, detail="Object not found")


@app.post("/objects")
async def create_object(
    sha256: str,
    content: bytes,
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
) -> Any:
    """Create or update object."""
    # TODO: Implement object storage to S3
    return {"sha256": sha256, "status": "stored"}


# Metadata endpoints
@app.post("/metadata/objects", response_model=MetadataResponse)
async def create_object_metadata(
    request: MetadataRequest,
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
) -> Any:
    """Create object metadata with JSON-LD validation."""
    # TODO: Implement metadata storage with SHACL validation
    return MetadataResponse(
        id="bl:obj:sha256:test",
        metadata=request.metadata,
        created=datetime.utcnow(),
        updated=datetime.utcnow(),
    )


@app.get("/metadata/objects/{object_id}", response_model=MetadataResponse)
async def get_object_metadata(
    object_id: str,
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
) -> Any:
    """Get object metadata as compacted JSON-LD."""
    # TODO: Implement metadata retrieval
    raise HTTPException(status_code=404, detail="Object metadata not found")


@app.post("/metadata/agents", response_model=MetadataResponse)
async def create_agent_metadata(
    request: MetadataRequest,
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
) -> Any:
    """Create agent metadata (Person/Organization) with FOAF validation."""
    # TODO: Implement agent metadata storage
    return MetadataResponse(
        id="urn:uuid:test",
        metadata=request.metadata,
        created=datetime.utcnow(),
        updated=datetime.utcnow(),
    )


@app.get("/metadata/agents", response_model=list[MetadataResponse])
async def list_agents(
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
) -> Any:
    """List all agents (Person/Organization)."""
    # TODO: Implement agent listing
    return []


@app.get("/metadata/export")
async def export_metadata(
    format: str = "ttl",
    db: Any = Depends(lambda: next(get_db(get_config().postgres))),  # type: ignore[arg-type]
) -> Any:
    """Export all metadata in specified format (ttl, nquads, jsonld)."""
    # TODO: Implement metadata export
    return {"format": format, "data": "Export not yet implemented"}


# Health check endpoints
@app.get("/health/db")
async def health_database() -> dict[str, Any]:
    """Check database health with timeout."""
    try:
        from blacklake.db.session import check_database_health

        is_healthy = check_database_health()
        if is_healthy:
            return {"status": "healthy", "database": "connected"}
        else:
            return {"status": "unhealthy", "database": "disconnected"}
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        return {"status": "unhealthy", "database": "error", "error": str(e)}


@app.get("/health/ha")
async def health_ha() -> dict[str, Any]:
    """Check Patroni HA cluster health."""
    try:
        from blacklake.db.session import check_ha_health

        is_healthy = check_ha_health()
        if is_healthy:
            return {"status": "healthy", "ha": "cluster_healthy"}
        else:
            return {"status": "degraded", "ha": "cluster_issues"}
    except Exception as e:
        logger.error(f"HA health check failed: {e}")
        return {"status": "unhealthy", "ha": "error", "error": str(e)}


# Metadata API endpoints
class MetadataSuggestionRequest(BaseModel):
    file_path: str
    extractors: list[str] | None = None
    policy: str | None = None
    llm_enrich: bool = False


class MetadataValidationRequest(BaseModel):
    file_path: str
    policy: str | None = None


class MetadataApplyRequest(BaseModel):
    file_path: str
    metadata: dict[str, Any]
    policy: str | None = None


@app.post("/metadata/suggest")
async def suggest_metadata(request: MetadataSuggestionRequest) -> dict[str, Any]:
    """Suggest metadata for a file."""
    try:
        from blacklake.metadata.api import MetadataAPI
        from pathlib import Path
        
        # Get repository path
        repo_path = Path.cwd()  # In production, this should be configurable
        
        # Initialize API
        solr_url = "http://localhost:8983/solr/blacklake"  # Should be configurable
        api = MetadataAPI(repo_path, solr_url)
        
        # Get suggestions
        result = api.suggest_metadata(
            Path(request.file_path),
            extractors=request.extractors,
            policy=request.policy,
            llm_enrich=request.llm_enrich
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Metadata suggestion failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/metadata/validate")
async def validate_metadata(request: MetadataValidationRequest) -> dict[str, Any]:
    """Validate metadata for a file."""
    try:
        from blacklake.metadata.api import MetadataAPI
        from pathlib import Path
        
        # Get repository path
        repo_path = Path.cwd()  # In production, this should be configurable
        
        # Initialize API
        solr_url = "http://localhost:8983/solr/blacklake"  # Should be configurable
        api = MetadataAPI(repo_path, solr_url)
        
        # Validate metadata
        result = api.validate_metadata(
            Path(request.file_path),
            policy=request.policy
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Metadata validation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/metadata/apply")
async def apply_metadata(request: MetadataApplyRequest) -> dict[str, Any]:
    """Apply metadata to a file."""
    try:
        from blacklake.metadata.api import MetadataAPI
        from pathlib import Path
        
        # Get repository path
        repo_path = Path.cwd()  # In production, this should be configurable
        
        # Initialize API
        solr_url = "http://localhost:8983/solr/blacklake"  # Should be configurable
        api = MetadataAPI(repo_path, solr_url)
        
        # Apply metadata
        result = api.apply_metadata(
            Path(request.file_path),
            request.metadata,
            policy=request.policy
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Metadata application failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/metadata/vocab/{field}")
async def get_vocabulary(field: str, limit: int = 50) -> dict[str, Any]:
    """Get controlled vocabulary for a field."""
    try:
        from blacklake.metadata.api import MetadataAPI
        from pathlib import Path
        
        # Get repository path
        repo_path = Path.cwd()  # In production, this should be configurable
        
        # Initialize API
        solr_url = "http://localhost:8983/solr/blacklake"  # Should be configurable
        api = MetadataAPI(repo_path, solr_url)
        
        # Get vocabulary
        result = api.get_vocabulary(field, limit)
        
        return result
        
    except Exception as e:
        logger.error(f"Vocabulary retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/metadata/extractors")
async def get_extractors() -> dict[str, Any]:
    """Get available metadata extractors."""
    try:
        from blacklake.metadata.api import MetadataAPI
        from pathlib import Path
        
        # Get repository path
        repo_path = Path.cwd()  # In production, this should be configurable
        
        # Initialize API
        api = MetadataAPI(repo_path)
        
        # Get extractors
        result = api.get_extractors()
        
        return result
        
    except Exception as e:
        logger.error(f"Extractor retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/metadata/policies")
async def get_policies() -> dict[str, Any]:
    """Get available metadata policies."""
    try:
        from blacklake.metadata.api import MetadataAPI
        from pathlib import Path
        
        # Get repository path
        repo_path = Path.cwd()  # In production, this should be configurable
        
        # Initialize API
        api = MetadataAPI(repo_path)
        
        # Get policies
        result = api.get_policies()
        
        return result
        
    except Exception as e:
        logger.error(f"Policy retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    try:
        import uvicorn  # type: ignore[import-not-found]

        uvicorn.run(app, host="0.0.0.0", port=8000)
    except ImportError:
        print("uvicorn not installed. Install with: pip install 'blacklake[server]'")
