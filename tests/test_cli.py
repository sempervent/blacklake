"""Tests for CLI module."""

import pytest
from click.testing import CliRunner

from blacklake.cli import cli


@pytest.mark.unit
def test_cli_version() -> None:
    """Test CLI version command."""
    runner = CliRunner()
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.output


def test_cli_help() -> None:
    """Test CLI help command."""
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "blacklake" in result.output.lower()


@pytest.mark.unit
def test_init_command() -> None:
    """Test init command."""
    runner = CliRunner()
    result = runner.invoke(
        cli,
        [
            "init",
            "--s3-endpoint",
            "https://s3.amazonaws.com",
            "--s3-bucket",
            "test-bucket",
        ],
    )
    assert result.exit_code == 0
    # Should either initialize or report already initialized
    assert "Initialized" in result.output or "already initialized" in result.output.lower()


@pytest.mark.unit
def test_status_command() -> None:
    """Test status command."""
    runner = CliRunner()
    result = runner.invoke(cli, ["status"])
    assert result.exit_code == 0
    assert "branch" in result.output.lower()


@pytest.mark.unit
def test_add_command_no_files() -> None:
    """Test add command with no files."""
    runner = CliRunner()
    result = runner.invoke(cli, ["add"])
    assert result.exit_code == 0
    assert "files" in result.output.lower()


@pytest.mark.unit
def test_commit_command() -> None:
    """Test commit command."""
    runner = CliRunner()
    result = runner.invoke(cli, ["commit", "-m", "Test commit"])
    assert result.exit_code == 0
    assert "committed" in result.output.lower()


@pytest.mark.unit
def test_push_command() -> None:
    """Test push command."""
    runner = CliRunner()
    result = runner.invoke(cli, ["push"])
    assert result.exit_code == 0
    assert "pushed" in result.output.lower()


@pytest.mark.unit
def test_pull_command() -> None:
    """Test pull command."""
    runner = CliRunner()
    result = runner.invoke(cli, ["pull"])
    assert result.exit_code == 0
    assert "pulled" in result.output.lower()


@pytest.mark.unit
def test_log_command() -> None:
    """Test log command."""
    runner = CliRunner()
    result = runner.invoke(cli, ["log"])
    assert result.exit_code == 0
    assert "commit" in result.output.lower()


@pytest.mark.unit
def test_search_command() -> None:
    """Test search command."""
    runner = CliRunner()
    result = runner.invoke(cli, ["search", "test query"])
    assert result.exit_code == 0
    assert "searching" in result.output.lower()


@pytest.mark.unit
def test_index_command() -> None:
    """Test index command."""
    runner = CliRunner()
    result = runner.invoke(cli, ["index", "test.txt"])
    assert result.exit_code == 0
    assert "indexed" in result.output.lower()
