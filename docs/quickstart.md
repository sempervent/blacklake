# Quickstart

**Python Blacklake** 0.1.0 does not yet provide a complete five-minute dataset-versioning example. Use the verified restore walkthrough as the first path.

**Related project:** [Blacklake (Rust) / s3-rust-data-portal](https://sempervent.github.io/s3-rust-data-portal/) uses a different toolchain. This documentation covers **Python Blacklake** only.

!!! tip "Start here"
    Follow [Restore a dataset version](tutorials/restore-dataset-version.md). That walkthrough initializes a disposable repo, stores v1 bytes by SHA-256, changes the working file, retrieves the prior bytes, and checks the checksum. No Docker stack is required.

    Concepts and the tested 0.1.0 surface are on [Dataset versioning](getting-started/dataset-versioning.md).

## What 0.1.0 actually supports

Verified locally for portfolio documentation:

- Source install with `pip install -e ".[metadata]"` exposes `blacklake` on `PATH`. PyPI `blacklake` is unpublished.
- `blacklake init` with `--s3-endpoint` and `--s3-bucket`, plus `meta init`, `meta add`, `meta validate --all`
- `status`, `log`, `branch`, `checkout` (local refs; `log` after `init` shows the initial commit)
- Content store: `ObjectStore.store_blob` / `retrieve_blob_content(sha256)`

Install from a clone with the `[metadata]` extra. See [Installation](installation.md). `pip install blacklake` and `uv add blacklake` fail while the package remains unpublished.

## 0.1.0 CLI limits

These commands remain in the CLI. They do **not** store a dataset revision.

| Command | 0.1.0 behavior |
|---------|----------------|
| `blacklake add` | Prints that files were added to staging. Does not stage file bytes into `.bl/objects/`. |
| `blacklake commit` | Prints success. Does not persist a new dataset revision. |
| `blacklake log` | After `commit`, still shows the initial commit created by `init`. |
| `blacklake push` / `blacklake pull` | Stubs. They print success text and do not transfer objects. |
| `blacklake index` | Stub. It prints indexed success and does not index into Solr. |
| `blacklake search` | Stub. It prints that search is not yet implemented. |

Printed success from `add`, `commit`, `push`, `pull`, or `index` is **not** evidence that a dataset revision was stored or that objects reached S3.

Byte-level restore in 0.1.0 uses the Python object store, as shown in [Restore a dataset version](tutorials/restore-dataset-version.md).

## Optional: initialize a local repo

If you need a disposable `.bl/` directory before the restore walkthrough:

Install from a clone first (`pip install -e ".[metadata]"`). Then:

```bash
mkdir restore-demo && cd restore-demo
blacklake init \
  --s3-endpoint http://127.0.0.1:9 \
  --s3-bucket disposable-restore \
  --s3-access-key local \
  --s3-secret-key local

blacklake meta init
```

`blacklake init` requires `--s3-endpoint` and `--s3-bucket`. Bare `blacklake init` fails.

Then continue with [Restore a dataset version](tutorials/restore-dataset-version.md). Do not use `add` / `commit` / `push` / `index` / `search` as a substitute for that walkthrough.

Solr, PostgreSQL, and Docker Compose are optional ops paths. See [Operations](ops/docker-compose.md) when you need the server stack.

## Next steps

- **[Restore a dataset version](tutorials/restore-dataset-version.md)** — verified first path
- **[Dataset versioning](getting-started/dataset-versioning.md)** — concepts and tested surface
- **[Installation](installation.md)** — source clone and `[metadata]` extra; PyPI unpublished
- **[CLI reference](cli/index.md)** — command flags; treat `add` / `commit` / `push` / `index` / `search` as unfinished in 0.1.0
- **[Metadata model](metadata/model.md)** — JSON-LD shape
