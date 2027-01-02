# Installation

Install **Python Blacklake** from a source clone. The verified first path after a working CLI is [Restore a dataset version](tutorials/restore-dataset-version.md).

**Related project:** [Blacklake (Rust) / s3-rust-data-portal](https://sempervent.github.io/s3-rust-data-portal/) uses a different toolchain. This page covers **Python Blacklake** only.

## Requirements

- **Python**: 3.12 or higher
- **Git**
- **Package manager**: pip or [uv](https://docs.astral.sh/uv/)
- **Platform**: Linux, macOS, Windows

## Unpublished packages and images

!!! warning "PyPI package is unpublished"
    The distribution name `blacklake` is not published on PyPI. `https://pypi.org/pypi/blacklake/json` returns HTTP 404, and `pip install blacklake` fails with `No matching distribution found for blacklake`. GitHub Releases for this repository are empty. Commands such as `pip install blacklake`, `pip install "blacklake[server]"`, `uv add blacklake`, and `uv pip install blacklake` do **not** install this project.

!!! warning "Docker Hub image is unpublished"
    `https://hub.docker.com/v2/repositories/sempervent/blacklake/` returns HTTP 404. `docker pull sempervent/blacklake:latest` does not retrieve an image. Use a source install for the CLI. Local Compose files in the repository start supporting services; they are not a substitute for a published application image.

## Working 0.1.0 install (from source)

The CLI entry point imports metadata code that currently requires `watchdog`. That package is declared only in the `[metadata]` extra. Core dependencies and the `[dev]` extra omit it.

A clone followed by `pip install -e ".[dev]"` can succeed and still leave `blacklake --version` failing with `ModuleNotFoundError: No module named 'watchdog'`. Include `[metadata]` so the CLI can start.

```bash
git clone https://github.com/sempervent/blacklake.git
cd blacklake
python3.12 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[metadata]"
blacklake --version
```

Expected output:

```
blacklake, version 0.1.0
```

The same extra works with uv after the clone:

```bash
uv pip install -e ".[metadata]"
```

For development tools plus a working CLI:

```bash
pip install -e ".[dev,metadata]"
```

For the optional FastAPI/Solr extras plus a working CLI, install from the same clone:

```bash
pip install -e ".[server,metadata]"
```

Do not run `uv add blacklake` or `pip install blacklake` expecting a registry package. Those commands look up an unpublished distribution.

## Init flags after install

`blacklake init` requires `--s3-endpoint` and `--s3-bucket`. Bare `blacklake init` prints `Error: S3 endpoint and bucket are required` and does not create `.bl/`. Setting only `S3_ENDPOINT` / `S3_BUCKET` environment variables does not satisfy init.

Disposable local flags used by the restore walkthrough:

```bash
blacklake init \
  --s3-endpoint http://127.0.0.1:9 \
  --s3-bucket disposable-restore \
  --s3-access-key local \
  --s3-secret-key local
```

Then continue with [Restore a dataset version](tutorials/restore-dataset-version.md). Read [CLI notes](quickstart.md) before copying `add` / `commit` / `push` / `index` / `search`.

## Optional extras in `pyproject.toml`

These extras exist in the source tree. They are installable from the clone, not from PyPI:

| Extra | Role in 0.1.0 |
|-------|----------------|
| `metadata` | Includes `watchdog`, currently required for `blacklake --version` |
| `dev` | Tests, lint, and type checking. Does **not** include `watchdog` |
| `server` | FastAPI, PostgreSQL, and Solr client libraries |
| `docs` | MkDocs and documentation generators |

## Platform notes

Install Python 3.12+, Git, and a virtual environment first. Then use the source-install commands above.

### Linux

```bash
sudo apt-get update
sudo apt-get install python3.12 python3.12-venv git
```

### macOS

```bash
brew install python@3.12 uv
```

### Windows

```powershell
winget install Python.Python.3.12
winget install Git.Git
```

## Docker and Compose

Clone the repository if you need the local Compose files:

```bash
git clone https://github.com/sempervent/blacklake.git
cd blacklake
docker compose up -d
```

That path uses images declared in `docker-compose.yml` (PostgreSQL, MinIO, Solr, and related services). It does not pull `sempervent/blacklake:latest`.

`docker pull sempervent/blacklake:latest` fails because that image is unpublished.

## Verification

After the source install with `[metadata]`:

```bash
blacklake --version
# blacklake, version 0.1.0

blacklake --help
blacklake meta --help
```

0.1.0 has no `blacklake server` subcommand. Start the optional API with `uvicorn blacklake.server.app:app` after installing the `server` extra from the clone. See [Server overview](server/overview.md).

## Next Steps

- **[Restore a dataset version](tutorials/restore-dataset-version.md)** — verified first path
- **[CLI notes](quickstart.md)** — 0.1.0 command limits
- **[Configuration](configuration.md)** — S3 flags required by `init`
- **[CLI Reference](cli/index.md)** — command flags
