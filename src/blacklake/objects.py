"""Core object store implementation for blacklake."""

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class Author(BaseModel):
    """Author information for commits and tags."""

    name: str = Field(description="Author name")
    email: str = Field(description="Author email")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class BlobObject(BaseModel):
    """Blob object representing file content."""

    sha256: str = Field(description="Content hash")
    size: int = Field(description="Size in bytes")
    content_type: str = Field(default="application/octet-stream", description="MIME type")
    encoding: str = Field(default="utf-8", description="Content encoding")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: dict[str, Any] = Field(default_factory=dict, description="Custom metadata")

    @classmethod
    def from_content(
        cls,
        content: bytes,
        content_type: str = "application/octet-stream",
        encoding: str = "utf-8",
        metadata: dict[str, Any] | None = None,
    ) -> "BlobObject":
        """Create blob object from content."""
        sha256 = hashlib.sha256(content).hexdigest()
        return cls(
            sha256=sha256,
            size=len(content),
            content_type=content_type,
            encoding=encoding,
            metadata=metadata or {},
        )


class TreeEntry(BaseModel):
    """Tree entry representing a file or directory."""

    name: str = Field(description="File/directory name")
    mode: int = Field(description="File permissions (octal)")
    object_type: str = Field(description="Object type: 'blob' or 'tree'")
    sha256: str = Field(description="Referenced object hash")
    size: int = Field(description="Size in bytes (for blobs)")


class TreeObject(BaseModel):
    """Tree object representing directory structure."""

    sha256: str = Field(description="Tree hash")
    entries: list[TreeEntry] = Field(default_factory=list, description="Tree entries")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @classmethod
    def from_entries(cls, entries: list[TreeEntry]) -> "TreeObject":
        """Create tree object from entries."""
        # Sort entries for consistent hashing
        sorted_entries = sorted(entries, key=lambda e: e.name)
        content = json.dumps([entry.model_dump() for entry in sorted_entries], sort_keys=True)
        sha256 = hashlib.sha256(content.encode()).hexdigest()
        return cls(sha256=sha256, entries=sorted_entries)


class CommitObject(BaseModel):
    """Commit object representing a snapshot."""

    sha256: str = Field(description="Commit hash")
    tree_sha256: str = Field(description="Root tree reference")
    parent_sha256s: list[str] = Field(default_factory=list, description="Parent commits")
    author: Author = Field(description="Commit author")
    committer: Author = Field(description="Commit committer")
    message: str = Field(description="Commit message")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: dict[str, Any] = Field(default_factory=dict, description="Custom metadata")

    @classmethod
    def create(
        cls,
        tree_sha256: str,
        parent_sha256s: list[str],
        author: Author,
        committer: Author,
        message: str,
        metadata: dict[str, Any] | None = None,
    ) -> "CommitObject":
        """Create commit object."""
        # Create content for hashing
        content = {
            "tree": tree_sha256,
            "parents": parent_sha256s,
            "author": author.model_dump(),
            "committer": committer.model_dump(),
            "message": message,
            "timestamp": datetime.utcnow().isoformat(),
            "metadata": metadata or {},
        }
        content_str = json.dumps(content, sort_keys=True, default=str)
        sha256 = hashlib.sha256(content_str.encode()).hexdigest()

        return cls(
            sha256=sha256,
            tree_sha256=tree_sha256,
            parent_sha256s=parent_sha256s,
            author=author,
            committer=committer,
            message=message,
            metadata=metadata or {},
        )


class TagObject(BaseModel):
    """Tag object representing a named reference."""

    name: str = Field(description="Tag name")
    target_sha256: str = Field(description="Referenced commit")
    tagger: Author = Field(description="Tag creator")
    message: str = Field(description="Tag message")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    tag_type: str = Field(default="annotated", description="Tag type: 'lightweight' or 'annotated'")


