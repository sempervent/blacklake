# Blacklake

A `git`-like data storage and retrieval system for vendor-agnostic S3/object stores.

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

# Run server
uvicorn blacklake.server.app:app --reload
```

## Development

```bash
# Install development dependencies
pip install "blacklake[dev]"

# Run tests
pytest

# Run linting
ruff check .

# Type checking
mypy src/blacklake

# Build documentation
mkdocs serve
```

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
