# CLI Commands

**Python Blacklake** 0.1.0 command notes. The verified first path is [Restore a dataset version](../tutorials/restore-dataset-version.md).

## 0.1.0 CLI limits (read before copying commands)

- `blacklake add` and `blacklake commit` print success and do **not** persist a new dataset revision.
- `blacklake status` returns empty staged, modified, and untracked lists.
- `blacklake push` and `blacklake pull` are stubs. They print success-like text and do not transfer objects.
- `blacklake search` prints that search is not yet implemented.
- `blacklake index` is a stub. It prints success-like text and does not index into Solr.
- There is no `merge` or `clone` command.

See [CLI notes](../quickstart.md) and the generated [CLI reference](index.md).

## Repository Management

### init

Initialize a new blacklake repository in the current directory.

```bash
blacklake init \
  --s3-endpoint http://127.0.0.1:9 \
  --s3-bucket disposable-restore \
  --s3-access-key local \
  --s3-secret-key local
```

`init` requires S3 endpoint and bucket flags. It creates a `.bl/` directory.

### status

Show the current status of the working tree.

```bash
blacklake status
```

In 0.1.0 this reports empty staged, modified, and untracked lists.

## File Operations

### add

The command exists and prints staging text. It does **not** stage file bytes into `.bl/objects/` in 0.1.0.

```bash
blacklake add myfile.txt
blacklake add file1.txt file2.txt
```

There is no working “add all files” behavior. `blacklake add .` still only prints stub staging text.

### commit

The command exists and prints success. It does **not** persist a new dataset revision in 0.1.0.

```bash
blacklake commit -m "Your commit message"
```

Options:
- `-m, --message TEXT`: Commit message (required)
- `--author TEXT`: Commit author (format: `Name <email>`)

After `commit`, `log` still shows the initial commit created by `init`.

## Remote Operations

### push

Stub in 0.1.0. Prints success-like text and does not transfer objects.

```bash
blacklake push
blacklake push --remote myremote mybranch
```

Options:
- `--remote TEXT`: Remote name (default: origin)

### pull

Stub in 0.1.0. Prints success-like text and does not transfer objects.

```bash
blacklake pull
blacklake pull --remote myremote mybranch
```

Options:
- `--remote TEXT`: Remote name (default: origin)

## History

### log

Show commit history.

```bash
blacklake log
blacklake log --limit 20
blacklake log --oneline
```

Options:
- `--limit INTEGER`: Number of commits to show (default: 10)
- `--oneline`: Show one line per commit

After `init`, `log` shows the initial commit. 0.1.0 `commit` does not append a dataset revision to that history.

## Search (Solr Integration)

### search

The command exists. In 0.1.0 it prints that search is not yet implemented.

```bash
blacklake search "query terms"
```

Solr-backed discovery needs the optional server stack. See [Solr](../search/solr.md) and [FAQ](../community/faq.md).

### index

Stub in 0.1.0. Prints success-like text and does not index into Solr.

```bash
blacklake index mydata.json
```

## Next steps

- [Restore a dataset version](../tutorials/restore-dataset-version.md)
- [CLI notes](../quickstart.md)
- [CLI reference](index.md)
