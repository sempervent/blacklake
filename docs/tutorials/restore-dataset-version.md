# Restore a dataset version

**Python Blacklake** can keep **content-addressed blobs** (SHA-256) and **JSON-LD metadata** next to files in a local `.bl/` directory. That is separate from **infrastructure restore** (for example [PostgreSQL backup and PITR](../ops/backups.md)), which recovers database files—not a specific published dataset revision.

Looking for the Rust implementation? See [Blacklake (Rust) / s3-rust-data-portal](https://sempervent.github.io/s3-rust-data-portal/).

## What “restore” means here

| Concern | Content-hash retrieval (this guide) | Database / DR backup |
|--------|--------------------------------------|----------------------|
| Goal | Write back the bytes stored for a **known SHA-256** | Recover PostgreSQL availability after failure |
| Identity | SHA-256 of file contents under `.bl/objects/` | pgBackRest stanza, WAL, PITR timestamps |
| Working 0.1.0 path | `ObjectStore.store_blob` / `retrieve_blob_content` | `pgbackrest restore` (see [Backups](../ops/backups.md)) |

Do not assume that running a database restore replaces content-hash retrieval. They solve different problems.

## 0.1.0 CLI limits (read before copying commands)

In this package version, `blacklake add`, `blacklake commit`, and `blacklake log` print success or history text, but they **do not persist a new dataset revision**. After `commit`, `log --oneline` still shows only the initial commit created by `init`. `blacklake add` does not stage file bytes into `.bl/objects/`.

Byte-level restore in this tutorial therefore stores and retrieves blobs through the Python object store. Keep the v1 hash from before you overwrite the working file.

## Synthetic dataset (verified retrieval path)

The steps below were run locally with a source editable install (`pip install -e ".[metadata]"`, `blacklake 0.1.0`, Python 3.12) in a disposable directory. The PyPI package is unpublished. `blacklake init` requires the S3 flags shown below. Blobs used for restore live under `.bl/objects/` on disk.

### 1. Initialize

```bash
mkdir restore-demo && cd restore-demo

blacklake init \
  --s3-endpoint http://127.0.0.1:9 \
  --s3-bucket disposable-restore \
  --s3-access-key local \
  --s3-secret-key local

blacklake meta init
```

### 2. Ingest version 1 and attach metadata

```bash
printf 'v1,line\n' > dataset.csv

blacklake meta add dataset.csv \
  --title "Restore demo v1" \
  --description "First version of synthetic CSV" \
  --creator "Example Author" \
  --email "author@example.com" \
  --keywords "restore,dataset,version"
```

Record the content hash (used as the immutable object id):

```bash
sha256sum dataset.csv
# Example: 3f06dceceae32c4196c96efb555c12d22b0222777c442a37f92d53f8723857d4
```

On macOS without `sha256sum`, use `shasum -a 256 dataset.csv`.

Store the v1 bytes in the local object store **before** changing the working file:

```bash
python - <<'PY'
import hashlib
from pathlib import Path
from blacklake.repository import find_repository
from blacklake.objects import BlobObject

repo = find_repository()
content = Path("dataset.csv").read_bytes()
blob = BlobObject.from_content(content)
stored = repo.objects.store_blob(blob, content)
print("stored", blob.sha256, "bytes", len(content), "ok", stored)
assert stored
assert hashlib.sha256(content).hexdigest() == blob.sha256
PY
```

### 3. Change the working file

Overwrite the CSV so the working tree no longer holds v1. Retrieval later uses the saved hash, not the current filename contents.

```bash
printf 'v1,line\nv2,line\n' > dataset.csv

blacklake meta add dataset.csv \
  --title "Restore demo v2" \
  --description "Second version adds a row" \
  --creator "Example Author" \
  --email "author@example.com" \
  --keywords "restore,dataset,version"
```

`blacklake add dataset.csv` and `blacklake commit -m "dataset: publish v2"` may print success. They do not write the v2 bytes into `.bl/objects/` and they do not append a dataset commit. `blacklake log --oneline` still shows the initial commit from `init`. Do not use that log as proof that v2 was published.

### 4. Restore dataset version bytes (verify checksum)

Retrieve by **v1 content hash**, not by filename alone. Filenames can change while hashes stay stable.

The API entry point is `ObjectStore.retrieve_blob_content(sha256)` on the repo’s object store (see also [Dataset versioning — tested surface](../getting-started/dataset-versioning.md)).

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
assert content == b"v1,line\n"
PY
```

```bash
cmp dataset-v1-restored.csv <(printf 'v1,line\n')
echo "checksum match: OK"
```

**Gate:** the retrieved object must match the original v1 bytes; the SHA-256 above must equal `V1_SHA`.

If retrieval returns `None`, the v1 blob was never stored, or the hash does not match the bytes that were stored. Re-run the store step against the original `v1,line` file and copy the printed hash.

### 5. Validate semantic metadata

```bash
blacklake meta validate --all
```

This checks JSON-LD sidecars. It does not reconstruct a prior file revision.

## Optional: remote object store

`blacklake push` and `blacklake pull` are **not fully implemented** in 0.1.0 (they print success stubs). For production-shaped workflows, use the [REST API](../server/api.md) or integrate `S3Store` from the Python API until push/pull land. Local `.bl/objects/` retrieval remains the supported path for byte-level verification today.

## Browser search (docs) vs Solr (runtime)

### Find this guide in the docs search box

On the published docs site, use the **search box** (MkDocs Material). Query `restore dataset version`. The restore tutorial should appear in the top three hits, with [Dataset versioning](../getting-started/dataset-versioning.md) nearby.

### Runtime search (not required for byte restore)

Full-text `blacklake search` / `blacklake index` are stubs in 0.1.0. Solr-backed discovery requires a running stack ([Docker Compose](../ops/docker-compose.md)) and server configuration—see [Solr](../search/solr.md) when you need catalog search, not content-hash retrieval from `.bl/objects/`.

## Related reading

- [Ingest dataset](ingest-dataset.md) — metadata sidecars; treat CLI `add` / `commit` as unfinished in 0.1.0
- [Storage architecture](../architecture/storage.md) — content-addressed layout
- [Branch and merge](branch-and-merge.md) — parallel dataset lines
- [Database backups](../ops/backups.md) — **not** logical dataset restore
