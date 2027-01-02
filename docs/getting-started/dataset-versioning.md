# Dataset versioning and semantic metadata (Python Blacklake)

**Python Blacklake** (CLI `blacklake`) is the Python implementation of a git-like layer on S3-compatible object storage with **JSON-LD** metadata (Dublin Core, FOAF, OWL) and optional SHACL validation. The PyPI distribution `blacklake` is unpublished; install from a source clone with the `[metadata]` extra. See [Installation](../installation.md).

The **[Rust Blacklake](https://sempervent.github.io/s3-rust-data-portal/)** project (s3-rust-data-portal) targets the same problem domain with a different stack and CLI. Use this site for Python; use the Rust portal for that toolchain.

## Dataset versioning in one picture

```mermaid
flowchart LR
  WD[Working directory files] -->|meta add| META[JSON-LD sidecars]
  WD -->|add + commit| COMMITS[Commit graph in .bl]
  WD -->|SHA-256| OBJ[Content-addressed blobs]
  COMMITS --> OBJ
  RESTORE[Restore a version] -->|retrieve by hash| OBJ
```

**Logical versioning** = commits + immutable blobs + metadata.

**Not the same as** PostgreSQL backup/restore ([Backups](../ops/backups.md)), which restores database files for disaster recovery.

## Minimal concepts

| Concept | Role |
|--------|------|
| **Content hash** | SHA-256 of raw bytes; deduplication and integrity checks |
| **Commit** | Named snapshot in `.bl/objects/` linked from `refs/heads/*` |
| **Metadata** | JSON-LD describing title, creator, keywords, license, etc. |
| **Restore** | Fetch bytes for a prior hash or move refs—not `pgbackrest restore` |

## Walkthrough

Follow the verified end-to-end example:

**[Restore a dataset version](../tutorials/restore-dataset-version.md)** — initialize, store v1 bytes by hash, change the working file, retrieve the prior bytes, verify checksum.

## Tested surface (0.1.0)

Verified locally for portfolio documentation:

- Source install with `[metadata]` exposes `blacklake` on `PATH`
- `blacklake init` with `--s3-endpoint` and `--s3-bucket`, plus `meta init`, `meta add`, `meta validate --all`
- `status`, `log`, `branch`, `checkout` (local refs; `log` after `init` shows the initial commit)
- Content store: `ObjectStore.store_blob` / `retrieve_blob_content(sha256)`

**Limitations (honest):**

- `add` / `commit` print success in 0.1.0 and do **not** persist a new dataset revision
- `push` / `pull` / `search` / `index` CLI commands are placeholders
- Solr, HA Postgres, and pgBackRest are **documented ops paths**, not required for local versioning demos
- S3 compatibility is exercised primarily via **MinIO** in development; other vendors are API-compatible in theory—test before production

## Next steps

- [Restore a dataset version](../tutorials/restore-dataset-version.md)
- [CLI notes](../quickstart.md) — 0.1.0 stub and non-persisting command limits
- [Metadata model](../metadata/model.md)
- [Installation](../installation.md)
