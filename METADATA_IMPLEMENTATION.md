# Blacklake Metadata Implementation

## Overview

This document describes the comprehensive metadata system implemented for Blacklake, transforming it from a simple object store into a **semantic, linked data platform** using JSON-LD, Dublin Core, FOAF, and OWL standards.

## Architecture

### 1. Namespaces and Standards

- **Dublin Core Terms**: `http://purl.org/dc/terms/` for core metadata properties
- **FOAF**: `http://xmlns.com/foaf/0.1/` for people and organizations
- **OWL**: `http://www.w3.org/2002/07/owl#` for ontology definitions
- **Blacklake**: `https://sempervent.github.io/blacklake/ns#` for project-specific terms

### 2. Directory Structure

```
.bl/
├── contexts/
│   └── blacklake.context.jsonld    # JSON-LD context with all namespaces
├── ontologies/
│   ├── blacklake.owl.ttl           # OWL ontology definitions
│   └── object.shape.ttl           # SHACL validation shapes
├── agents/
│   └── people.jsonld              # FOAF Person/Organization data
├── objects/
│   └── <sha256>.jsonld            # Object metadata files
├── commits/
│   └── <commit-id>.jsonld         # Commit metadata files
└── hooks/                         # Git-style hooks for automation
```

## Implementation Components

### 1. JSON-LD Context (`.bl/contexts/blacklake.context.jsonld`)

Defines all namespace mappings and property definitions for consistent JSON-LD processing:

```json
{
  "@context": {
    "dcterms": "http://purl.org/dc/terms/",
    "foaf": "http://xmlns.com/foaf/0.1/",
    "owl": "http://www.w3.org/2002/07/owl#",
    "bl": "https://sempervent.github.io/blacklake/ns#",
    "title": "dcterms:title",
    "creator": "dcterms:creator",
    "checksum": "bl:checksum",
    "Object": "bl:Object",
    "Commit": "bl:Commit"
  }
}
```

### 2. OWL Ontology (`.bl/ontologies/blacklake.owl.ttl`)

Defines the semantic model for Blacklake objects:

```turtle
bl:Object a owl:Class ;
  rdfs:subClassOf dct:Dataset ;
  rdfs:label "Blacklake Object" .

bl:checksum a owl:DatatypeProperty ;
  rdfs:domain bl:Object ;
  rdfs:range rdfs:Literal .
```

### 3. SHACL Validation (`.bl/ontologies/object.shape.ttl`)

Provides data validation rules for metadata:

```turtle
bl:ObjectShape a sh:NodeShape ;
  sh:targetClass bl:Object ;
  sh:property [
    sh:path dct:title ;
    sh:minCount 1 ;
    sh:datatype xsd:string
  ] .
```

### 4. Metadata Manager (`src/blacklake/metadata.py`)

Core class providing:
- JSON-LD processing (compact/expand)
- SHACL validation
- Object and commit metadata creation
- Agent management (FOAF Person/Organization)
- Metadata export in multiple formats (TTL, N-Quads, JSON-LD)

### 5. CLI Commands

New metadata management commands:

```bash
# Initialize metadata system
blacklake meta init

# Add metadata to an object
blacklake meta add <path> --title "Title" --description "Description" --creator "Name" --email "email@example.com"

# Validate metadata
blacklake meta validate --all
blacklake meta validate <file.jsonld>

# Export metadata
blacklake meta export --format ttl

# Manage agents
blacklake meta agent person "John Doe" --email "john@example.com"
blacklake meta agent org "Example Corp" --homepage "https://example.com"
```

### 6. FastAPI Endpoints

Content-negotiated metadata API:

```python
# Create object metadata with JSON-LD validation
POST /metadata/objects
Content-Type: application/ld+json

# Get object metadata as compacted JSON-LD
GET /metadata/objects/{object_id}

# Manage agents (Person/Organization)
POST /metadata/agents
GET /metadata/agents

# Export all metadata
GET /metadata/export?format=ttl
```

### 7. Database Schema

PostgreSQL tables with JSONB support:

```sql
-- Object metadata
CREATE TABLE bl_objects (
  id TEXT PRIMARY KEY,                -- bl:obj:sha256:...
  sha256 TEXT NOT NULL,
  mime TEXT,
  size BIGINT,
  title TEXT,
  description TEXT,
  creator_urn TEXT,
  created TIMESTAMPTZ,
  jsonld JSONB NOT NULL
);
CREATE INDEX bl_objects_jsonld_gin ON bl_objects USING gin (jsonld);

-- Commit metadata
CREATE TABLE bl_commits (
  id TEXT PRIMARY KEY,
  title TEXT,
  created TIMESTAMPTZ,
  creator_urn TEXT,
  jsonld JSONB NOT NULL
);

-- FOAF agents
CREATE TABLE bl_agents (
  id TEXT PRIMARY KEY,
  type TEXT NOT NULL,                -- Person/Organization
  name TEXT NOT NULL,
  email TEXT,
  homepage TEXT,
  jsonld JSONB NOT NULL,
  created TIMESTAMPTZ NOT NULL
);
```

