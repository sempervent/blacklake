# Installation

Install **Python Blacklake** from a source clone. After the CLI starts, use [Restore a dataset version](../tutorials/restore-dataset-version.md) as the verified first path.

## Prerequisites

- Python 3.12 or higher
- Git
- pip or uv

## Unpublished PyPI package

The `blacklake` distribution is not published on PyPI. `https://pypi.org/pypi/blacklake/json` returns HTTP 404, `pip install blacklake` finds no matching distribution, and GitHub Releases are empty.

Registry commands such as `pip install blacklake`, `uv pip install blacklake`, and `pip install "blacklake[server]"` do **not** install this project.

## From source (working 0.1.0 CLI)

`blacklake.cli` imports metadata code that currently requires `watchdog`. That dependency is declared only in the `[metadata]` extra.

`pip install -e ".[dev]"` does **not** expose a working CLI. After that install, `blacklake --version` fails with `ModuleNotFoundError: No module named 'watchdog'`.

```bash
git clone https://github.com/sempervent/blacklake.git
cd blacklake
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[metadata]"
```

## Verification

```bash
blacklake --version
```

Expected output after the `[metadata]` source install:

```
blacklake, version 0.1.0
```

## Init after install

`blacklake init` requires `--s3-endpoint` and `--s3-bucket`. Bare `blacklake init` and environment-variable-only init fail. Use the disposable flags in [Restore a dataset version](../tutorials/restore-dataset-version.md).

## Docker image

`docker pull sempervent/blacklake:latest` targets an unpublished Docker Hub repository (`https://hub.docker.com/v2/repositories/sempervent/blacklake/` returns HTTP 404). See [Installation](../installation.md) for the source path.

## Next Steps

Continue to [Restore a dataset version](../tutorials/restore-dataset-version.md). Read [CLI notes](../quickstart.md) before copying `add` / `commit` / `push` / `index` / `search`.
