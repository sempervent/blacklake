# Installation

## Prerequisites

- Python 3.12 or higher
- pip or uv package manager

## Using pip

```bash
pip install blacklake
```

## Using uv (recommended)

```bash
uv pip install blacklake
```

## Optional Dependencies

### Server Mode

For the FastAPI server with PostgreSQL support:

```bash
pip install "blacklake[server]"
```

### Development

For development dependencies (testing, linting, type checking):

```bash
pip install "blacklake[dev]"
```

### Documentation

For building documentation:

```bash
pip install "blacklake[docs]"
```

### All Dependencies

To install everything:

```bash
pip install "blacklake[server,dev,docs]"
```

## From Source

```bash
git clone https://github.com/sempervent/blacklake.git
cd blacklake
pip install -e ".[dev]"
```

## Verification

Verify the installation:

```bash
blacklake --version
```

## Next Steps

Continue to [Restore a dataset version](../tutorials/restore-dataset-version.md). Read [CLI notes](../quickstart.md) before copying `add` / `commit` / `push` / `index` / `search`.