### 8. Solr Integration

Extended schema with Dublin Core fields:

```json
{
  "name": "title_t",
  "type": "text_general",
  "indexed": true,
  "stored": true
},
{
  "name": "creator_s",
  "type": "string",
  "indexed": true,
  "stored": true
},
{
  "name": "keyword_ss",
  "type": "string",
  "indexed": true,
  "stored": true,
  "multiValued": true
}
```

## Usage Examples

### 1. Object Metadata Creation

```python
from blacklake.metadata import MetadataManager
from blacklake.objects import BlobObject, Author

# Create metadata manager
metadata_manager = MetadataManager(repo_path)

# Create object metadata
blob = BlobObject.from_content(b"Hello, World!")
author = Author(name="John Doe", email="john@example.com")

metadata = metadata_manager.create_object_metadata(
    blob=blob,
    title="Hello World Document",
    description="A simple greeting document",
    creator=author,
    keywords=["greeting", "hello", "world"],
    rights="CC BY 4.0",
    license_url="https://creativecommons.org/licenses/by/4.0/"
)

# Save metadata
metadata_manager.save_object_metadata(blob.sha256, metadata)
```

### 2. JSON-LD Processing

```python
# Compact metadata using context
compacted = metadata_manager.compact_metadata(metadata)

# Expand metadata to full RDF
expanded = metadata_manager.expand_metadata(metadata)

# Validate using SHACL
conforms, message = metadata_manager.validate_metadata(metadata, "object")
```

### 3. Agent Management

```python
# Add a person
metadata_manager.add_agent(
    "Person",
    "Jane Smith",
    "jane@example.com",
    "https://example.com"
)

# Add an organization
metadata_manager.add_agent(
    "Organization",
    "Example Corp",
    homepage="https://example.com"
)

# List all agents
agents = metadata_manager.list_agents()
```

### 4. Metadata Export

```python
# Export in Turtle format
ttl_data = metadata_manager.export_metadata("ttl")

# Export in N-Quads format
nquads_data = metadata_manager.export_metadata("nquads")

# Export in JSON-LD format
jsonld_data = metadata_manager.export_metadata("jsonld")
```

## Benefits

### 1. Semantic Interoperability
- **Linked Data**: Objects are connected through semantic relationships
- **Standard Vocabularies**: Uses established Dublin Core and FOAF vocabularies
- **JSON-LD**: Web-friendly format for metadata exchange

### 2. Data Validation
- **SHACL Shapes**: Ensures metadata quality and consistency
- **Type Safety**: OWL ontologies provide semantic type checking
- **Automated Validation**: CLI and API endpoints validate metadata

### 3. Rich Search and Discovery
- **Dublin Core Fields**: Standard metadata for search and discovery
- **Full-Text Search**: Solr integration with semantic fields
- **Faceted Search**: Multi-dimensional search capabilities

### 4. Provenance and Attribution
- **Creator Tracking**: FOAF Person/Organization support
- **Rights Management**: License and rights statement support
- **Audit Trail**: Complete metadata history

### 5. Export and Integration
- **Multiple Formats**: TTL, N-Quads, JSON-LD export
- **RDF Compliance**: Full RDF/OWL semantic web compliance
- **API Integration**: RESTful endpoints for metadata management

## Testing

Comprehensive test suite covering:
- Metadata manager initialization
- Object metadata creation and validation
- JSON-LD processing (compact/expand)
- Agent management
- Metadata export in multiple formats
- SHACL validation

All tests pass with 66% coverage of the metadata module.

## Future Enhancements

1. **DCAT Integration**: Data Catalog Vocabulary for dataset discovery
2. **Schema.org Support**: Enhanced web search optimization
3. **Automated Metadata Extraction**: AI-powered metadata generation
4. **Visualization**: Graph visualization of object relationships
5. **Advanced Validation**: Custom SHACL shapes for domain-specific validation

## Conclusion

The metadata implementation transforms Blacklake into a **semantic, linked data platform** that:

- **Preserves** the simplicity of git-like object storage
- **Adds** rich semantic metadata using web standards
- **Enables** sophisticated search and discovery
- **Provides** data validation and quality assurance
- **Supports** provenance tracking and rights management
- **Integrates** with the broader semantic web ecosystem

This implementation positions Blacklake as a modern, standards-compliant data management platform suitable for research, enterprise, and archival use cases.
