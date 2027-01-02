# CLI Reference

Command flags for the **Python Blacklake** 0.1.0 CLI. The verified first path is [Restore a dataset version](../tutorials/restore-dataset-version.md).

## 0.1.0 CLI limits (read before copying commands)

These limits apply to every example on this page:

- `blacklake add` and `blacklake commit` print success and do **not** persist a new dataset revision.
- `blacklake status` returns empty staged, modified, and untracked lists.
- `blacklake push` and `blacklake pull` are stubs. They print success-like text and do not transfer objects.
- `blacklake index` is a stub. It prints success-like text and does not index into Solr.
- `blacklake search` prints that search is not yet implemented.
- There is no `merge` or `clone` command in 0.1.0.

Printed success from `add`, `commit`, `push`, `pull`, or `index` is **not** evidence that a dataset revision was stored or that objects reached S3.

See [CLI notes](../quickstart.md). Do not treat the workflow at the bottom of older notes as a working 0.1.0 tutorial.

## Overview

Blacklake provides a command-line interface for local repository setup, metadata, and refs. Several git-like commands are present and unfinished in 0.1.0.

## Command Structure

```bash
blacklake [GLOBAL_OPTIONS] COMMAND [COMMAND_OPTIONS] [ARGUMENTS]
```

### Global Options

| Option | Description |
|--------|-------------|
| `--version` | Show version and exit |
| `--help` | Show help and exit |

## Available Commands

```
Usage:  [OPTIONS] COMMAND [ARGS]...

  Blacklake: A git-like data storage and retrieval system for S3/object
  stores.

Options:
  --version  Show the version and exit.
  --help     Show this message and exit.

Commands:
  add             Add file(s) to the staging area.
  branch          List, create, or delete branches.
  checkout        Checkout a branch or commit.
  commit          Commit staged changes.
  daemon          Daemon commands for automatic metadata processing.
  index           Index data into Solr.
  init            Initialize a new blacklake repository.
  log             Show commit logs.
  meta            Metadata management commands.
  pull            Pull commits from remote object store.
  push            Push commits to remote object store.
  remote-add      Add a remote repository.
  remote-set-url  Set remote repository URL.
  rm              Remove file(s) from the staging area.
  search          Search for data using Solr.
  status          Show the working tree status.
  tag             Create a tag.
  watch           Watch mode commands for automatic metadata processing.
```

## Command Details

### Repository Management

#### `blacklake init`

Initialize a new Blacklake repository.

```bash
blacklake init [OPTIONS]
```

**Options:**
- `--bare` - Create bare repository
- `--s3-endpoint` - S3 endpoint URL (required)
- `--s3-bucket` - S3 bucket name (required)
- `--s3-region` - S3 region (default: us-east-1)
- `--s3-access-key` - S3 access key
- `--s3-secret-key` - S3 secret key

**Examples:**
```bash
# Disposable local flags, matching the restore walkthrough
blacklake init \
  --s3-endpoint http://127.0.0.1:9 \
  --s3-bucket disposable-restore \
  --s3-access-key local \
  --s3-secret-key local
```

On success the CLI prints that an empty repository was initialized in `.bl/`.

#### `blacklake status`

Show working tree status.

```bash
blacklake status
```

0.1.0 does not accept `--porcelain` or `--short`. `get_working_tree_status` returns empty staged, modified, and untracked lists, so `status` reports a clean tree even after `add`.

### File Operations

#### `blacklake add`

Prints that files were added to the staging area.

```bash
blacklake add PATH...
```

**0.1.0 behavior:** prints staging text. Does not stage file bytes into `.bl/objects/`. There is no `--all` or `--force` flag.

**Example:**
```bash
blacklake add data.csv
```

Do not treat the success printout as proof that a file was staged.

#### `blacklake rm`

Prints that files were removed from the staging area.

```bash
blacklake rm PATH...
```

**0.1.0 behavior:** stub removal. There is no `--cached` or `--force` flag.

#### `blacklake commit`

Prints that changes were committed.

```bash
blacklake commit -m MESSAGE
```

**Options:**
- `-m, --message` - Commit message (required)
- `--author` - Commit author (format: `Name <email>`)

**0.1.0 behavior:** prints success and does **not** persist a new dataset revision. After `commit`, `log` still shows the initial commit created by `init`. There is no `--email` flag.

**Example:**
```bash
blacklake commit -m "Add sales data"
```

Do not treat the success printout as proof that a revision was stored.

### Remote Operations

#### `blacklake push` / `blacklake pull`

```bash
blacklake push [--remote origin] [branch]
blacklake pull [--remote origin] [branch]
```

**0.1.0 behavior:** stubs. They print success-like text and do not transfer objects.

#### `blacklake search` / `blacklake index`

```bash
blacklake search QUERY
blacklake index PATH
```

**0.1.0 behavior:** `search` prints that search is not yet implemented. `index` prints success-like text and does not index into Solr. See [Solr](../search/solr.md) and [FAQ](../community/faq.md).

### Metadata Commands

#### `blacklake meta`

Metadata management commands.

```bash
blacklake meta [COMMAND] [OPTIONS]
```

#### `blacklake meta init`

Initialize metadata system.

```bash
blacklake meta init
```

#### `blacklake meta add`

Add metadata to an object.

```bash
blacklake meta add [OPTIONS] PATH
```

**Options:**
- `--title` - Object title
- `--description` - Object description
- `--creator` - Creator name
- `--email` - Creator email
- `--keywords` - Comma-separated keywords
- `--rights` - Rights statement
- `--license` - License URL

**Examples:**
```bash
blacklake meta add data.csv --title "Sales Data"

blacklake meta add data.csv \
  --title "Sales Data 2024" \
  --description "Q1-Q4 sales data" \
  --creator "Data Team" \
  --email "data@company.com" \
  --keywords "sales,revenue,2024" \
  --rights "CC BY 4.0" \
  --license "https://creativecommons.org/licenses/by/4.0/"
```

#### `blacklake meta validate`

Validate metadata.

```bash
blacklake meta validate --all
```

**Options:**
- `--all` - Validate all metadata files
- `--policy` - Policy to validate against

#### `blacklake meta export`

Export metadata in specified format.

```bash
blacklake meta export [OPTIONS]
```

**Options:**
- `--format` - Export format (`ttl`, `nquads`, `jsonld`)

## Verified 0.1.0 path

Do not copy `add` / `commit` / `push` / `search` as a complete workflow. Follow [Restore a dataset version](../tutorials/restore-dataset-version.md):

1. `blacklake init` with S3 endpoint and bucket flags
2. `blacklake meta init` and `blacklake meta add`
3. Store and retrieve bytes by SHA-256 through the Python object store

Metadata-only steps are also on [Ingest dataset metadata](../tutorials/ingest-dataset.md).

## Next Steps

- **[Restore a dataset version](../tutorials/restore-dataset-version.md)** - Verified first path
- **[CLI notes](../quickstart.md)** - 0.1.0 stub and non-persisting command limits
- **[Server API](../server/api.md)** - REST API documentation
- **[Metadata Model](../metadata/model.md)** - Understanding semantic metadata
- **[Architecture](../architecture/overview.md)** - How Blacklake works
