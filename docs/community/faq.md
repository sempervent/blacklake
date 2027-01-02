# FAQ

Frequently asked questions about Blacklake.

## General Questions

### What is Blacklake?

**Python Blacklake** is a git-like data storage and retrieval system for S3-compatible object stores with semantic metadata (JSON-LD, Dublin Core, FOAF, OWL). A separate **[Rust implementation](https://sempervent.github.io/s3-rust-data-portal/)** exists for other deployment needs.

### How do I restore an old dataset version?

Retrieve the bytes for a known SHA-256 from `.bl/objects/`—see [Restore a dataset version](../tutorials/restore-dataset-version.md). In 0.1.0, CLI `add` / `commit` / `log` do not persist dataset revisions. Content-hash restore is different from [database backup restore](../ops/backups.md).

### How is Blacklake different from Git?

Blacklake is designed for data storage rather than source code, with features like:
- Semantic metadata with JSON-LD
- S3-compatible object storage
- Full-text search integration
- Data validation with SHACL

### What object stores are supported?

Blacklake targets the **S3 API** (boto3). **MinIO** is the primary path used in local docs and CI-shaped demos. Other vendors (AWS S3, etc.) are expected to work when endpoint, signing, and bucket policies match your environment—validate uploads and downloads in a throwaway bucket before production.

## Technical Questions

### How does content addressing work?

Blacklake uses SHA-256 hashing for content addressing:
- Same content = same hash
- Immutable objects
- Deduplication
- Integrity verification

### What metadata standards are supported?

- **Dublin Core**: Core metadata properties
- **FOAF**: People and organizations
- **OWL**: Ontology definitions
- **SHACL**: Data validation

### How does search work?

When the optional server and Solr stack are running, indexing and search use Apache Solr ([Solr guide](../search/solr.md)). CLI `blacklake search` / `blacklake index` are **not implemented** in 0.1.0—use the API or Solr directly.

## Usage Questions

### How do I get started?

The PyPI package `blacklake` is unpublished, so `uv add blacklake[server]` and `pip install blacklake` fail. Install from a source clone with the extra currently required for `watchdog`:

```bash
git clone https://github.com/sempervent/blacklake.git
cd blacklake
pip install -e ".[metadata]"
```

`blacklake init` requires `--s3-endpoint` and `--s3-bucket`. Bare `blacklake init` and init with only `S3_*` environment variables fail with `Error: S3 endpoint and bucket are required`.

1. Install from source as above. See [Installation](../installation.md).
2. Initialize with the required S3 flags, for example the disposable restore-tutorial values:

```bash
blacklake init \
  --s3-endpoint http://127.0.0.1:9 \
  --s3-bucket disposable-restore \
  --s3-access-key local \
  --s3-secret-key local
```

3. Follow [Restore a dataset version](../tutorials/restore-dataset-version.md).
4. `blacklake commit` prints success in 0.1.0 and does not yet persist a dataset revision.

### How do I add metadata to files?

Use the `meta add` command:
```bash
blacklake meta add data.csv \
  --title "Sales Data" \
  --creator "Data Team" \
  --description "Q1-Q4 sales data"
```

### How do I search my data?

CLI `blacklake search` is **not implemented** in 0.1.0; the command prints that search is unfinished. When the optional server and Solr stack are running, query Solr or the HTTP API instead—see [How does search work?](#how-does-search-work) and the [Solr guide](../search/solr.md).

## Troubleshooting

### Common Issues

**S3 Connection Failed**
- Check credentials
- Verify endpoint URL
- Test with `curl`

**Database Connection Issues**
- Check PostgreSQL status
- Verify connection string
- Check firewall settings

**Search Not Working**
- Verify Solr is running
- Check index status
- Re-index data if needed

### Getting Help

- **Documentation**: [Full docs](https://sempervent.github.io/blacklake)
- **GitHub Issues**: [Report bugs](https://github.com/sempervent/blacklake/issues)
- **Discussions**: [Ask questions](https://github.com/sempervent/blacklake/discussions)

## Next Steps

- **[Contributing](contributing.md)** - How to contribute
- **[Roadmap](roadmap.md)** - Future development plans
- **[Glossary](glossary.md)** - Terminology reference
