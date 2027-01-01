# Metadata Daemon & Watch Mode

The Blacklake metadata daemon provides automatic metadata processing for files as they are created or modified.

## Overview

The daemon system includes:

- **File System Watching**: Automatic detection of new/modified files
- **Batch Processing**: Efficient processing of multiple files
- **Solr Integration**: Automatic indexing for search and suggestions
- **System Service**: systemd (Linux) and launchd (macOS) integration
- **Configuration**: Flexible configuration via JSON files

## Quick Start

### Start Daemon

```bash
# Start daemon for a directory
blacklake daemon start /data

# With configuration
blacklake daemon start /data --config /etc/blacklake/daemon.conf

# With specific options
blacklake daemon start /data --policy=open-data --llm --solr-url=http://localhost:8983/solr/blacklake
```

### Run Once

```bash
# Process all files once
blacklake daemon run-once /data

# With specific pattern
blacklake daemon run-once /data --pattern="*.pdf"
```

### Watch Mode (Alias)

```bash
# Start watch mode (same as daemon start)
blacklake watch start /data
```

## Configuration

### Daemon Configuration File

Create a JSON configuration file:

```json
{
  "recursive": true,
  "pattern": "*",
  "policy": "open-data",
  "llm_enrich": false,
  "solr_url": "http://localhost:8983/solr/blacklake",
  "log_file": "/var/log/blacklake/daemon.log",
  "ignore_patterns": [
    ".*",
    "*.tmp",
    "*.temp",
    "*.log",
    "*.lock"
  ],
  "max_file_size": 104857600,
  "batch_delay": 5.0,
  "extractors": ["common", "text", "pdf", "image", "tabular", "geo"]
}
```

### Configuration Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `recursive` | boolean | `true` | Watch subdirectories |
| `pattern` | string | `"*"` | File pattern to watch |
| `policy` | string | `null` | Default policy to apply |
| `llm_enrich` | boolean | `false` | Enable LLM enrichment |
| `solr_url` | string | `null` | Solr URL for indexing |
| `log_file` | string | `null` | Log file path |
| `ignore_patterns` | array | `[".*", "*.tmp", ...]` | Patterns to ignore |
| `max_file_size` | integer | `104857600` | Max file size (100MB) |
| `batch_delay` | float | `5.0` | Batch processing delay (seconds) |
| `extractors` | array | `null` | Specific extractors to use |

## System Service Installation

### Linux (systemd)

```bash
# Install systemd service
blacklake daemon install-systemd --service-name=blacklake-metadata --user=blacklake --watch-path=/data

# Start service
sudo systemctl start blacklake-metadata

# Enable auto-start
sudo systemctl enable blacklake-metadata

# Check status
sudo systemctl status blacklake-metadata

# View logs
sudo journalctl -u blacklake-metadata -f
```

### macOS (launchd)

```bash
# Install launchd service
blacklake daemon install-launchd --service-name=com.blacklake.metadata --user=blacklake --watch-path=/data

# Start service
sudo launchctl start com.blacklake.metadata

# Check status
launchctl list | grep com.blacklake.metadata

# View logs
tail -f /var/log/blacklake/daemon.log
```

## Solr Integration

### Automatic Indexing

When Solr is configured, the daemon automatically indexes metadata:

```json
{
  "solr_url": "http://localhost:8983/solr/blacklake"
}
```

### Search and Suggestions

The daemon enables:

- **Keyword suggestions**: Based on existing metadata
- **Similar file detection**: Find files with similar metadata
- **Controlled vocabularies**: Get standardized terms
- **Auto-complete**: For metadata fields

## API Integration

### Metadata Suggestions

```bash
# Get suggestions for a file
curl -X POST http://localhost:8000/metadata/suggest \
  -H "Content-Type: application/json" \
  -d '{"file_path": "/data/document.pdf", "policy": "open-data"}'
```

### Validation

```bash
# Validate metadata
curl -X POST http://localhost:8000/metadata/validate \
  -H "Content-Type: application/json" \
  -d '{"file_path": "/data/document.pdf", "policy": "open-data"}'
```

### Apply Metadata

```bash
# Apply metadata
curl -X POST http://localhost:8000/metadata/apply \
  -H "Content-Type: application/json" \
  -d '{"file_path": "/data/document.pdf", "metadata": {...}, "policy": "open-data"}'
```

## Monitoring

### Log Files

```bash
# View daemon logs
tail -f /var/log/blacklake/daemon.log

# View system logs (systemd)
sudo journalctl -u blacklake-metadata -f

# View system logs (launchd)
tail -f /var/log/blacklake/daemon.log
```

### Health Checks

```bash
# Check daemon status
blacklake daemon status

# Check Solr connectivity
curl http://localhost:8983/solr/blacklake/admin/ping

# Check API health
curl http://localhost:8000/health/db
```

## Troubleshooting

### Common Issues

#### Daemon Not Starting
```bash
# Check configuration
blacklake daemon start /data --config /etc/blacklake/daemon.conf --dry-run

# Check permissions
ls -la /data
```

#### Files Not Being Processed
```bash
# Check ignore patterns
grep -E "ignore_patterns" /etc/blacklake/daemon.conf

# Check file size limits
ls -lh /data/problematic-file.pdf
```

#### Solr Connection Issues
```bash
# Test Solr connectivity
curl http://localhost:8983/solr/blacklake/admin/ping

# Check Solr logs
tail -f /var/log/solr/solr.log
```

### Debug Mode

```bash
# Enable debug logging
export BL_DEBUG=1
blacklake daemon start /data
```

## Best Practices

### 1. Configuration
- Use configuration files for production
- Set appropriate file size limits
- Configure ignore patterns for temporary files
- Use batch processing for efficiency

### 2. Monitoring
- Monitor log files regularly
- Set up alerts for failures
- Monitor disk space for logs
- Check Solr performance

### 3. Security
- Run daemon as non-root user
- Restrict file system access
- Use secure Solr connections
- Monitor for suspicious activity

### 4. Performance
- Tune batch delay for your workload
- Monitor memory usage
- Use appropriate extractors
- Consider file size limits

## Examples

### Basic Setup

```bash
# Create configuration
cat > /etc/blacklake/daemon.conf << EOF
{
  "recursive": true,
  "pattern": "*",
  "policy": "open-data",
  "solr_url": "http://localhost:8983/solr/blacklake",
  "log_file": "/var/log/blacklake/daemon.log"
}
EOF

# Start daemon
blacklake daemon start /data --config /etc/blacklake/daemon.conf
```

### Production Setup

```bash
# Install systemd service
blacklake daemon install-systemd \
  --service-name=blacklake-metadata \
  --user=blacklake \
  --watch-path=/data \
  --config-file=/etc/blacklake/daemon.conf

# Start service
sudo systemctl start blacklake-metadata

# Enable auto-start
sudo systemctl enable blacklake-metadata
```

### Development Setup

```bash
# Start with debug logging
BL_DEBUG=1 blacklake daemon start /data --llm --solr-url=http://localhost:8983/solr/blacklake
```

## Next Steps

- **[Automatic Metadata](automatic.md)** - Understanding the metadata system
- **[API Reference](../server/api.md)** - Programmatic access
- **[Solr Integration](../search/solr.md)** - Search and indexing
- **[Observability](../ops/observability.md)** - Monitoring and alerts
