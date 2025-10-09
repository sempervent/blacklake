"""Tests for objects module."""

import tempfile
from datetime import datetime
from pathlib import Path

from blacklake.objects import (
    Author,
    BlobObject,
    CommitObject,
    ObjectStore,
    TagObject,
    TreeEntry,
    TreeObject,
)


def test_author() -> None:
    """Test Author model."""
    author = Author(name="Test User", email="test@example.com")
    assert author.name == "Test User"
    assert author.email == "test@example.com"
    assert isinstance(author.timestamp, datetime)


def test_blob_object() -> None:
    """Test BlobObject model."""
    content = b"test content"
    blob = BlobObject.from_content(content, "text/plain", "utf-8")

    assert blob.size == len(content)
    assert blob.content_type == "text/plain"
    assert blob.encoding == "utf-8"
    assert len(blob.sha256) == 64  # SHA-256 hex length


def test_tree_entry() -> None:
    """Test TreeEntry model."""
    entry = TreeEntry(name="test.txt", mode=0o644, object_type="blob", sha256="abcd1234", size=100)

    assert entry.name == "test.txt"
    assert entry.mode == 0o644
    assert entry.object_type == "blob"
    assert entry.sha256 == "abcd1234"
    assert entry.size == 100


def test_tree_object() -> None:
    """Test TreeObject model."""
    entries = [
        TreeEntry(name="file1.txt", mode=0o644, object_type="blob", sha256="abc123", size=100),
        TreeEntry(name="file2.txt", mode=0o644, object_type="blob", sha256="def456", size=200),
    ]

    tree = TreeObject.from_entries(entries)

    assert len(tree.entries) == 2
    assert tree.entries[0].name == "file1.txt"  # Should be sorted
    assert tree.entries[1].name == "file2.txt"
    assert len(tree.sha256) == 64


def test_commit_object() -> None:
    """Test CommitObject model."""
    author = Author(name="Test User", email="test@example.com")
    committer = Author(name="Test User", email="test@example.com")

    commit = CommitObject.create(
        tree_sha256="tree123",
        parent_sha256s=["parent1", "parent2"],
        author=author,
        committer=committer,
        message="Test commit",
        metadata={"key": "value"},
    )

    assert commit.tree_sha256 == "tree123"
    assert len(commit.parent_sha256s) == 2
    assert commit.author.name == "Test User"
    assert commit.committer.name == "Test User"
    assert commit.message == "Test commit"
    assert commit.metadata["key"] == "value"
    assert len(commit.sha256) == 64


def test_tag_object() -> None:
    """Test TagObject model."""
    tagger = Author(name="Test User", email="test@example.com")

    tag = TagObject(
        name="v1.0.0",
        target_sha256="commit123",
        tagger=tagger,
        message="Release v1.0.0",
        tag_type="annotated",
    )

    assert tag.name == "v1.0.0"
    assert tag.target_sha256 == "commit123"
    assert tag.tagger.name == "Test User"
    assert tag.message == "Release v1.0.0"
    assert tag.tag_type == "annotated"


def test_object_store() -> None:
    """Test ObjectStore functionality."""
    with tempfile.TemporaryDirectory() as tmpdir:
        store = ObjectStore(Path(tmpdir))

        # Test blob storage
        content = b"test content"
        blob = BlobObject.from_content(content)

        assert store.store_blob(blob, content)
        assert store.object_exists(blob.sha256)

        retrieved_blob = store.retrieve_blob(blob.sha256)
        assert retrieved_blob is not None
        assert retrieved_blob.sha256 == blob.sha256

        retrieved_content = store.retrieve_blob_content(blob.sha256)
        assert retrieved_content == content

        # Test tree storage
        entries = [
            TreeEntry(
                name="file1.txt",
                mode=0o644,
                object_type="blob",
                sha256="abc123",
                size=100,
            )
        ]
        tree = TreeObject.from_entries(entries)

        assert store.store_tree(tree)
        retrieved_tree = store.retrieve_tree(tree.sha256)
        assert retrieved_tree is not None
        assert retrieved_tree.sha256 == tree.sha256

        # Test commit storage
        author = Author(name="Test User", email="test@example.com")
        commit = CommitObject.create(
            tree_sha256=tree.sha256,
            parent_sha256s=[],
            author=author,
            committer=author,
            message="Test commit",
        )

        assert store.store_commit(commit)
        retrieved_commit = store.retrieve_commit(commit.sha256)
        assert retrieved_commit is not None
        assert retrieved_commit.sha256 == commit.sha256

        # Test tag storage
        tag = TagObject(
            name="v1.0.0",
            target_sha256=commit.sha256,
            tagger=author,
            message="Test tag",
        )

        assert store.store_tag(tag)
        retrieved_tag = store.retrieve_tag(tag.name)
        assert retrieved_tag is not None
        assert retrieved_tag.name == tag.name

        # Test object listing
        objects = store.list_objects()
        assert len(objects) >= 1  # At least the blob

        # Test object deletion
        assert store.delete_object(blob.sha256)
        assert not store.object_exists(blob.sha256)
