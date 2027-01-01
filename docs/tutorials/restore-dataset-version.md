# Restore a dataset version

**Python Blacklake** tracks **logical dataset history**: commits, content-addressed blobs (SHA-256), and semantic JSON-LD metadata. That is separate from **infrastructure restore** (for example [PostgreSQL backup and PITR](../ops/backups.md)), which recovers database files—not a specific published dataset revision you can diff or re-publish.

Looking for the Rust implementation? See [Blacklake (Rust) / s3-rust-data-portal](https://sempervent.github.io/s3-rust-data-portal/).

## What “restore” means here

| Concern | Logical dataset version (this guide) | Database / DR backup |
|--------|--------------------------------------|----------------------|
| Goal | Retrieve bytes for a **known content hash** or move **HEAD** to an older commit | Recover PostgreSQL availability after failure |
| Identity | SHA-256 of file contents + commit graph in `.bl/` | pgBackRest stanza, WAL, PITR timestamps |
| Typical tool | `blacklake log`, `blacklake checkout`, object store under `.bl/objects/` | `pgbackrest restore` (see [Backups](../ops/backups.md)) |

Do not assume that running a database restore replaces `blacklake checkout` or content-hash retrieval—they solve different problems.

## Synthetic versioned dataset (verified workflow)

The steps below were run locally with an editable install (`blacklake 0.1.0`, Python 3.12) in a disposable directory. S3 credentials point at a throwaway endpoint; blobs are stored under `.bl/objects/` on disk.

### 1. Initialize

```bash
mkdir memoria-demo && cd memoria-demo

blacklake init \
  --s3-endpoint http://127.0.0.1:9 \
  --s3-bucket disposable-memoria \
  --s3-access-key local \
  --s3-secret-key local

blacklake meta init
```

### 2. Ingest version 1 and attach metadata

```bash
printf 'v1,line\n' > dataset.csv

blacklake meta add dataset.csv \
  --title "Memoria demo v1" \
  --description "First version of synthetic CSV" \
  --creator "Wave2 verify" \
  --email "verify@example.com" \
  --keywords "memoria,restore,dataset,version"
```

Record the content hash (used as the immutable object id):

```bash
sha256sum dataset.csv
# Example: 3f06dceceae32c4196c96efb555c12d22b0222777c442a37f92d53f8723857d4
```

Store the v1 bytes in the local object store (content-addressable layer):

```bash
python - <<'PY'
import hashlib
from pathlib import Path
from blacklake.repository import find_repository
from blacklake.objects import BlobObject

repo = find_repository()
content = Path("dataset.csv").read_bytes()
blob = BlobObject.from_content(content)
repo.objects.store_blob(blob, content)
print("stored", blob.sha256, "bytes", len(content))
assert hashlib.sha256(content).hexdigest() == blob.sha256
PY
```

### 3. Change the dataset and commit

```bash
printf 'v1,line\nv2,line\n' > dataset.csv

blacklake meta add dataset.csv \
  --title "Memoria demo v2" \
  --description "Second version adds a row" \
  --creator "Wave2 verify" \
  --email "verify@example.com" \
  --keywords "memoria,restore,dataset,version"

blacklake add dataset.csv
blacklake commit -m "dataset: publish v2"
blacklake log --oneline
```

### 4. Inspect history

```bash
blacklake status
blacklake log
```

Use `log` output to pick a commit to return to. `blacklake checkout <branch>` switches branches; checking out an older commit for inspection depends on refs stored under `.bl/refs/`.

### 5. Restore dataset version bytes (verify checksum)

Retrieve by **v1 content hash**, not by filename alone—filenames can change while hashes stay stable.

The API entry point is `ObjectStore.retrieve_blob_content(sha256)` on the repo’s object store (see also [Dataset versioning](../getting-started/dataset-versioning.md#tested-surface-010)).

```bash
export V1_SHA=3f06dceceae32c4196c96efb555c12d22b0222777c442a37f92d53f8723857d4

python - <<'PY'
import hashlib
import os
from pathlib import Path

from blacklake.repository import find_repository

v1 = os.environ["V1_SHA"]
repo = find_repository()
content = repo.objects.retrieve_blob_content(v1)
assert content is not None, f"missing object {v1}"
out = Path("dataset-v1-restored.csv")
out.write_bytes(content)
digest = hashlib.sha256(content).hexdigest()
print("wrote", out, "sha256", digest)
assert digest == v1
PY
```

```bash
cmp dataset-v1-restored.csv <(printf 'v1,line\n')
echo "checksum match: OK"
```

**Gate:** the first retrieved object must match expected bytes; the SHA-256 above must equal `V1_SHA`.

### 6. Validate semantic metadata

```bash
blacklake meta validate --all
```

## Optional: remote object store

`blacklake push` and `blacklake pull` are **not fully implemented** in 0.1.0 (they print success stubs). For production-shaped workflows, use the [REST API](../server/api.md) or integrate `S3Store` from the Python API until push/pull land. Local `.bl/objects/` retrieval remains the supported path for byte-level verification today.

## Browser search (docs) vs Solr (runtime)

### Find the top-3 Wave 2 guides in the browser

On the published docs site, use the **search box** (MkDocs Material). These three nav entries are the intended restore/versioning path:

| Rank | Nav label | Page |
|------|-----------|------|
| 1 | Dataset versioning | [getting-started/dataset-versioning.md](../getting-started/dataset-versioning.md) |
| 2 | Restore dataset version | This tutorial (`tutorials/restore-dataset-version.md`) |
| 3 | Quickstart | [quickstart.md](../quickstart.md) |

Suggested queries: `restore dataset version`, `retrieve_blob_content`, `SHA-256`, `logical version`.

### Runtime search (not required for byte restore)

Full-text `blacklake search` / `blacklake index` are stubs in 0.1.0. Solr-backed discovery requires a running stack ([Docker Compose](../ops/docker-compose.md)) and server configuration—see [Solr](../search/solr.md) when you need catalog search, not content-hash retrieval from `.bl/objects/`.

## Related reading

- [Ingest dataset](ingest-dataset.md) — metadata + commit flow
- [Storage architecture](../architecture/storage.md) — content-addressed layout
- [Branch and merge](branch-and-merge.md) — parallel dataset lines
- [Database backups](../ops/backups.md) — **not** logical dataset restore
