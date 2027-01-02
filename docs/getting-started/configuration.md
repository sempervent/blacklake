# Configuration

Blacklake uses YAML configuration files stored in the `.bl/` directory.

`blacklake init` requires `--s3-endpoint` and `--s3-bucket`. Environment variables alone do not initialize a repository. See [Configuration](../configuration.md) and [Installation](../installation.md).

## Configuration File Location

- Default: `.bl/config.yaml` in your repository root
- Can be customized using environment variables

## Configuration Structure

### S3/Object Storage (Required)

```yaml
s3:
  endpoint: "https://s3.amazonaws.com"
  bucket: "my-bucket"
  region: "us-east-1"
  access_key: "YOUR_ACCESS_KEY"
  secret_key: "YOUR_SECRET_KEY"
```

#### S3 Configuration Options

- `endpoint`: S3 endpoint URL (AWS S3, MinIO, etc.)
- `bucket`: Bucket name for storing data
- `region`: AWS region (default: us-east-1)
- `access_key`: Access key ID (optional, can use IAM roles)
- `secret_key`: Secret access key (optional, can use IAM roles)

### Solr Search (Optional)

```yaml
solr:
  url: "http://localhost:8983/solr"
  collection: "blacklake"
```

#### Solr Configuration Options

- `url`: Solr server URL
- `collection`: Solr collection name

### PostgreSQL (Optional, for Server Mode)

```yaml
postgres:
  host: "localhost"
  port: 5432
  database: "blacklake"
  username: "blacklake"
  password: "YOUR_PASSWORD"
```

#### PostgreSQL Configuration Options

- `host`: Database host
- `port`: Database port (default: 5432)
- `database`: Database name
- `username`: Database username
- `password`: Database password

## Complete Example

```yaml
s3:
  endpoint: "https://s3.amazonaws.com"
  bucket: "my-blacklake-data"
  region: "us-east-1"
  access_key: "AKIAIOSFODNN7EXAMPLE"
  secret_key: "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"

solr:
  url: "http://localhost:8983/solr"
  collection: "blacklake"

postgres:
  host: "localhost"
  port: 5432
  database: "blacklake"
  username: "blacklake"
  password: "secure_password"
```

## Environment Variables

You can override configuration values using environment variables:

- `BLACKLAKE_S3_ENDPOINT`
- `BLACKLAKE_S3_BUCKET`
- `BLACKLAKE_S3_ACCESS_KEY`
- `BLACKLAKE_S3_SECRET_KEY`
- `BLACKLAKE_SOLR_URL`
- `BLACKLAKE_POSTGRES_HOST`

## Security Best Practices

1. **Never commit credentials**: Add `.bl/config.yaml` to `.gitignore`
2. **Use IAM roles**: When running on AWS, use IAM roles instead of access keys
3. **Encrypt at rest**: Enable encryption for your S3 bucket
4. **Use secrets management**: Store sensitive values in AWS Secrets Manager or similar
