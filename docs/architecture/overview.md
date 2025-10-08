# Architecture Overview

Blacklake is designed as a modular system with multiple components that can be used independently or together.

## Core Components

### CLI (Command Line Interface)

The CLI provides Git-like commands for interacting with object storage:

- Built with Click
- Supports init, add, commit, push, pull, status, log
- Search and indexing commands
- Configuration-driven

### Storage Layer

Vendor-agnostic S3/object storage interface:

- Works with AWS S3, MinIO, DigitalOcean Spaces, etc.
- Uses boto3 for S3 compatibility
- Upload, download, list, delete operations
- Content-addressable storage

### Search Layer (Solr)

Apache Solr integration for full-text search:

- Index documents for fast searching
- Query capabilities
- Optional component
- Configurable collection name

### Server (FastAPI + PostgreSQL)

Optional REST API for advanced use cases:

- FastAPI for high-performance API
- PostgreSQL for metadata storage
- Repository, commit, and object management
- OpenAPI documentation

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                        Blacklake CLI                         │
│                     (Click Interface)                        │
└────────────┬──────────────────────────────────┬─────────────┘
             │                                  │
             ▼                                  ▼
┌────────────────────────┐          ┌──────────────────────┐
│   Configuration Layer   │          │   Server (FastAPI)   │
│     (YAML Config)      │          │    PostgreSQL DB     │
└────────────┬───────────┘          └──────────┬───────────┘
             │                                  │
             ▼                                  ▼
┌────────────────────────┐          ┌──────────────────────┐
│    Storage Layer       │          │   Search Layer       │
│  (S3/Object Store)     │          │   (Apache Solr)      │
└────────────────────────┘          └──────────────────────┘
```

## Data Flow

### Write Operations (Push)

1. User runs `blacklake add <files>`
2. Files are staged locally
3. User runs `blacklake commit -m "message"`
4. Commit is created with metadata
5. User runs `blacklake push`
6. Files are uploaded to S3
7. Metadata is optionally stored in PostgreSQL
8. Content is optionally indexed in Solr

### Read Operations (Pull)

1. User runs `blacklake pull`
2. System queries S3 for available objects
3. Files are downloaded to local directory
4. Metadata is updated

### Search Operations

1. User runs `blacklake search "query"`
2. Query is sent to Solr
3. Results are retrieved and displayed
4. User can access files via S3

## Design Principles

### Modularity

Each component can be used independently:
- Use just the CLI for simple storage needs
- Add Solr for search capabilities
- Add server for team collaboration

### Vendor-Agnostic

Works with any S3-compatible storage:
- AWS S3
- MinIO
- DigitalOcean Spaces
- Backblaze B2
- Wasabi
- Custom S3 implementations

### Git-Inspired

Familiar interface for developers:
- Similar commands (init, add, commit, push, pull)
- Version control concepts
- Distributed workflow

### Flexible Configuration

YAML-based configuration:
- Easy to read and edit
- Environment-specific configs
- Optional components

## Scalability

- **Storage**: Unlimited scalability through S3
- **Search**: Solr can be scaled horizontally
- **Server**: FastAPI supports async for high concurrency
- **Database**: PostgreSQL supports replication and partitioning

## Security

- S3 access control via IAM or access keys
- HTTPS for data in transit
- Database credentials management
- Optional encryption at rest in S3
