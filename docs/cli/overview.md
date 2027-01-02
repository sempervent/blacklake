# CLI Overview

The **Python Blacklake** CLI exposes git-like command names. In 0.1.0, several of those commands print success without persisting or transferring dataset revisions.

The verified first path is [Restore a dataset version](../tutorials/restore-dataset-version.md). Read [CLI notes](../quickstart.md) before copying `add`, `commit`, `push`, `index`, or `search`.

## 0.1.0 CLI limits

- `add` / `commit` print success and do **not** persist a dataset revision.
- `status` returns empty staged, modified, and untracked lists.
- `push` / `pull` / `index` are stubs.
- `search` prints that search is not yet implemented.
- There is no `merge` or `clone` command.

## Command Structure

```bash
blacklake [OPTIONS] COMMAND [ARGS]...
```

## Global Options

- `--version`: Show version and exit
- `--help`: Show help message

## Configuration

`blacklake init` requires S3 endpoint and bucket flags. Later commands read repository state from `.bl/`. Remote transfer through `push` / `pull` is unfinished in 0.1.0.

## Next Steps

- [Restore a dataset version](../tutorials/restore-dataset-version.md)
- [Commands](commands.md)
- [CLI reference](index.md)
- [CLI notes](../quickstart.md)
