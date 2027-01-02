# Changelog

All notable changes to Blacklake will be documented in this file.

## [Unreleased]

### Added
- Comprehensive documentation site with MkDocs
- Metadata system with JSON-LD, Dublin Core, FOAF, and OWL
- SHACL validation for metadata quality
- CLI commands for metadata management
- FastAPI server with OpenAPI documentation
- Docker Compose setup for local development
- GitHub Actions CI/CD workflows

### Changed
- Updated README with new features and documentation links
- Improved project structure and organization

### Fixed
- Resolved pre-commit configuration issues
- Fixed typing issues in server models
- Updated dependencies and requirements
- Documented that the PyPI package and Docker Hub image are unpublished
- Documented the source install extra currently required for the CLI (`watchdog` in `[metadata]`)
- Documented that `blacklake init` requires `--s3-endpoint` and `--s3-bucket`

## [0.1.0] - 2024-01-15

### Added
- Initial release of Blacklake
- Git-like CLI interface
- S3-compatible object storage
- PostgreSQL database integration
- Solr search integration
- Basic metadata support
- Docker support

### Features
- Repository initialization and management
- Object storage with content addressing
- Local branch and ref commands
- REST API server
- Configuration management

### 0.1.0 CLI limits
- `add` / `commit` print success and do not persist a dataset revision
- `push` / `pull` / `index` / `search` are stubs
- There is no `merge` or `clone` command

Verified first path: [Restore a dataset version](tutorials/restore-dataset-version.md).

## Next Steps

- **[Contributing](community/contributing.md)** - How to contribute
- **[Roadmap](community/roadmap.md)** - Future development plans
- **[FAQ](community/faq.md)** - Frequently asked questions
