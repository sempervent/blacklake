# Solr Integration

Apache Solr search integration for Blacklake.

**Python Blacklake** 0.1.0 CLI `search` and `index` are stubs. The verified first path for dataset bytes is [Restore a dataset version](../tutorials/restore-dataset-version.md), which does not require Solr.

## 0.1.0 CLI limits (read before copying commands)

- `blacklake search QUERY` prints `Search functionality not yet implemented`.
- `blacklake index PATH` prints success-like text and does **not** index into Solr.
- 0.1.0 search/index commands accept only those arguments. Flags such as `--creator`, `--force`, `--recursive`, `--clear`, and `--all` are not part of the 0.1.0 CLI.

Do not copy CLI search or index examples as a working catalog tutorial. See [CLI notes](../quickstart.md) and [FAQ](../community/faq.md).

When the optional server and Solr stack are running, query Solr or the HTTP API. See [Docker Compose](../ops/docker-compose.md) and [Server API](../server/api.md).

## Overview

The repository includes Solr schema notes and a Python `SolrIndex` helper for a running Solr collection. Those pieces are separate from the unfinished CLI `search` / `index` commands.

## Schema Fields

### Core Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique object identifier |
| `title_t` | text_general | Object title |
| `description_t` | text_general | Object description |
| `creator_s` | string | Creator name |
| `rights_s` | string | Rights statement |
| `license_s` | string | License URL |
| `keyword_ss` | string | Keywords (multi-valued) |
| `created_dt` | date | Creation date |
| `mime_s` | string | MIME type |
| `size_l` | long | Object size in bytes |

## CLI search and index (0.1.0 stubs)

These commands exist. They are not a working search tutorial in 0.1.0:

```bash
# Prints that search is not yet implemented
blacklake search "sales data"

# Prints success-like text. Does not index into Solr.
blacklake index data.csv
```

## Python Solr helper

`blacklake.solr.SolrIndex` talks to Solr through `pysolr` when the server extra is installed. It expects a `SolrConfig` with `url` and `collection`.

```python
from blacklake.config import SolrConfig
from blacklake.solr import SolrIndex

index = SolrIndex(SolrConfig(url="http://localhost:8983/solr", collection="blacklake"))
index.search("sales data")
```

This helper is independent of the 0.1.0 CLI stub. A running Solr collection is still required.

## Configuration

### Solr Configuration

```yaml
# .bl/config.yaml
solr:
  url: "http://localhost:8983/solr"
  collection: "blacklake"
```

### Schema Configuration

```xml
<!-- solr/schema.xml -->
<field name="id" type="string" indexed="true" stored="true"/>
<field name="title_t" type="text_general" indexed="true" stored="true"/>
<field name="description_t" type="text_general" indexed="true" stored="true"/>
<field name="creator_s" type="string" indexed="true" stored="true"/>
<field name="keyword_ss" type="string" indexed="true" stored="true" multiValued="true"/>
<field name="created_dt" type="date" indexed="true" stored="true"/>
<field name="mime_s" type="string" indexed="true" stored="true"/>
<field name="size_l" type="long" indexed="true" stored="true"/>
```

## Troubleshooting

**CLI search prints that search is not yet implemented**

That is the 0.1.0 CLI behavior. Check Solr with:

```bash
curl -q http://localhost:8983/solr/blacklake/admin/ping
```

**Need byte-level restore, not catalog search**

Follow [Restore a dataset version](../tutorials/restore-dataset-version.md).

## Next Steps

- **[Restore a dataset version](../tutorials/restore-dataset-version.md)** - Verified first path
- **[CLI notes](../quickstart.md)** - 0.1.0 CLI limits
- **[Server API](../server/api.md)** - REST API documentation
- **[FAQ](../community/faq.md)** - Search in 0.1.0
- **[CLI Reference](../cli/index.md)** - Command documentation
