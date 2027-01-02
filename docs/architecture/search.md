# Search Architecture

The search layer integrates Apache Solr for powerful full-text search capabilities.

**0.1.0 CLI limit:** `blacklake search` prints that search is not yet implemented, and `blacklake index` does not index into Solr. Catalog search needs a running Solr stack and the HTTP API or Python helpers, not the unfinished CLI. The verified dataset path is [Restore a dataset version](../tutorials/restore-dataset-version.md). See [Solr](../search/solr.md).

## Overview

Blacklake uses Solr to index and search data stored in object storage:

- Full-text search across documents
- Faceted search
- Query syntax
- Highlighting
- Suggestions

## Architecture

```
User Query
    ↓
Blacklake CLI/API
    ↓
Solr Index
    ↓
Search Results
    ↓
S3 Object Retrieval
```

## Indexing

### Index a Document

```python
from blacklake.solr import SolrIndex
from blacklake.config import SolrConfig

config = SolrConfig(
    url="http://localhost:8983/solr",
    collection="blacklake"
)

solr = SolrIndex(config)

doc = {
    "id": "doc1",
    "title": "My Document",
    "content": "Document content...",
    "author": "John Doe",
    "created_at": "2024-01-01T00:00:00Z"
}

solr.index_document(doc)
```

### Bulk Indexing

```python
docs = [
    {"id": "doc1", "title": "Doc 1", "content": "..."},
    {"id": "doc2", "title": "Doc 2", "content": "..."},
]

solr.index_documents(docs)
```

## Searching

### Basic Search

```python
results = solr.search("query terms")
print(f"Found {results['hits']} documents")

for doc in results['docs']:
    print(doc['title'])
```

### Advanced Search

```python
# Search with filters
results = solr.search(
    "content:data",
    fq="author:John",  # Filter query
    rows=20,
    start=0,
    sort="created_at desc"
)

# Faceted search
results = solr.search(
    "*:*",
    facet="true",
    facet_field="author"
)
```

## Query Syntax

Solr supports powerful query syntax:

### Field Queries

```
title:blacklake
author:"John Doe"
content:(data storage)
```

### Boolean Operators

```
title:blacklake AND author:John
title:blacklake OR title:git
title:blacklake NOT author:Jane
```

### Wildcards

```
titl*
?itle
data*
```

### Range Queries

```
created_at:[2024-01-01T00:00:00Z TO 2024-12-31T23:59:59Z]
size:[1000 TO 10000]
```

### Proximity Searches

```
"data storage"~10  # Within 10 words
```

### Boost Terms

```
title:blacklake^2 content:blacklake
```

## Schema Configuration

Define fields in Solr schema:

```xml
<schema name="blacklake" version="1.6">
  <field name="id" type="string" indexed="true" stored="true" required="true" />
  <field name="title" type="text_general" indexed="true" stored="true" />
  <field name="content" type="text_general" indexed="true" stored="true" />
  <field name="author" type="string" indexed="true" stored="true" />
  <field name="created_at" type="date" indexed="true" stored="true" />
  <field name="s3_key" type="string" indexed="true" stored="true" />
  <field name="_text_" type="text_general" indexed="true" stored="false" multiValued="true"/>
</schema>
```

## Performance Optimization

### Commit Strategy

Control when documents are made searchable:

```python
# Auto-commit (default)
solr = SolrIndex(config)

# Manual commit
from pysolr import Solr
solr = Solr(f"{config.url}/{config.collection}", always_commit=False)
solr.add([doc1, doc2])
solr.commit()
```

### Caching

Solr uses multiple caches:

- **Document cache**: Recently accessed documents
- **Query result cache**: Recently executed queries
- **Filter cache**: Common filter queries

### Sharding

Distribute index across multiple servers:

```
Collection: blacklake
├── Shard 1 (Server 1)
├── Shard 2 (Server 2)
└── Shard 3 (Server 3)
```

## Integration with S3

### Workflow

1. **Upload to S3**: Store data in object storage
2. **Extract metadata**: Parse file and extract searchable content
3. **Index in Solr**: Add document with S3 key reference
4. **Search**: Query Solr for documents
5. **Retrieve**: Download from S3 using stored key

### Example

```python
# Upload and index
s3_key = store.upload_file(file_path, key)
solr_doc = {
    "id": compute_sha(file_path),
    "filename": file_path.name,
    "content": extract_text(file_path),
    "s3_key": s3_key,
    "size": file_path.stat().st_size,
}
solr.index_document(solr_doc)

# Search and retrieve
results = solr.search("query")
for doc in results['docs']:
    store.download_file(doc['s3_key'], local_path)
```

## Use Cases

### Document Search

Search through documents by content:

```python
results = solr.search("contract agreement 2024")
```

### Log Analysis

Search through log files:

```python
results = solr.search("ERROR", fq="log_level:ERROR")
```

### Data Discovery

Find datasets by metadata:

```python
results = solr.search(
    "*:*",
    fq="file_type:csv AND size:[1000000 TO *]"
)
```

## Monitoring

Monitor Solr performance:

```bash
# Check Solr status
curl http://localhost:8983/solr/admin/ping

# Get collection stats
curl http://localhost:8983/solr/blacklake/admin/stats

# View query performance
curl http://localhost:8983/solr/blacklake/admin/mbeans?cat=QUERY&stats=true
```

## Troubleshooting

### Slow Queries

1. Check query analysis: `/admin/query`
2. Optimize index: `solr.optimize()`
3. Add more RAM to Solr
4. Enable query caching

### Index Size

1. Check index size: `du -sh /var/solr/data/blacklake`
2. Remove old documents
3. Optimize storage with compression

### Connection Issues

1. Verify Solr is running: `curl http://localhost:8983/solr/`
2. Check network connectivity
3. Verify collection exists: `/admin/collections?action=LIST`
