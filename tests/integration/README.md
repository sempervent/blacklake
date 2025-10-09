# Integration Tests

This directory contains integration tests for Blacklake that require external services (PostgreSQL, Solr, MinIO).

## Running Integration Tests

### Prerequisites

1. **Docker and Docker Compose** must be installed
2. **Blacklake** must be installed: `pip install -e .`
3. **Test dependencies** must be installed: `pip install -e ".[dev,server]"`

### Quick Start

Run the integration test script:

```bash
./scripts/test-integration.sh
```

This script will:
1. Start all required services with `docker-compose up -d`
2. Wait for services to be ready
3. Run integration tests
4. Clean up services

### Manual Testing

If you prefer to run tests manually:

```bash
# Start services
docker-compose up -d

# Wait for services to be ready (check logs)
docker-compose logs

# Set environment variables
export DATABASE_URL="postgresql://blacklake:blacklake@localhost:5432/blacklake"
export SOLR_URL="http://localhost:8983/solr/blacklake"
export S3_ENDPOINT="http://localhost:9000"
export S3_BUCKET="blacklake-test"
export S3_ACCESS_KEY="minioadmin"
export S3_SECRET_KEY="minioadmin"

# Run integration tests
pytest tests/integration/ -v

# Clean up
docker-compose down -v
```

### Running Specific Tests

```bash
# Run only integration tests
pytest -m integration

# Run only unit tests (no external services)
pytest -m unit

# Run all tests
pytest
```

## Test Structure

- `test_full_workflow.py` - Complete end-to-end workflow tests
- `test_metadata_workflow.py` - Metadata management tests
- `test_cli_commands.py` - CLI command tests

## Services Required

- **PostgreSQL** (port 5432) - Database for metadata storage
- **Solr** (port 8983) - Search engine for full-text search
- **MinIO** (port 9000) - S3-compatible object storage

## Troubleshooting

### Services Not Starting

If services fail to start:

```bash
# Check service status
docker-compose ps

# Check logs
docker-compose logs postgres
docker-compose logs solr
docker-compose logs minio

# Restart services
docker-compose restart
```

### Port Conflicts

If you get port conflicts, check what's using the ports:

```bash
# Check port usage
lsof -i :5432  # PostgreSQL
lsof -i :8983  # Solr
lsof -i :9000  # MinIO
```

### Test Failures

If tests fail:

1. Check that all services are running: `docker-compose ps`
2. Check service logs: `docker-compose logs`
3. Verify environment variables are set correctly
4. Try running individual tests: `pytest tests/integration/test_full_workflow.py::test_full_workflow -v`
