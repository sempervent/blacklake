"""Tests for repository module."""

import tempfile
from pathlib import Path

from blacklake.config import BlacklakeConfig, S3Config
from blacklake.objects import Author
from blacklake.repository import find_repository, init_repository


def test_repository_initialization() -> None:
    """Test repository initialization."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = Path(tmpdir)

        # Create S3 configuration
        s3_config = S3Config(
            endpoint="https://s3.amazonaws.com",
            bucket="test-bucket",
            region="us-east-1",
        )
        config = BlacklakeConfig(s3=s3_config)

        # Initialize repository
        repo = init_repository(repo_path, config)
        assert repo is not None
        assert repo.is_initialized()

        # Test configuration loading
        loaded_config = repo.load_config()
        assert loaded_config is not None
        assert loaded_config.s3.bucket == "test-bucket"


def test_repository_references() -> None:
    """Test repository reference management."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = Path(tmpdir)

        # Create repository
        s3_config = S3Config(endpoint="https://s3.amazonaws.com", bucket="test-bucket")
        config = BlacklakeConfig(s3=s3_config)
        repo = init_repository(repo_path, config)
        assert repo is not None

        # Test HEAD management
        assert repo.get_head() == "refs/heads/main"

        # Test reference management
        test_sha = "abcd1234567890"
        assert repo.set_ref("refs/heads/test", test_sha)
        assert repo.get_ref("refs/heads/test") == test_sha

        # Test branch management
        assert repo.create_branch("feature-branch")
        branches = repo.list_branches()
        assert "main" in branches
        assert "feature-branch" in branches

        # Test tag management
        author = Author(name="Test User", email="test@example.com")
        assert repo.create_tag("v1.0.0", test_sha, author, "Test tag")
        tags = repo.list_tags()
        assert "v1.0.0" in tags

        # Test checkout
        assert repo.checkout("feature-branch")
        assert repo.get_current_branch() == "feature-branch"

        # Test reference listing
        refs = repo.list_refs()
        assert "refs/heads/main" in refs
        assert "refs/heads/feature-branch" in refs
        assert "refs/tags/v1.0.0" in refs


def test_repository_remotes() -> None:
    """Test repository remote management."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = Path(tmpdir)

        # Create repository
        s3_config = S3Config(endpoint="https://s3.amazonaws.com", bucket="test-bucket")
        config = BlacklakeConfig(s3=s3_config)
        repo = init_repository(repo_path, config)
        assert repo is not None

        # Test remote management
        assert repo.add_remote("origin", "https://example.com/repo.git")
        assert repo.add_remote("backup", "https://backup.com/repo.git")

        remotes = repo.list_remotes()
        assert "origin" in remotes
        assert "backup" in remotes

        # Test remote configuration
        origin_config = repo.get_remote_config("origin")
        assert origin_config is not None
        assert origin_config["url"] == "https://example.com/repo.git"

        # Test remote removal
        assert repo.remove_remote("backup")
        remotes = repo.list_remotes()
        assert "origin" in remotes
        assert "backup" not in remotes


def test_find_repository() -> None:
    """Test repository discovery."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = Path(tmpdir)

        # Should not find repository in empty directory
        repo = find_repository(repo_path)
        assert repo is None

        # Create repository
        s3_config = S3Config(endpoint="https://s3.amazonaws.com", bucket="test-bucket")
        config = BlacklakeConfig(s3=s3_config)
        repo = init_repository(repo_path, config)
        assert repo is not None

        # Should find repository
        found_repo = find_repository(repo_path)
        assert found_repo is not None
        assert found_repo.repo_path == repo_path

        # Should find repository from subdirectory
        subdir = repo_path / "subdir"
        subdir.mkdir()
        found_repo = find_repository(subdir)
        assert found_repo is not None
        assert found_repo.repo_path == repo_path


def test_repository_working_tree_status() -> None:
    """Test repository working tree status."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = Path(tmpdir)

        # Create repository
        s3_config = S3Config(endpoint="https://s3.amazonaws.com", bucket="test-bucket")
        config = BlacklakeConfig(s3=s3_config)
        repo = init_repository(repo_path, config)
        assert repo is not None

        # Test working tree status
        status = repo.get_working_tree_status()
        assert "branch" in status
        assert "commit" in status
        assert "staged_files" in status
        assert "modified_files" in status
        assert "untracked_files" in status

        # Should have initial commit
        assert status["branch"] == "main"
        assert status["commit"] is not None


def test_repository_commit_history() -> None:
    """Test repository commit history."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = Path(tmpdir)

        # Create repository
        s3_config = S3Config(endpoint="https://s3.amazonaws.com", bucket="test-bucket")
        config = BlacklakeConfig(s3=s3_config)
        repo = init_repository(repo_path, config)
        assert repo is not None

        # Test commit history
        history = repo.get_commit_history(limit=10)
        assert len(history) >= 1  # Should have initial commit

        # Test with specific commit
        current_commit = repo.get_current_commit()
        if current_commit:
            history = repo.get_commit_history(current_commit, limit=5)
            assert len(history) >= 1
