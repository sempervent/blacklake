# Blacklake Design Document

## Overview

Blacklake is a git-like data storage and retrieval system designed for vendor-agnostic S3/object stores. It provides content-addressable storage with a distributed architecture, enabling efficient data versioning, synchronization, and search across cloud storage providers.

## Core Concepts

### Content-Addressable Storage

Blacklake uses SHA-256 hashing for content addressing, similar to Git's object model but optimized for large binary files and cloud storage:

- **Blob Objects**: Raw file content, stored by SHA-256 hash
- **Tree Objects**: Directory structures, referencing blobs and subtrees
- **Commit Objects**: Snapshots with metadata, parent references, and tree roots
- **Tag Objects**: Named references to specific commits

### Object Immutability

All objects are immutable once created:
- SHA-256 hash serves as both identifier and integrity check
- Objects cannot be modified after creation
- Content changes create new objects with new hashes
- Enables safe distributed caching and replication

## .bl Directory Structure

```
.bl/
├── HEAD                    # Current branch/commit reference
├── refs/                   # Named references
│   ├── heads/             # Branch references
│   │   ├── main
│   │   └── feature-branch
│   └── tags/              # Tag references
│       ├── v1.0.0
│       └── release-2024
├── objects/               # Content-addressable object store
│   ├── 12/                # First 2 chars of SHA-256
│   │   └── 3456789...     # Remaining 62 chars
│   └── ab/
│       └── cdef0123...
├── index/                 # Staging area
│   ├── staged/            # Files ready for commit
│   └── cache/             # Temporary staging cache
├── config.yml             # Repository configuration
├── hooks/                  # Git-style hooks
│   ├── pre-commit
│   ├── post-commit
│   └── pre-push
└── remotes/               # Remote repository configurations
    ├── origin/
    │   ├── url
    │   ├── auth
    │   └── branches/
    └── backup/
        ├── url
        └── auth
```

## Object Types

### Blob Objects

Raw file content with metadata:

```python
class BlobObject:
    sha256: str           # Content hash
    size: int             # Size in bytes
    content_type: str     # MIME type
    encoding: str         # Content encoding
    created_at: datetime  # Creation timestamp
    metadata: dict        # Custom key-value pairs
```

### Tree Objects

Directory structure representation:

```python
class TreeObject:
    sha256: str           # Tree hash
    entries: list[TreeEntry]
    created_at: datetime

class TreeEntry:
    name: str             # File/directory name
    mode: int             # File permissions (octal)
    object_type: str      # "blob" or "tree"
    sha256: str           # Referenced object hash
    size: int             # Size (for blobs)
```

### Commit Objects

Snapshot with metadata:

```python
class CommitObject:
    sha256: str           # Commit hash
    tree_sha256: str      # Root tree reference
    parent_sha256: str    # Parent commit (for linear history)
    parent_sha256s: list[str]  # Multiple parents (for merges)
    author: Author        # Commit author
    committer: Author     # Commit committer
    message: str          # Commit message
    timestamp: datetime   # Commit timestamp
    metadata: dict        # Custom metadata
```

### Tag Objects

Named references to commits:

```python
class TagObject:
    name: str             # Tag name
    target_sha256: str    # Referenced commit
    tagger: Author        # Tag creator
    message: str          # Tag message
    timestamp: datetime   # Tag creation time
```

## Reference System

### Branch References

Branches are mutable pointers to commits:

```python
class Branch:
    name: str             # Branch name
    commit_sha256: str    # Current commit
    upstream: str         # Remote tracking branch
    created_at: datetime
    updated_at: datetime
```

### Tag References

Tags are immutable references to commits:

```python
class Tag:
    name: str             # Tag name
    commit_sha256: str    # Referenced commit
    tag_type: str         # "lightweight" or "annotated"
    created_at: datetime
```

## Remote Semantics

### Remote Configuration

