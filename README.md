# blacklake

A `git`-like data storage and retrieval system for vendor-agnostic S3/object stores.

[![CI](https://github.com/sempervent/blacklake/actions/workflows/ci.yml/badge.svg)](https://github.com/sempervent/blacklake/actions/workflows/ci.yml)
[![Documentation](https://github.com/sempervent/blacklake/actions/workflows/docs.yml/badge.svg)](https://sempervent.github.io/blacklake)
[![PyPI version](https://badge.fury.io/py/blacklake.svg)](https://badge.fury.io/py/blacklake)

## Overview

Blacklake provides a familiar Git-like interface for managing data in object storage systems (S3, MinIO, etc.) with additional features for search and metadata management.

## Key Features

- **Git-like CLI**: Familiar commands like `init`, `add`, `commit`, `push`, `pull`, `status`, and `log`
- **Vendor-agnostic S3**: Works with AWS S3, MinIO, DigitalOcean Spaces, and other S3-compatible storage
- **Full-text Search**: Integrated Apache Solr for powerful search capabilities
- **REST API**: Optional FastAPI server with PostgreSQL for metadata management
- **Flexible Configuration**: YAML-based configuration for easy setup
- **Docker Support**: Complete Docker Compose setup for local development

## Quick Start

### Installation

```bash
pip install blacklake
```

### Initialize a Repository

```bash
blacklake init
```

### Configure Storage

Edit `.bl/config.yaml` to configure your S3 storage:

```yaml
s3:
  endpoint: "https://s3.amazonaws.com"
  bucket: "my-bucket"
  region: "us-east-1"
  access_key: "YOUR_KEY"
  secret_key: "YOUR_SECRET"
```

### Basic Usage

```bash
# Add files to staging
blacklake add myfile.txt

# Commit changes
blacklake commit -m "Add myfile.txt"

# Push to remote storage
blacklake push

# Search data
blacklake search "query"
```

## Documentation

For full documentation, visit [https://sempervent.github.io/blacklake](https://sempervent.github.io/blacklake)

## Server Mode

Run the optional FastAPI server with PostgreSQL backend:

```bash
# Install server dependencies
pip install "blacklake[server]"

# Start with Docker Compose
docker-compose up
```

API will be available at http://localhost:8000

## Development

### Setup

```bash
# Clone repository
git clone https://github.com/sempervent/blacklake.git
cd blacklake

# Install development dependencies
pip install -e ".[dev]"
```

### Run Tests

```bash
pytest
```

### Linting and Type Checking

```bash
# Linting
ruff check src/

# Type checking
mypy src/blacklake
```

### Build Documentation

```bash
mkdocs serve
```

### Docker Development

```bash
# Start all services (Postgres, Solr, MinIO, API)
docker-compose up

# Run tests in Docker
docker-compose exec api pytest
```

## Project Structure

```
blacklake/
├── .bl/                  # Metadata directory
│   ├── templates/        # Configuration templates
│   └── prompts/          # AI prompts
├── .github/
│   └── workflows/        # CI/CD workflows
├── alembic/              # Database migrations
├── docs/                 # MkDocs documentation
├── src/
│   └── blacklake/
│       ├── cli.py        # Click CLI
│       ├── config.py     # Configuration management
│       ├── storage.py    # S3/Object store operations
│       ├── solr.py       # Solr integration
│       └── server/       # FastAPI server
│           ├── app.py    # API endpoints
│           ├── models.py # Database models
│           └── database.py
├── tests/                # Test suite
├── docker-compose.yml    # Docker Compose configuration
├── Dockerfile            # Docker image
├── mkdocs.yml           # Documentation configuration
└── pyproject.toml       # Project configuration

```

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
