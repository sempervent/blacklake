# CLI Commands

## Repository Management

### init

Initialize a new blacklake repository in the current directory.

```bash
blacklake init
```

Creates a `.bl/` directory with configuration templates.

### status

Show the current status of the working tree.

```bash
blacklake status
```

## File Operations

### add

Add file(s) to the staging area.

```bash
# Add a single file
blacklake add myfile.txt

# Add multiple files
blacklake add file1.txt file2.txt

# Add all files
blacklake add .
```

### commit

Commit staged changes with a message.

```bash
blacklake commit -m "Your commit message"
```

Options:
- `-m, --message TEXT`: Commit message (required)

## Remote Operations

### push

Push commits to remote object storage.

```bash
# Push to default remote (origin) and branch (main)
blacklake push

# Push to specific remote and branch
blacklake push --remote myremote mybranch
```

Options:
- `--remote TEXT`: Remote name (default: origin)

### pull

Pull commits from remote object storage.

```bash
# Pull from default remote (origin) and branch (main)
blacklake pull

# Pull from specific remote and branch
blacklake pull --remote myremote mybranch
```

Options:
- `--remote TEXT`: Remote name (default: origin)

## History

### log

Show commit history.

```bash
# Show last 10 commits
blacklake log

# Show last 20 commits
blacklake log --limit 20
```

Options:
- `--limit INTEGER`: Number of commits to show (default: 10)

## Search (Solr Integration)

### search

Search for data using Solr.

```bash
blacklake search "query terms"
```

Requires Solr to be configured in `.bl/config.yaml`.

### index

Index data into Solr for searching.

```bash
blacklake index mydata.json
```

Requires Solr to be configured in `.bl/config.yaml`.
