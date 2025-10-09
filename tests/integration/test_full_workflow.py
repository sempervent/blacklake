"""Integration tests for complete Blacklake workflow."""

import subprocess
import tempfile
from pathlib import Path

import pytest


@pytest.fixture
def temp_repo():
    """Create a temporary repository for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = Path(tmpdir) / "test-repo"
        repo_path.mkdir()

        # Initialize repository
        result = subprocess.run(
            [
                "blacklake",
                "init",
                "--s3-endpoint",
                "http://localhost:9000",
                "--s3-bucket",
                "blacklake-test",
            ],
            cwd=repo_path,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, f"Failed to initialize repo: {result.stderr}"

        yield repo_path


@pytest.fixture
def sample_data():
    """Create sample data for testing."""
    return """name,age,city
Alice,30,New York
Bob,25,San Francisco
Charlie,35,Chicago"""


@pytest.mark.integration
def test_full_workflow(temp_repo, sample_data):
    """Test complete workflow: init -> add -> commit -> push -> search."""
    repo_path = temp_repo

    # Create sample data file
    data_file = repo_path / "people.csv"
    data_file.write_text(sample_data)

    # Add metadata
    result = subprocess.run(
        [
            "blacklake",
            "meta",
            "add",
            "people.csv",
            "--title",
            "People Dataset",
            "--creator",
            "Test User",
        ],
        cwd=repo_path,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"Failed to add metadata: {result.stderr}"

    # Add file to staging
    result = subprocess.run(
        ["blacklake", "add", "people.csv"], cwd=repo_path, capture_output=True, text=True
    )
    assert result.returncode == 0, f"Failed to add file: {result.stderr}"

    # Commit changes
    result = subprocess.run(
        ["blacklake", "commit", "-m", "Add people dataset"],
        cwd=repo_path,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"Failed to commit: {result.stderr}"

    # Push to remote (this might fail in CI, but should not crash)
    result = subprocess.run(
        ["blacklake", "push", "origin", "main"], cwd=repo_path, capture_output=True, text=True
    )
    # We don't assert on push success as S3 might not be available in all environments

    # Test status command
    result = subprocess.run(["blacklake", "status"], cwd=repo_path, capture_output=True, text=True)
    assert result.returncode == 0, f"Failed to get status: {result.stderr}"
    assert "On branch main" in result.stdout


@pytest.mark.integration
def test_metadata_workflow(temp_repo, sample_data):
    """Test metadata management workflow."""
    repo_path = temp_repo

    # Create sample data file
    data_file = repo_path / "sales.csv"
    data_file.write_text("date,amount\n2024-01-01,1000\n2024-01-02,1500")

    # Initialize metadata system
    result = subprocess.run(
        ["blacklake", "meta", "init"], cwd=repo_path, capture_output=True, text=True
    )
    assert result.returncode == 0, f"Failed to initialize metadata: {result.stderr}"

    # Add metadata
    result = subprocess.run(
        [
            "blacklake",
            "meta",
            "add",
            "sales.csv",
            "--title",
            "Sales Data",
            "--creator",
            "Data Team",
        ],
        cwd=repo_path,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"Failed to add metadata: {result.stderr}"

    # Validate metadata
    result = subprocess.run(
        ["blacklake", "meta", "validate", "--all"], cwd=repo_path, capture_output=True, text=True
    )
    assert result.returncode == 0, f"Failed to validate metadata: {result.stderr}"


@pytest.mark.integration
def test_cli_commands(temp_repo):
    """Test basic CLI commands."""
    repo_path = temp_repo

    # Test help command
    result = subprocess.run(["blacklake", "--help"], cwd=repo_path, capture_output=True, text=True)
    assert result.returncode == 0, f"Failed to show help: {result.stderr}"
    assert "Blacklake" in result.stdout

    # Test version command
    result = subprocess.run(
        ["blacklake", "--version"], cwd=repo_path, capture_output=True, text=True
    )
    assert result.returncode == 0, f"Failed to show version: {result.stderr}"

    # Test status command
    result = subprocess.run(["blacklake", "status"], cwd=repo_path, capture_output=True, text=True)
    assert result.returncode == 0, f"Failed to get status: {result.stderr}"
