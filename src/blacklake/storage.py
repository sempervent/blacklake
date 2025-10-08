"""S3/Object store operations."""

from pathlib import Path

import boto3
from botocore.exceptions import ClientError

from blacklake.config import S3Config


class S3Store:
    """Vendor-agnostic S3/Object store interface."""

    def __init__(self, config: S3Config) -> None:
        """Initialize S3 store with configuration."""
        self.config = config
        self.client = boto3.client(
            "s3",
            endpoint_url=config.endpoint,
            region_name=config.region,
            aws_access_key_id=config.access_key,
            aws_secret_access_key=config.secret_key,
        )
        self.bucket = config.bucket

    def upload_file(self, local_path: Path, remote_key: str) -> bool:
        """Upload a file to the object store."""
        try:
            self.client.upload_file(str(local_path), self.bucket, remote_key)
            return True
        except ClientError as e:
            print(f"Error uploading file: {e}")
            return False

    def download_file(self, remote_key: str, local_path: Path) -> bool:
        """Download a file from the object store."""
        try:
            local_path.parent.mkdir(parents=True, exist_ok=True)
            self.client.download_file(self.bucket, remote_key, str(local_path))
            return True
        except ClientError as e:
            print(f"Error downloading file: {e}")
            return False

    def list_objects(self, prefix: str = "") -> list[str]:
        """List objects in the store with optional prefix."""
        try:
            response = self.client.list_objects_v2(Bucket=self.bucket, Prefix=prefix)
            if "Contents" not in response:
                return []
            return [obj["Key"] for obj in response["Contents"]]
        except ClientError as e:
            print(f"Error listing objects: {e}")
            return []

    def delete_object(self, remote_key: str) -> bool:
        """Delete an object from the store."""
        try:
            self.client.delete_object(Bucket=self.bucket, Key=remote_key)
            return True
        except ClientError as e:
            print(f"Error deleting object: {e}")
            return False

    def object_exists(self, remote_key: str) -> bool:
        """Check if an object exists in the store."""
        try:
            self.client.head_object(Bucket=self.bucket, Key=remote_key)
            return True
        except ClientError:
            return False