```yaml
remotes:
  origin:
    url: "s3://my-bucket/blacklake-repo"
    region: "us-east-1"
    access_key: "${AWS_ACCESS_KEY_ID}"
    secret_key: "${AWS_SECRET_ACCESS_KEY}"
    encryption: "AES256"  # or "aws:kms:key-id"

  backup:
    url: "s3://backup-bucket/blacklake-repo"
    region: "eu-west-1"
    profile: "backup-profile"
```

### Push/Pull Operations

- **Push**: Upload missing objects to remote, update remote refs
- **Pull**: Download missing objects from remote, update local refs
- **Fetch**: Download objects without updating local refs
- **Clone**: Initial download of entire repository

### Conflict Resolution

- **Object conflicts**: SHA-256 hashes prevent content conflicts
- **Reference conflicts**: Merge strategies (fast-forward, merge, rebase)
- **Metadata conflicts**: Last-writer-wins with timestamps

## Object Store Integration

### S3-Compatible Storage

```python
class S3ObjectStore:
    def store_object(self, sha256: str, content: bytes) -> bool
    def retrieve_object(self, sha256: str) -> bytes | None
    def object_exists(self, sha256: str) -> bool
    def delete_object(self, sha256: str) -> bool
    def list_objects(self, prefix: str) -> list[str]
```

### Chunking Strategy

Large files are automatically chunked:

```python
class ChunkedBlob:
    sha256: str           # Content hash
    chunks: list[Chunk]   # File chunks
    total_size: int       # Original file size
    chunk_size: int       # Chunk size (default: 8MB)

class Chunk:
    sha256: str           # Chunk hash
    index: int            # Chunk order
    size: int             # Chunk size
    content: bytes        # Chunk data
```

### Deduplication

- **Content-based**: Identical content shares same SHA-256
- **Chunk-based**: Identical chunks shared across files
- **Cross-file**: Same chunks in different files use single storage

## Search Integration

### Solr Schema

```json
{
  "fields": [
    {"name": "id", "type": "string", "indexed": true, "stored": true},
    {"name": "path", "type": "string", "indexed": true, "stored": true},
    {"name": "size", "type": "pint", "indexed": true, "stored": true},
    {"name": "mime_type", "type": "string", "indexed": true, "stored": true},
    {"name": "checksum", "type": "string", "indexed": true, "stored": true},
    {"name": "tags", "type": "string", "indexed": true, "stored": true, "multiValued": true},
    {"name": "commit_id", "type": "string", "indexed": true, "stored": true},
    {"name": "branch", "type": "string", "indexed": true, "stored": true},
    {"name": "metadata", "type": "string", "indexed": true, "stored": true, "multiValued": true},
    {"name": "content", "type": "text_general", "indexed": true, "stored": false}
  ]
}
```

### Indexing Strategy

- **Automatic**: Index on commit operations
- **Incremental**: Only index changed objects
- **Batch**: Bulk indexing for large repositories
- **Async**: Background indexing for performance

## Security Model

### Authentication

- **AWS IAM**: Role-based access control
- **API Keys**: Access/secret key pairs
- **OAuth2**: Third-party authentication
- **JWT**: Token-based authentication

### Authorization

- **Repository-level**: Read/write permissions per repository
- **Branch-level**: Branch protection rules
- **Object-level**: Fine-grained object access control
- **Metadata-level**: Sensitive metadata protection

### Encryption

- **At-rest**: S3 server-side encryption (SSE-S3, SSE-KMS)
- **In-transit**: HTTPS/TLS for all communications
- **Client-side**: Optional client-side encryption
- **Key management**: AWS KMS integration

## Performance Considerations

### Caching Strategy

- **Local cache**: Frequently accessed objects
- **Remote cache**: CDN integration for global access
- **Metadata cache**: In-memory reference cache
- **Index cache**: Solr query result caching

### Optimization Techniques

- **Delta compression**: Store only changes between versions
- **Parallel uploads**: Concurrent object transfers
- **Resumable transfers**: Resume interrupted uploads
- **Bandwidth limiting**: Rate limiting for large transfers

### Scalability

- **Horizontal scaling**: Multiple repository instances
- **Sharding**: Distribute objects across multiple buckets
- **Load balancing**: Distribute requests across instances
- **Caching layers**: Multiple cache levels for performance

