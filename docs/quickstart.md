# Quickstart

Get Blacklake running in 5 minutes with a complete example.

!!! tip "Dataset versioning first"
    For a verified **restore dataset version** walkthrough (checksum gate, no Docker required), start with [Restore a dataset version](tutorials/restore-dataset-version.md) or [Dataset versioning](getting-started/dataset-versioning.md).

## Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) package manager
- Docker (for local services)

## Step 1: Install Blacklake

```bash
# Install with server extras
uv add blacklake[server]

# Or install from source
git clone https://github.com/sempervent/blacklake.git
cd blacklake
uv pip install -e ".[server]"
```

## Step 2: Start Local Services

```bash
# Start MinIO, PostgreSQL, and Solr
docker-compose up -d

# Wait for services to be ready
docker-compose ps
```

## Step 3: Initialize Repository

```bash
# Create a new directory
mkdir my-data-repo
cd my-data-repo

# Initialize Blacklake repository
blacklake init \
  --s3-endpoint http://localhost:9000 \
  --s3-bucket blacklake-data \
  --s3-access-key minioadmin \
  --s3-secret-key minioadmin
```

**Expected Output:**
```
✓ Initialized empty blacklake repository in .bl/
```

## Step 4: Add Data with Metadata

```bash
# Create a sample dataset
echo "name,age,city
Alice,30,New York
Bob,25,San Francisco
Charlie,35,Chicago" > people.csv

# Add metadata to the file
blacklake meta add people.csv \
  --title "People Dataset" \
  --description "Sample people data with demographics" \
  --creator "Data Team" \
  --email "data@company.com" \
  --keywords "demographics,people,dataset" \
  --rights "CC BY 4.0" \
  --license "https://creativecommons.org/licenses/by/4.0/"
```

**Expected Output:**
```
✓ Metadata added for people.csv
```

## Step 5: Stage and Commit

```bash
# Add file to staging
blacklake add people.csv

# Check status
blacklake status
```

**Expected Output:**
```
On branch main
Changes to be committed:
  people.csv (new file)

Untracked files:
  (none)
```

```bash
# Commit changes
blacklake commit -m "Add people dataset with metadata"
```

**Expected Output:**
```
✓ Changes committed
```

## Step 6: Push to S3

```bash
# Push to remote S3 storage
blacklake push origin main
```

**Expected Output:**
```
Pushing to origin/main...
✓ Pushed 1 objects to S3
```

## Step 7: Index for Search

```bash
# Index the data for search
blacklake index people.csv
```

**Expected Output:**
```
Indexing: people.csv
✓ Data indexed
```

## Step 8: Search Your Data

```bash
# Search for data
blacklake search "people demographics"
```

**Expected Output:**
```
Searching for: people demographics
Found 1 result:
- people.csv: People Dataset (Sample people data with demographics)
```

## Step 9: View Metadata

```bash
# List all metadata
blacklake meta export --format jsonld
```

**Expected Output:**
```json
{
  "@context": "../contexts/blacklake.context.jsonld",
  "@graph": [
    {
      "id": "bl:obj:sha256:abc123...",
      "type": ["Object", "dcterms:Dataset"],
      "title": "People Dataset",
      "description": "Sample people data with demographics",
      "creator": {
        "id": "urn:uuid:...",
        "type": "Person",
        "name": "Data Team",
        "mbox": "mailto:data@company.com"
      },
      "keyword": ["demographics", "people", "dataset"],
      "rights": "CC BY 4.0",
      "license": {
        "id": "https://creativecommons.org/licenses/by/4.0/"
      }
    }
  ]
}
```

## What's Next?

- **[Configuration](configuration.md)** - Set up production environments
- **[CLI Reference](cli/index.md)** - Complete command documentation
- **[Metadata Model](metadata/model.md)** - Understanding semantic metadata
- **[Architecture](architecture/overview.md)** - How Blacklake works internally

## Troubleshooting

### Services Not Starting

```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs minio
docker-compose logs postgres
docker-compose logs solr
```

### S3 Connection Issues

```bash
# Test S3 connection
curl http://localhost:9000/minio/health/live
```

### Database Connection Issues

```bash
# Check PostgreSQL
docker-compose exec postgres psql -U blacklake -d blacklake -c "SELECT 1;"
```

## Next Steps

- **[Installation Guide](installation.md)** - Detailed installation options
- **[Configuration](configuration.md)** - Production configuration
- **[Tutorials](tutorials/ingest-dataset.md)** - Advanced workflows
