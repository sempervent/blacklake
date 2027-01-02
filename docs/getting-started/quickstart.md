# Quick Start

**Python Blacklake** 0.1.0 does not yet persist dataset revisions through `add` / `commit`. Start with the verified restore walkthrough.

**Related project:** [Blacklake (Rust) / s3-rust-data-portal](https://sempervent.github.io/s3-rust-data-portal/) uses a different toolchain. This documentation covers **Python Blacklake** only.

**[Restore a dataset version](../tutorials/restore-dataset-version.md)** initializes a disposable repo, stores v1 bytes by SHA-256, changes the working file, retrieves the prior bytes, and checks the checksum.

Read [Dataset versioning](dataset-versioning.md) for concepts and the tested 0.1.0 surface. Read [CLI notes](../quickstart.md) before copying `add`, `commit`, `push`, `index`, or `search`.

## 0.1.0 CLI limits

- `blacklake add` and `blacklake commit` print success and do **not** persist a new dataset revision.
- `blacklake push` and `blacklake pull` are stubs.
- `blacklake index` and `blacklake search` are stubs. Solr search needs the optional server stack; see [Solr](../search/solr.md).

`blacklake init` requires S3 endpoint and bucket flags. The restore tutorial shows the disposable flags used for local verification.

## Next steps

- [Restore a dataset version](../tutorials/restore-dataset-version.md)
- [Installation](../installation.md)
- [CLI notes](../quickstart.md)
