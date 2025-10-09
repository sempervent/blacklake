"""Tests for configuration module."""

import tempfile
from pathlib import Path

import pytest

from blacklake.config import (
    BlacklakeConfig,
    PostgresConfig,
    S3Config,
    SolrConfig,
)


@pytest.mark.unit
def test_s3_config() -> None:
    """Test S3Config model."""
    config = S3Config(
        endpoint="https://s3.amazonaws.com",
        bucket="test-bucket",
        region="us-east-1",
    )
    assert config.endpoint == "https://s3.amazonaws.com"
    assert config.bucket == "test-bucket"
    assert config.region == "us-east-1"


@pytest.mark.unit
def test_solr_config() -> None:
    """Test SolrConfig model."""
    config = SolrConfig(
        url="http://localhost:8983/solr",
        collection="blacklake",
    )
    assert config.url == "http://localhost:8983/solr"
    assert config.collection == "blacklake"


@pytest.mark.unit
def test_postgres_config() -> None:
    """Test PostgresConfig model."""
    config = PostgresConfig(
        host="localhost",
        port=5432,
        database="blacklake",
        username="user",
        password="pass",
    )
    assert config.host == "localhost"
    assert config.port == 5432
    assert "postgresql://" in config.connection_string
    assert "user:pass" in config.connection_string


@pytest.mark.unit
def test_blacklake_config() -> None:
    """Test BlacklakeConfig model."""
    config = BlacklakeConfig(
        s3=S3Config(
            endpoint="https://s3.amazonaws.com",
            bucket="test-bucket",
        )
    )
    assert config.s3.bucket == "test-bucket"
    assert config.solr is None
    assert config.postgres is None


@pytest.mark.unit
def test_blacklake_config_load_save() -> None:
    """Test loading and saving configuration."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / "config.yaml"

        # Create config
        config = BlacklakeConfig(
            s3=S3Config(
                endpoint="https://s3.amazonaws.com",
                bucket="test-bucket",
            )
        )

        # Save config
        config.save(config_path)
        assert config_path.exists()

        # Load config
        loaded = BlacklakeConfig.load(config_path)
        assert loaded.s3.bucket == "test-bucket"
