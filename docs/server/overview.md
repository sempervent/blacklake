# Server Overview

The blacklake server provides a REST API for managing repositories, commits, and objects through a web interface.

## Features

- **REST API**: Standard HTTP endpoints for all operations
- **PostgreSQL Backend**: Reliable metadata storage
- **Async Support**: Built on FastAPI for high performance
- **OpenAPI Docs**: Auto-generated API documentation

## Installation

The PyPI distribution `blacklake` is unpublished, so `pip install "blacklake[server]"` fails. From a source clone:

```bash
pip install -e ".[server,metadata]"
```

See [Installation](../installation.md).

## Running the Server

### Local Development

```bash
uvicorn blacklake.server.app:app --reload
```

### Docker

```bash
docker-compose up
```

This starts:
- API server on port 8000
- PostgreSQL on port 5432
- Solr on port 8983
- MinIO (S3-compatible storage) on port 9000

## API Documentation

Once running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Configuration

The server reads configuration from `.bl/config.yaml`. Make sure PostgreSQL settings are configured:

```yaml
postgres:
  host: "localhost"
  port: 5432
  database: "blacklake"
  username: "blacklake"
  password: "your_password"
```

## Next Steps

- [API Reference](api.md) - Detailed API documentation
- [Database](database.md) - Database schema and migrations
