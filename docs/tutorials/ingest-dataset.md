# Ingest dataset metadata

**Python Blacklake** 0.1.0 can initialize a local repo and attach JSON-LD metadata. It does **not** yet persist a dataset revision through `add` / `commit`, and CLI `index` / `search` are stubs.

The verified first path is [Restore a dataset version](restore-dataset-version.md). Use that walkthrough to store bytes by SHA-256 and retrieve them after the working file changes.

## 0.1.0 CLI limits (read before copying commands)

- `blacklake add` and `blacklake commit` print success and do **not** persist a new dataset revision.
- `blacklake status` returns empty staged, modified, and untracked lists.
- `blacklake push` / `blacklake pull` / `blacklake index` print success-like text and do not transfer objects or index into Solr.
- `blacklake search` prints that search is not yet implemented.
- There is no `blacklake merge` or `blacklake clone` command in 0.1.0.

Printed success from those commands is **not** evidence that a dataset was ingested, committed, indexed, or found.

See [CLI notes](../quickstart.md) for the same limits.

## What this page covers

This page shows a disposable ingest of **metadata** for a sample CSV:

1. Prepare a sample file
2. Initialize a local repo
3. Attach JSON-LD metadata
4. Validate metadata

Byte-level storage and restore use the object-store path in [Restore a dataset version](restore-dataset-version.md). Do not treat `add` / `commit` / `index` / `search` as that path.

## Step 1: Prepare dataset

Create a sample dataset:

```bash
cat > sales-2024.csv << EOF
date,product,revenue,units
2024-01-15,Laptop,1500.00,1
2024-01-16,Mouse,25.00,2
2024-01-17,Keyboard,75.00,1
2024-01-18,Monitor,300.00,1
2024-01-19,Headphones,150.00,1
EOF
```

## Step 2: Initialize repository

`blacklake init` requires S3 endpoint and bucket flags. The values below are disposable local placeholders, matching the restore walkthrough.

```bash
blacklake init \
  --s3-endpoint http://127.0.0.1:9 \
  --s3-bucket disposable-ingest \
  --s3-access-key local \
  --s3-secret-key local

blacklake meta init
```

## Step 3: Add metadata

```bash
blacklake meta add sales-2024.csv \
  --title "Sales Data 2024" \
  --description "Daily sales data for Q1 2024 including product, revenue, and units sold" \
  --creator "Sales Team" \
  --email "sales@company.com" \
  --keywords "sales,revenue,products,2024,q1" \
  --rights "Internal Use Only" \
  --license "https://company.com/license"
```

`meta add` writes object metadata under `.bl/objects/` using the file content hash. It does not create a dataset commit.

## Step 4: Validate metadata

```bash
blacklake meta validate --all
```

`meta validate --all` is the tested 0.1.0 validation surface. See [Dataset versioning](../getting-started/dataset-versioning.md).

## Store bytes for later restore

To keep the CSV bytes for later retrieval, follow [Restore a dataset version](restore-dataset-version.md). That walkthrough stores and retrieves blobs through the Python object store.

Do **not** copy these 0.1.0 CLI commands as a substitute:

```bash
# These commands exist in 0.1.0 and print text.
# They do not persist a dataset revision or index/search Solr.
blacklake add sales-2024.csv
blacklake commit -m "Add Q1 2024 sales data with metadata"
blacklake index sales-2024.csv
blacklake search "sales revenue"
```

After `add`, `blacklake status` still reports empty staged lists. After `commit`, `blacklake log` still shows only the initial commit created by `init`.

## Multiple files

You can attach metadata to more than one CSV:

```bash
for dataset in sales-*.csv; do
  blacklake meta add "$dataset" \
    --title "$(basename "$dataset" .csv)" \
    --creator "Sales Team" \
    --email "sales@company.com"
done
```

A loop that then runs `blacklake add` and `blacklake commit` still does not persist dataset revisions in 0.1.0.

## Branching

Local branch names can be created and checked out:

```bash
blacklake branch feature/new-analysis
blacklake checkout feature/new-analysis
```

0.1.0 has no `blacklake merge` command. See [Branch and Merge](branch-and-merge.md).

## Troubleshooting

**Metadata validation fails**

```bash
blacklake meta validate --all
```

**Need to retrieve prior bytes**

Use the content hash from [Restore a dataset version](restore-dataset-version.md). CLI `search` does not return catalog hits in 0.1.0.

**CLI printed success after add or commit**

That printout does not mean a revision was stored. Check [CLI notes](../quickstart.md).

## Next Steps

- **[Restore a dataset version](restore-dataset-version.md)** — verified 0.1.0 path
- **[CLI notes](../quickstart.md)** — stub and non-persisting command limits
- **[Branch and Merge](branch-and-merge.md)** — local branches; no merge or clone command
- **[Metadata Model](../metadata/model.md)** — JSON-LD shape
- **[CLI Reference](../cli/index.md)** — command flags
