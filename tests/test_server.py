"""Tests for server API."""

import pytest

try:
    from fastapi.testclient import TestClient

    from blacklake.server.app import app

    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False


@pytest.mark.unit
@pytest.mark.skipif(not FASTAPI_AVAILABLE, reason="FastAPI not installed")
def test_root() -> None:
    """Test root endpoint."""
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Blacklake API"
    assert "version" in data


@pytest.mark.unit
@pytest.mark.skipif(not FASTAPI_AVAILABLE, reason="FastAPI not installed")
def test_health() -> None:
    """Test health endpoint."""
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
