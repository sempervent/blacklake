# Blacklake Implementation TODO

## Current Status Assessment

✅ **Completed (PR #1)**:
- Basic CLI with git-like commands (init, add, commit, push, pull, status, log, search, index)
- FastAPI server with Postgres + Alembic
- Solr integration setup
- Docker Compose with MinIO, Postgres, Solr, API
- mkdocs + GitHub Pages
- CI with ruff/mypy/pytest
- PyPI publishing setup
- Basic .bl metadata structure

## Implementation Plan

### 1. Hardening & Structure
- [ ] **Verify uv-based packaging**: Check entry_points for CLI, extras: server
- [ ] **Add pre-commit**: ruff, black, mypy with type coverage target (≥90%)
- [ ] **Pin minimal Python version**: Ensure uv lock reproducibility
- [ ] **Add uv.lock**: Create lock file for reproducible builds

### 2. .bl Spec & DAG Implementation
- [ ] **Formalize content-addressable layout**: `.bl/{HEAD,refs/,objects/,index/,config.yml,hooks/}`
- [ ] **Implement blob/chunk store**: SHA-256 based object storage
- [ ] **Implement manifest (tree) format**: Git-like tree objects
- [ ] **Write DESIGN.md**: Commit DAG, refs, remote semantics, object-lock/immutability
- [ ] **Implement object store primitives**: Blob, Tree, Commit objects
- [ ] **Add refs management**: Branch and tag references
- [ ] **Implement HEAD tracking**: Current branch/commit tracking

### 3. CLI Flesh-out
- [ ] **Expand CLI commands**:
  - [ ] `init`: Create .bl directory structure
  - [ ] `add`: Stage files for commit
  - [ ] `rm`: Remove files from staging
  - [ ] `commit`: Create commit with staged changes
  - [ ] `status`: Show working tree status
  - [ ] `log`: Show commit history
  - [ ] `diff`: Show changes between commits
  - [ ] `branch`: List/create/delete branches
  - [ ] `checkout`: Switch branches/commits
  - [ ] `tag`: Create/list tags
  - [ ] `remote add/set-url`: Manage remotes
  - [ ] `push/pull`: Sync with remote object store
- [ ] **Add progress bars**: TTY-safe logging with rich-style tables
- [ ] **Config precedence**: CLI flags > env > .bl/config.yml

### 4. Remotes & Object Store
- [ ] **Vendor-agnostic S3**: boto3 with env- & profile-based auth
- [ ] **SSE-KMS support**: Optional encryption
- [ ] **Push/pull optimization**: Only missing objects (hash inventory)
- [ ] **Concurrency control**: Retries, backoff, rate limiting
- [ ] **Resumable multipart**: Large file uploads

### 5. Server API Enhancement
- [ ] **FastAPI endpoints**: /repos, /objects, /commits, /refs, /search
- [ ] **Postgres schema expansion**:
  - [ ] objects, trees, commits, refs, remotes, acl, events tables
  - [ ] Alembic migrations for all tables
- [ ] **Startup migration runner**: Auto-run migrations on startup
- [ ] **JWT auth scaffolding**: Authentication system
- [ ] **API documentation**: OpenAPI schema generation

### 6. Search (Solr) Integration
- [ ] **Define Solr schema**: path, size, mime, checksum, tags, commit_id, branch, metadata (kv), text
- [ ] **CLI index hooks**: Auto-index on commit
- [ ] **Server-side /search**: Passthrough to Solr
- [ ] **Compose init**: Create core, schema upload, healthchecks
- [ ] **SOLR_SCHEMA.json**: Complete schema definition

### 7. E2E & CI Enhancement
- [ ] **Pytest E2E**: Spin docker-compose (MinIO, Postgres, Solr, API)
- [ ] **CLI→server→store roundtrip**: End-to-end testing
- [ ] **Fixtures**: MinIO buckets, Solr core, sample datasets
- [ ] **GitHub Actions**: Matrix (py versions), cache uv, run e2e with services
- [ ] **Build docs**: Automated documentation building
- [ ] **Publish on tag**: Automated PyPI publishing

### 8. Documentation (mkdocs)
- [ ] **Pages structure**:
  - [ ] Quickstart guide
  - [ ] .bl spec documentation
  - [ ] CLI reference (autogen from help)
  - [ ] API documentation (OpenAPI)
  - [ ] Architecture overview
  - [ ] Operations (backup/restore)
  - [ ] Security considerations
- [ ] **Autogen CLI help**: Extract from Click commands
- [ ] **Embed OpenAPI**: Include API docs
- [ ] **Diagrams**: DAG and data flow visualization

## Implementation Order

1. **Hardening & Structure** (pre-commit, uv lock, type coverage)
2. **.bl Spec Implementation** (object store, DAG, refs)
3. **CLI Enhancement** (all commands, progress bars, config)
4. **Server Schema & API** (migrations, endpoints, auth)
5. **Solr Integration** (schema, indexing, search)
6. **E2E Testing** (docker-compose, fixtures, CI)
7. **Documentation** (mkdocs, diagrams, guides)

## Success Criteria

- [ ] Working CLI & server with comprehensive tests
- [ ] Type coverage ≥90% with mypy clean
- [ ] CI green with all tests passing
- [ ] Documentation complete and deployed
- [ ] E2E tests covering full workflow
- [ ] Pre-commit hooks enforcing quality
- [ ] Reproducible builds with uv lock

## Files to Create/Modify

### New Files:
- `DESIGN.md` - Architecture and .bl spec
- `SOLR_SCHEMA.json` - Solr schema definition
- `.pre-commit-config.yaml` - Pre-commit hooks
- `uv.lock` - Dependency lock file
- `alembic/versions/` - Database migrations
- `tests/e2e/` - End-to-end test suite

### Modified Files:
- `src/blacklake/cli.py` - Complete CLI implementation
- `src/blacklake/server/` - Enhanced API and models
- `src/blacklake/storage.py` - Object store implementation
- `pyproject.toml` - Dependencies and tooling
- `docker-compose.yml` - Enhanced services
- `docs/` - Complete documentation
- `.github/workflows/` - Enhanced CI/CD

## Notes

- Maintain backward compatibility with existing commands
- Use strict type hints throughout
- Keep vendor-neutral language in documentation
- Ensure all optional dependencies are properly handled
- Focus on incremental delivery with passing CI
