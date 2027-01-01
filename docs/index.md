# Python Blacklake

A **git-like data storage and retrieval system** for S3-compatible object stores with **semantic metadata** (JSON-LD, Dublin Core, FOAF, OWL).

**Related project:** [Blacklake (Rust) / s3-rust-data-portal](https://sempervent.github.io/s3-rust-data-portal/) — same domain, Rust toolchain and deployment model. This documentation covers **Python Blacklake** only.

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![Documentation](https://img.shields.io/badge/docs-latest-blue.svg)](https://sempervent.github.io/blacklake)
[![Tests](https://github.com/sempervent/blacklake/workflows/CI/badge.svg)](https://github.com/sempervent/blacklake/actions)

Package: [`blacklake` on PyPI](https://pypi.org/project/blacklake/) (0.1.0). Install and run the CLI locally before relying on copy-pasted commands—see [Installation](installation.md).

## Start here: dataset versioning

Modern pipelines need **immutable dataset revisions** with **discoverable metadata**, not only raw files on object storage.

1. **[Dataset versioning and semantic metadata](getting-started/dataset-versioning.md)** — concepts and tested 0.1.0 surface
2. **[Restore a dataset version](tutorials/restore-dataset-version.md)** — synthetic workflow: init → store v1 by hash → change file → retrieve bytes → verify SHA-256
3. **[Quickstart](quickstart.md)** — local services optional; start with disposable `.bl/` storage

!!! warning "Logical version restore ≠ database backup"
    Restoring a **dataset revision** (content hash / commit) is not the same as [PostgreSQL backup and PITR](ops/backups.md). Use this guide for data history; use backups for database disaster recovery.

## Why semantic metadata?

- **Linked data**: Objects described with standard vocabularies
- **Validation**: Optional SHACL checks on JSON-LD sidecars
- **Search** (when Solr + server are configured): Discover datasets by title, keywords, and text

## Core features (0.1.0)

| Area | Status |
|------|--------|
| Local repo `init` and refs | Supported (`commit` CLI does not yet persist dataset revisions) |
| `meta add` / `meta validate` | Supported |
| Content-addressed `.bl/objects/` | Supported |
| `push` / `pull` / CLI `search` | Stubs—see limitations in [restore tutorial](tutorials/restore-dataset-version.md) |
| FastAPI server, Solr, Docker stack | Optional; see [Operations](ops/docker-compose.md) |

## Quick start (local, disposable storage)

```bash
uv add blacklake[server]   # or: uv pip install -e ".[server]" from a clone

mkdir demo && cd demo
blacklake init \
  --s3-endpoint http://127.0.0.1:9 \
  --s3-bucket local-disposable \
  --s3-access-key x \
  --s3-secret-key x

blacklake meta init
printf 'hello\n' > sample.csv
blacklake meta add sample.csv --title "Sample" --creator "You" --email "you@example.com"
blacklake add sample.csv
blacklake commit -m "Add sample"
blacklake log --oneline
```

## Architecture

```mermaid
graph TB
    CLI[CLI] --> API[FastAPI Server optional]
    API --> S3[S3/Object Store]
    API --> PG[(PostgreSQL optional)]
    API --> SOLR[(Solr optional)]

    CLI --> BL[.bl Directory]
    BL --> OBJ[Objects]
    BL --> META[Metadata]
```

## Use cases (where Python Blacklake fits)

- **Research data management** — versioned artifacts with provenance metadata
- **Data catalogs** — JSON-LD descriptions alongside blobs
- **Reproducible analytics** — pin datasets by content hash

For large-scale multi-tenant lakes or Rust-native deployments, evaluate [s3-rust-data-portal](https://sempervent.github.io/s3-rust-data-portal/) instead of assuming feature parity.

## Documentation map

- **[Installation](installation.md)** — Python 3.12+, `uv` or pip
- **[Configuration](configuration.md)** — S3, database, search
- **[CLI](cli/index.md)** — Command reference
- **[Metadata model](metadata/model.md)** — JSON-LD shape
- **[Contributing](community/contributing.md)**

## Community

- **Issues**: [GitHub Issues](https://github.com/sempervent/blacklake/issues)
- **Discussions**: [GitHub Discussions](https://github.com/sempervent/blacklake/discussions)
- **Source**: [github.com/sempervent/blacklake](https://github.com/sempervent/blacklake)

## License

MIT — see [LICENSE](https://github.com/sempervent/blacklake/blob/main/LICENSE).