## Implementation Phases

### Phase 1: Core Object Store
- [ ] Blob, Tree, Commit object implementations
- [ ] SHA-256 content addressing
- [ ] Local .bl directory structure
- [ ] Basic CLI commands (init, add, commit)

### Phase 2: Remote Operations
- [ ] S3-compatible object store integration
- [ ] Push/pull operations
- [ ] Reference synchronization
- [ ] Conflict resolution

### Phase 3: Advanced Features
- [ ] Chunking for large files
- [ ] Deduplication optimization
- [ ] Search integration
- [ ] Security and authentication

### Phase 4: Production Features
- [ ] Performance optimization
- [ ] Monitoring and metrics
- [ ] Backup and recovery
- [ ] Multi-tenant support

## API Design

### CLI Interface

```bash
# Repository management
blacklake init [--bare]
blacklake clone <remote-url> [<local-path>]

# Object operations
blacklake add <path>...
blacklake rm <path>...
blacklake commit -m "<message>"

# Reference operations
blacklake branch [<name>]
blacklake checkout <branch|commit>
blacklake tag <name> [<commit>]

# Remote operations
blacklake remote add <name> <url>
blacklake push [<remote>] [<branch>]
blacklake pull [<remote>] [<branch>]

# Information
blacklake status
blacklake log [<commit>]
blacklake diff [<commit1>] [<commit2>]
```

### REST API

```python
# Repository endpoints
GET    /repositories
POST   /repositories
GET    /repositories/{id}
PUT    /repositories/{id}
DELETE /repositories/{id}

# Object endpoints
GET    /repositories/{id}/objects/{sha256}
POST   /repositories/{id}/objects
DELETE /repositories/{id}/objects/{sha256}

# Commit endpoints
GET    /repositories/{id}/commits
POST   /repositories/{id}/commits
GET    /repositories/{id}/commits/{sha256}

# Reference endpoints
GET    /repositories/{id}/refs
POST   /repositories/{id}/refs
PUT    /repositories/{id}/refs/{name}
DELETE /repositories/{id}/refs/{name}

# Search endpoints
GET    /repositories/{id}/search?q=<query>
POST   /repositories/{id}/search
```

## Error Handling

### Object Store Errors

- **Network failures**: Retry with exponential backoff
- **Authentication failures**: Clear error messages with auth guidance
- **Quota exceeded**: Graceful degradation with user notification
- **Corruption**: Integrity checks with automatic recovery

### Conflict Resolution

- **Reference conflicts**: Merge strategies with user choice
- **Object conflicts**: SHA-256 prevents content conflicts
- **Metadata conflicts**: Timestamp-based resolution
- **Concurrent access**: Optimistic locking with retry

## Monitoring and Observability

### Metrics

- **Object operations**: Upload/download rates, success rates
- **Storage usage**: Repository sizes, object counts
- **Performance**: Latency, throughput, error rates
- **Search**: Query performance, index health

### Logging

- **Structured logging**: JSON format with correlation IDs
- **Audit trail**: All operations logged with timestamps
- **Error tracking**: Detailed error context and stack traces
- **Performance profiling**: Operation timing and resource usage

### Health Checks

- **Object store**: Connectivity and authentication
- **Database**: Connection and query performance
- **Search**: Solr cluster health and response times
- **API**: Endpoint availability and response times

## Future Enhancements

### Advanced Features

- **Delta sync**: Only transfer changed content
- **Compression**: Automatic content compression for storage efficiency
- **Encryption**: End-to-end encryption with key management
- **Replication**: Multi-region replication for disaster recovery

### Integration

- **CI/CD**: GitHub Actions, GitLab CI integration
- **Data pipelines**: Apache Airflow, Prefect integration
- **ML workflows**: MLflow, Weights & Biases integration
- **Monitoring**: Prometheus, Grafana integration

### Scalability

- **Federation**: Multi-repository federation
- **Sharding**: Automatic data sharding across regions
- **Caching**: Intelligent caching with TTL management
- **CDN**: Global content delivery network integration