class ObjectStore:
    """Local object store implementation."""

    def __init__(self, repo_path: Path) -> None:
        """Initialize object store."""
        self.repo_path = repo_path
        self.objects_path = repo_path / "objects"
        self.objects_path.mkdir(parents=True, exist_ok=True)

    def _get_object_path(self, sha256: str) -> Path:
        """Get path for object with given SHA-256."""
        return self.objects_path / sha256[:2] / sha256[2:]

    def store_blob(self, blob: BlobObject, content: bytes) -> bool:
        """Store blob object and content."""
        try:
            obj_path = self._get_object_path(blob.sha256)
            obj_path.parent.mkdir(parents=True, exist_ok=True)

            # Store content
            with open(obj_path, "wb") as f:
                f.write(content)

            # Store metadata
            metadata_path = obj_path.with_suffix(".json")
            with open(metadata_path, "w") as f:
                json.dump(blob.model_dump(), f, default=str)

            return True
        except Exception:
            return False

    def retrieve_blob(self, sha256: str) -> BlobObject | None:
        """Retrieve blob object."""
        try:
            obj_path = self._get_object_path(sha256)
            metadata_path = obj_path.with_suffix(".json")

            if not metadata_path.exists():
                return None

            with open(metadata_path) as f:
                data = json.load(f)
                return BlobObject.model_validate(data)
        except Exception:
            return None

    def retrieve_blob_content(self, sha256: str) -> bytes | None:
        """Retrieve blob content."""
        try:
            obj_path = self._get_object_path(sha256)
            if not obj_path.exists():
                return None

            with open(obj_path, "rb") as f:
                return f.read()
        except Exception:
            return None

    def store_tree(self, tree: TreeObject) -> bool:
        """Store tree object."""
        try:
            obj_path = self._get_object_path(tree.sha256)
            obj_path.parent.mkdir(parents=True, exist_ok=True)

            # Store tree data
            with open(obj_path, "w") as f:
                json.dump(tree.model_dump(), f, default=str)

            return True
        except Exception:
            return False

    def retrieve_tree(self, sha256: str) -> TreeObject | None:
        """Retrieve tree object."""
        try:
            obj_path = self._get_object_path(sha256)
            if not obj_path.exists():
                return None

            with open(obj_path) as f:
                data = json.load(f)
                return TreeObject.model_validate(data)
        except Exception:
            return None

    def store_commit(self, commit: CommitObject) -> bool:
        """Store commit object."""
        try:
            obj_path = self._get_object_path(commit.sha256)
            obj_path.parent.mkdir(parents=True, exist_ok=True)

            # Store commit data
            with open(obj_path, "w") as f:
                json.dump(commit.model_dump(), f, default=str)

            return True
        except Exception:
            return False

    def retrieve_commit(self, sha256: str) -> CommitObject | None:
        """Retrieve commit object."""
        try:
            obj_path = self._get_object_path(sha256)
            if not obj_path.exists():
                return None

            with open(obj_path) as f:
                data = json.load(f)
                return CommitObject.model_validate(data)
        except Exception:
            return None

    def store_tag(self, tag: TagObject) -> bool:
        """Store tag object."""
        try:
            obj_path = self._get_object_path(tag.name)
            obj_path.parent.mkdir(parents=True, exist_ok=True)

            # Store tag data
            with open(obj_path, "w") as f:
                json.dump(tag.model_dump(), f, default=str)

            return True
        except Exception:
            return False

    def retrieve_tag(self, name: str) -> TagObject | None:
        """Retrieve tag object."""
        try:
            obj_path = self._get_object_path(name)
            if not obj_path.exists():
                return None

            with open(obj_path) as f:
                data = json.load(f)
                return TagObject.model_validate(data)
        except Exception:
            return None

    def object_exists(self, sha256: str) -> bool:
        """Check if object exists."""
        obj_path = self._get_object_path(sha256)
        return obj_path.exists()

    def delete_object(self, sha256: str) -> bool:
        """Delete object."""
        try:
            obj_path = self._get_object_path(sha256)
            if obj_path.exists():
                obj_path.unlink()
                # Also remove metadata if it exists
                metadata_path = obj_path.with_suffix(".json")
                if metadata_path.exists():
                    metadata_path.unlink()
                return True
            return False
        except Exception:
            return False

    def list_objects(self, prefix: str = "") -> list[str]:
        """List all object hashes with optional prefix."""
        objects = []
        try:
            for obj_dir in self.objects_path.iterdir():
                if obj_dir.is_dir():
                    for obj_file in obj_dir.iterdir():
                        if obj_file.is_file() and not obj_file.name.endswith(".json"):
                            sha256 = obj_dir.name + obj_file.name
                            if sha256.startswith(prefix):
                                objects.append(sha256)
        except Exception:
            pass
        return sorted(objects)
