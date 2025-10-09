# CLI Overview

The blacklake CLI provides a Git-like interface for managing data in S3/object storage systems.

## Philosophy

Blacklake follows Git's design philosophy:

- **Simple commands**: Easy to learn, familiar interface
- **Distributed**: Work locally, sync to remote storage
- **Versioned**: Track changes over time
- **Flexible**: Works with any S3-compatible storage

## Command Structure

```bash
blacklake [OPTIONS] COMMAND [ARGS]...
```

## Global Options

- `--version`: Show version and exit
- `--help`: Show help message

## Configuration

All commands read configuration from `.bl/config.yaml`. Make sure to configure your S3 storage before using commands that interact with remote storage.

## Next Steps

See [Commands](commands.md) for detailed information on each command.
