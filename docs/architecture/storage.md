# Storage Architecture

The storage layer provides a vendor-agnostic interface for S3/object storage systems.

## Design

Blacklake uses content-addressable storage similar to Git:

- Files are stored by their SHA hash
- Deduplication is automatic (same content = same hash)
- Immutable objects
- Efficient storage

For a hands-on **restore dataset version** flow (retrieve prior bytes and verify SHA-256), see [Restore a dataset version](../tutorials/restore-dataset-version.md). That is **logical** history, not [database backup restore](../ops/backups.md).

## S3 Key Structure

```
blacklake/
├── objects/
│   └── <sha256>/  # Object storage by hash
│       └── data
├── commits/
│   └── <sha256>.json  # Commit metadata
└── refs/
    └── heads/
        └── main  # Branch pointers
```

## Storage Operations

### Upload

```python
from blacklake.storage import S3Store
from blacklake.config import S3Config

config = S3Config(
    endpoint="https://s3.amazonaws.com",
    bucket="my-bucket",
    region="us-east-1"
)

store = S3Store(config)
store.upload_file(Path("myfile.txt"), "objects/abc123/data")
```

### Download

```python
store.download_file("objects/abc123/data", Path("myfile.txt"))
```

### List

```python
objects = store.list_objects(prefix="objects/")
for obj in objects:
    print(obj)
```

### Delete

```python
store.delete_object("objects/abc123/data")
```

## Supported Storage Backends

### AWS S3

```yaml
s3:
  endpoint: "https://s3.amazonaws.com"
  bucket: "my-bucket"
  region: "us-east-1"
  access_key: "YOUR_KEY"
  secret_key: "YOUR_SECRET"
```

### MinIO

```yaml
s3:
  endpoint: "http://localhost:9000"
  bucket: "blacklake"
  region: "us-east-1"
  access_key: "minioadmin"
  secret_key: "minioadmin"
```

### DigitalOcean Spaces

```yaml
s3:
  endpoint: "https://nyc3.digitaloceanspaces.com"
  bucket: "my-space"
  region: "nyc3"
  access_key: "YOUR_KEY"
  secret_key: "YOUR_SECRET"
```

### Backblaze B2

```yaml
s3:
  endpoint: "https://s3.us-west-000.backblazeb2.com"
  bucket: "my-bucket"
  region: "us-west-000"
  access_key: "YOUR_KEY"
  secret_key: "YOUR_SECRET"
```

## Performance Optimization

### Multipart Upload

For large files, use multipart upload:

```python
# Automatically handled by boto3 for files > 5MB
store.upload_file(large_file, key)
```

### Parallel Downloads

Download multiple files in parallel:

```python
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=10) as executor:
    futures = [
        executor.submit(store.download_file, key, path)
        for key, path in files
    ]
```

### Transfer Acceleration

Enable S3 Transfer Acceleration for faster uploads:

```yaml
s3:
  endpoint: "https://s3-accelerate.amazonaws.com"
  # ... other config
```

## Data Consistency

- **Read-after-write consistency**: S3 provides consistency for new objects
- **Eventual consistency**: Updates may take time to propagate
- **Versioning**: Enable S3 versioning for data protection

## Storage Costs

Optimize storage costs:

1. **Lifecycle policies**: Move old objects to cheaper storage classes
2. **Compression**: Compress data before upload
3. **Deduplication**: Content-addressable storage eliminates duplicates
4. **Intelligent Tiering**: Use S3 Intelligent-Tiering for automatic cost optimization

## Security

### Encryption at Rest

Enable S3 server-side encryption:

```yaml
# AWS S3 with SSE-S3
s3:
  endpoint: "https://s3.amazonaws.com"
  # SSE-S3 is enabled by default in boto3
```

### Encryption in Transit

All data is encrypted in transit using HTTPS.

### Access Control

Use IAM policies for fine-grained access control:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject",
        "s3:DeleteObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::my-bucket",
        "arn:aws:s3:::my-bucket/*"
      ]
    }
  ]
}
```

## Backup and Disaster Recovery

### Cross-Region Replication

Enable S3 cross-region replication for disaster recovery:

```yaml
# Primary region
s3:
  endpoint: "https://s3.us-east-1.amazonaws.com"
  bucket: "my-bucket"
  region: "us-east-1"
```

### Versioning

**S3 bucket versioning** (below) protects objects in a bucket; it is not the same as [restoring a Python Blacklake dataset revision](../tutorials/restore-dataset-version.md) from `.bl/objects/`.

Enable versioning to protect against accidental deletion:

```bash
aws s3api put-bucket-versioning \
  --bucket my-bucket \
  --versioning-configuration Status=Enabled
```
