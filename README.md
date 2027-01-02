# Python Blacklake

A **git-like data storage and retrieval system** for S3-compatible object stores with **semantic metadata** (JSON-LD, Dublin Core, FOAF, OWL).

**Rust sibling:** [s3-rust-data-portal](https://sempervent.github.io/s3-rust-data-portal/) — see docs for [dataset version restore](https://sempervent.github.io/blacklake/tutorials/restore-dataset-version/).

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![Documentation](https://img.shields.io/badge/docs-latest-blue.svg)](https://sempervent.github.io/blacklake)
[![Tests](https://github.com/sempervent/blacklake/workflows/CI/badge.svg)](https://github.com/sempervent/blacklake/actions)
[![Coverage](https://codecov.io/gh/sempervent/blacklake/branch/main/graph/badge.svg)](https://codecov.io/gh/sempervent/blacklake)

## Why Blacklake?

Modern data workflows need **version control for datasets** with **semantic metadata** that's:

- **🔗 Linked Data**: Objects connected through semantic relationships
- **📊 Standards-Based**: Dublin Core, FOAF, OWL for interoperability
- **✅ Validated**: SHACL shapes ensure metadata quality
- **🔍 Searchable**: Full-text search with semantic fields
- **🌐 Web-Ready**: JSON-LD for web integration

## Features

| Feature | Description |
|---------|-------------|
| **Git-like Operations** | `init`, `add`, `commit`, `push`, `pull`, `branch`, `merge` |
| **Content-Addressable** | SHA-256 hashing for immutable objects |
| **S3-Compatible** | Works with AWS S3, MinIO, Google Cloud Storage |
| **Semantic Metadata** | JSON-LD with Dublin Core, FOAF, OWL |
| **Data Validation** | SHACL shapes for metadata quality |
| **Full-Text Search** | Solr when server stack is configured (CLI search is a stub in 0.1.0) |
| **REST API** | Optional FastAPI server |
| **Docker Compose** | Optional MinIO / Postgres / Solr paths in docs |

## Optional database stack (advanced)

Documentation covers Patroni, PgBouncer, and pgBackRest for operators who run the full server stack—not required for local `.bl/` versioning demos:

- **🔄 High Availability**: Patroni cluster with automatic failover
- **🏊 Connection Pooling**: PgBouncer for optimal performance
- **💾 Reliable Backups**: pgBackRest with S3 integration
- **📊 Monitoring**: PostgreSQL and PgBouncer metrics
- **🔍 Metadata Integration**: Backups registered in Blacklake

### Quick Database Setup

```bash
# Start the complete database stack
docker compose -f infra/docker-compose.db.yml up -d

# Check cluster health
curl http://localhost:8008/health  # Patroni PG0
curl http://localhost:8009/health  # Patroni PG1
curl http://localhost:8000/health/db  # Application health
```

### Documentation

- **[PostgreSQL HA](https://sempervent.github.io/blacklake/ops/postgres-ha/)** - Patroni cluster setup
- **[Connection Pooling](https://sempervent.github.io/blacklake/ops/pooling/)** - PgBouncer configuration
- **[Backups](https://sempervent.github.io/blacklake/ops/backups/)** - pgBackRest with Blacklake integration

## Quick Start

Start with the verified restore walkthrough in the docs:
[Restore a dataset version](https://sempervent.github.io/blacklake/tutorials/restore-dataset-version/).

In 0.1.0, `blacklake add` and `blacklake commit` print success and do **not** persist a dataset revision. `push` / `pull` / `index` / `search` are stubs. See [CLI notes](https://sempervent.github.io/blacklake/quickstart/).

## Installation

The PyPI distribution `blacklake` is unpublished. `pip install blacklake` finds no matching distribution, and GitHub Releases are empty. The Docker Hub repository `sempervent/blacklake` is also unpublished.

Install from a source clone. The CLI currently requires the `[metadata]` extra because that extra declares `watchdog`. `pip install -e ".[dev]"` does not expose a working CLI.

```bash
git clone https://github.com/sempervent/blacklake.git
cd blacklake
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[metadata]"
blacklake --version
```

`blacklake init` requires `--s3-endpoint` and `--s3-bucket`. See [Installation](https://sempervent.github.io/blacklake/installation/).

## Documentation

- **[📖 Full Documentation](https://sempervent.github.io/blacklake)** - Complete guides and API reference
- **[Restore a dataset version](https://sempervent.github.io/blacklake/tutorials/restore-dataset-version/)** - Verified first path
- **[CLI notes](https://sempervent.github.io/blacklake/quickstart/)** - 0.1.0 command limits
- **[⚙️ Configuration](https://sempervent.github.io/blacklake/configuration/)** - Set up your environment
- **[🔧 CLI Reference](https://sempervent.github.io/blacklake/cli/)** - Complete command documentation
- **[🌐 API Reference](https://sempervent.github.io/blacklake/server/api/)** - REST API documentation

## Server Mode

Run the optional FastAPI server with PostgreSQL backend:

```bash
# From a source clone; PyPI `blacklake[server]` is unpublished
pip install -e ".[server,metadata]"

# Start supporting services with Docker Compose from the clone
docker compose up
```

API will be available at http://localhost:8000

## Development

### Setup

```bash
# Clone repository
git clone https://github.com/sempervent/blacklake.git
cd blacklake

# Install development dependencies plus the extra currently required for the CLI
pip install -e ".[dev,metadata]"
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
