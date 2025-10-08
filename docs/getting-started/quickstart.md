# Quick Start

This guide will help you get started with blacklake in minutes.

## 1. Initialize a Repository

```bash
blacklake init
```

This creates a `.bl/` directory with configuration templates.

## 2. Configure S3 Storage

Edit `.bl/config.yaml`:

```yaml
s3:
  endpoint: "https://s3.amazonaws.com"
  bucket: "my-blacklake-bucket"
  region: "us-east-1"
  access_key: "YOUR_ACCESS_KEY"
  secret_key: "YOUR_SECRET_KEY"
```

## 3. Add Files

```bash
# Add a single file
blacklake add mydata.json

# Add multiple files
blacklake add data/*.csv

# Add all files in directory
blacklake add .
```

## 4. Commit Changes

```bash
blacklake commit -m "Initial commit with data files"
```

## 5. Push to Remote Storage

```bash
blacklake push
```

## 6. Check Status

```bash
blacklake status
```

## 7. View History

```bash
blacklake log
```

## 8. Search Data (with Solr)

First, configure Solr in `.bl/config.yaml`:

```yaml
solr:
  url: "http://localhost:8983/solr"
  collection: "blacklake"
```

Then index and search:

```bash
# Index data
blacklake index mydata.json

# Search
blacklake search "query terms"
```

## Next Steps

- Learn about [Configuration](configuration.md)
- Explore [CLI Commands](../cli/commands.md)
- Set up the [Server](../server/overview.md)
