"""Configuration management for blacklake."""

from pathlib import Path

import yaml
from pydantic import BaseModel, Field


class S3Config(BaseModel):
    """S3/Object store configuration."""

    endpoint: str = Field(description="S3 endpoint URL")
    bucket: str = Field(description="Bucket name")
    region: str | None = Field(default="us-east-1", description="AWS region")
    access_key: str | None = Field(default=None, description="Access key ID")
    secret_key: str | None = Field(default=None, description="Secret access key")


class SolrConfig(BaseModel):
    """Solr configuration."""

    url: str = Field(default="http://localhost:8983/solr", description="Solr URL")
    collection: str = Field(default="blacklake", description="Solr collection name")


class PostgresConfig(BaseModel):
    """PostgreSQL configuration."""

    host: str = Field(default="localhost", description="PostgreSQL host")
    port: int = Field(default=5432, description="PostgreSQL port")
    database: str = Field(default="blacklake", description="Database name")
    username: str = Field(description="Database username")
    password: str = Field(description="Database password")

    @property
    def connection_string(self) -> str:
        """Generate PostgreSQL connection string."""
        return (
            f"postgresql://{self.username}:{self.password}"
            f"@{self.host}:{self.port}/{self.database}"
        )


class BlacklakeConfig(BaseModel):
    """Main blacklake configuration."""

    s3: S3Config
    solr: SolrConfig | None = None
    postgres: PostgresConfig | None = None

    @classmethod
    def load(cls, config_path: Path) -> "BlacklakeConfig":
        """Load configuration from YAML file."""
        with open(config_path) as f:
            data = yaml.safe_load(f)
        return cls.model_validate(data)

    def save(self, config_path: Path) -> None:
        """Save configuration to YAML file."""
        with open(config_path, "w") as f:
            yaml.dump(self.model_dump(exclude_none=True), f, default_flow_style=False)


def get_config_path() -> Path:
    """Get the path to the blacklake config file."""
    return Path.cwd() / ".bl" / "config.yaml"


def load_config() -> BlacklakeConfig | None:
    """Load configuration from the default location."""
    config_path = get_config_path()
    if not config_path.exists():
        return None
    return BlacklakeConfig.load(config_path)
