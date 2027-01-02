# Branch and Merge

**Python Blacklake** 0.1.0 can list, create, delete, and check out **local** branches. It does **not** provide `blacklake merge` or `blacklake clone`. `add` / `commit` / `push` also do not persist or transfer a dataset revision.

The verified first path is [Restore a dataset version](restore-dataset-version.md).

## 0.1.0 CLI limits (read before copying commands)

- `blacklake branch` and `blacklake checkout` operate on local refs.
- `blacklake add` and `blacklake commit` print success and do **not** persist a new dataset revision.
- `blacklake push` is a stub. It prints success-like text and does not transfer objects.
- `blacklake merge` is **not** a CLI command in `src/blacklake/cli.py`.
- `blacklake clone` is **not** a CLI command in 0.1.0.
- `blacklake diff`, `blacklake branch -r`, and `blacklake log --graph` are also absent from the 0.1.0 CLI.

Do not copy merge or clone examples from older notes. They will fail because those commands do not exist.

See [CLI notes](../quickstart.md).

## Local branch workflow

### 1. Create and switch to a feature branch

```bash
blacklake branch feature/new-analysis
blacklake checkout feature/new-analysis
```

These commands use local refs. They do not publish a remote branch.

### 2. Attach metadata on that branch

```bash
blacklake meta add analysis-results.csv \
  --title "Sales Analysis Results" \
  --creator "Analytics Team" \
  --description "Statistical analysis of sales data"
```

The file must exist before `meta add`.

Do **not** treat the following as a working 0.1.0 publish step:

```bash
# Prints success in 0.1.0. Does not persist a dataset revision.
blacklake add analysis-results.csv
blacklake commit -m "Add sales analysis results"
```

To keep bytes for later retrieval, use [Restore a dataset version](restore-dataset-version.md).

### 3. Return to main

```bash
blacklake checkout main
```

0.1.0 cannot merge `feature/new-analysis` into `main`. There is no merge command, and `commit` does not record branch-specific dataset revisions.

## Collaboration notes

There is no `blacklake clone` command. Cloning a Git repository with `git clone` copies source code, not a Blacklake dataset history.

`blacklake push origin user/john-doe` is not a working remote publish path in 0.1.0. `push` is a stub. See the restore tutorial for local byte retrieval.

A personal-branch sketch can still create a local ref:

```bash
blacklake branch user/local-work
blacklake checkout user/local-work
```

Attaching metadata on that branch uses `blacklake meta add`, as in the ingest metadata page. `add` / `commit` still do not persist a dataset revision.

## Branch management

These local commands exist in 0.1.0:

```bash
blacklake branch
blacklake branch -a
blacklake branch -d feature/old-analysis
```

## Next Steps

- **[Restore a dataset version](restore-dataset-version.md)** — verified 0.1.0 path
- **[Ingest dataset metadata](ingest-dataset.md)** — metadata sidecars without treating `add` / `commit` as working
- **[CLI notes](../quickstart.md)** — 0.1.0 limits
- **[CLI Reference](../cli/index.md)** — commands that exist in 0.1.0
- **[Architecture](../architecture/overview.md)** — system overview
