# Automatic Metadata System

Blacklake's automatic metadata system makes metadata management effortless through intelligent extraction, smart templates, and LLM assistance.

## Overview

The automatic metadata system provides:

- **90% automation** from extractors and heuristics
- **Human verification** only for the 10% that needs attention
- **Repeatability** through templates and inheritance
- **Traceability** with confidence scores and provenance

## Quick Start

### One-Shot Autopilot

```bash
# Automatically process a file
blacklake meta add --auto path/to/file.pdf

# With specific extractors and policy
blacklake meta add --auto --extractors=pdf,common --policy=open-data path/to/file.pdf

# With LLM enrichment
blacklake meta add --auto --llm path/to/file.pdf

# Dry run to see what would be done
blacklake meta add --auto --dry-run path/to/file.pdf
```

### Interactive Wizard

```bash
# Open interactive TUI wizard
blacklake meta wizard path/to/file.pdf
```

### LLM Enrichment

```bash
# Get LLM suggestions
blacklake meta enrich path/to/file.pdf

# Apply suggestions automatically
blacklake meta enrich --accept path/to/file.pdf

# Use different model
blacklake meta enrich --model=ollama:llama3 path/to/file.pdf
```

## Architecture

### 1. Extractor Plugins

Built-in extractors for different file types:

#### Common Extractor
- File size, MIME type, checksums
- Path keywords and filename parsing
- Basic file classification

#### Text Extractor
- Word count, line count, character count
- Title extraction from content
- Keyword extraction using frequency analysis
- Language detection
- Date extraction from content

#### PDF Extractor
- PDF metadata (title, author, subject)
- Page count and word count
- Text extraction for keyword analysis

#### Media Extractors
- **Image**: Dimensions, format, EXIF data
- **Video**: Duration, codec, resolution, FPS
- **Audio**: Duration, bitrate, ID3 tags

#### Tabular Extractors
- **Parquet**: Schema, row count, column analysis
- **CSV**: Data types, missing values, geospatial detection

#### Geospatial Extractor
- Geometry types and feature counts
- CRS information and bounding boxes
- Attribute analysis

### 2. Smart Templates & Inheritance

#### MIME-Specific Templates
Templates are stored in `.bl/templates/` and matched by MIME type:

```json
{
  "@context": "../contexts/blacklake.context.jsonld",
  "type": ["Object", "dcterms:Dataset"],
  "dcterms:format": "application/parquet",
  "bl:fileType": "tabular"
}
```

#### BL.toml Inheritance
Directory-level defaults in `BL.toml`:

```toml
[defaults]
license = "https://creativecommons.org/licenses/by/4.0/"
rights = "© 2025 Your Organization"
creator = "urn:uuid:{{ORG_UUID}}"
publisher = "{{PROJECT_NAME}}"
keyword = ["project:blacklake", "domain:data"]

[files]
"*.pdf" = { type = ["Object", "dcterms:Text"] }
"*.csv" = { type = ["Object", "dcterms:Dataset"] }
```

#### Merge Order
1. CLI flags
2. Environment variables
3. BL.toml inheritance
4. MIME template
5. Extracted metadata

### 3. LLM-Assisted Enrichment

#### Supported Models
- **Ollama**: `ollama:llama3`, `ollama:codellama`
- **OpenAI**: `openai:gpt-4`, `openai:gpt-3.5-turbo`

#### Enrichment Process
1. Extract content sample (first 1000 characters)
2. Prepare context with file info and existing metadata
3. Generate suggestions for title, description, keywords
4. Add provenance tags

#### Example Output
```json
{
  "dcterms:title": "Quarterly Sales Report Q4 2024",
  "dcterms:description": "Comprehensive analysis of sales performance for Q4 2024",
  "dcterms:subject": ["sales", "quarterly", "2024", "performance"],
  "bl:algo": "llm/ollama:llama3@a1b2c3d4",
  "dcterms:source": "file:///path/to/report.pdf"
}
```

### 4. Progressive Wizard (TUI)

Interactive Textual-based wizard with:

- **Left Panel**: File preview and extracted facts
- **Right Panel**: Metadata editor with autocomplete
- **Bottom Panel**: SHACL validation errors
- **Keyboard Shortcuts**:
  - `Ctrl+S`: Save metadata
  - `Ctrl+R`: Refresh
  - `Ctrl+L`: LLM enrich
  - `Q`: Quit

### 5. Policy Packs

#### Open Data Policy
- Requires: title, description, creator, license, created
- Defaults: CC-BY-4.0 license, public access
- Validates: No confidential keywords, open license

#### Internal Policy
- Requires: title, creator, created, data classification
- Defaults: Restricted access, 7-year retention
- Validates: Appropriate classification level

#### Research Policy
- Requires: Detailed description (50+ chars), research keywords
- Defaults: 10-year retention, restricted access
- Validates: Research-related content

### 6. Heuristics

#### Path Tags
Extract keywords from directory structure:
```
/data/hazmat/tn/knox/2025/ → ["hazmat", "tn", "knox", "2025"]
```

#### Filename Parsing
- **Dates**: `report_2024-12-01.pdf` → `dcterms:created: "2024-12-01"`
- **Versions**: `data_v2.1.0.csv` → `dcterms:hasVersion: "2.1.0"`
- **Sensors**: `sensor_001_data.json` → `bl:sensorId: "001"`

#### Content Analysis
- **Language Detection**: English, German, French, Spanish
- **PII Sniffing**: Flag potential personal information
- **Geospatial Detection**: Identify coordinate columns

## Usage Examples

### Basic File Processing

```bash
# Process a PDF with automatic extraction
blacklake meta add --auto document.pdf

# Process with specific policy
blacklake meta add --auto --policy=open-data dataset.parquet

# Process with LLM enrichment
blacklake meta add --auto --llm report.pdf
```

### Batch Processing

```bash
# Process all files in directory
blacklake meta add --auto --recursive data/

# Process specific file types
blacklake meta add --auto --pattern="*.csv" data/

# Process with policy enforcement
blacklake meta add --auto --policy=research --recursive research/
```

### Interactive Workflow

```bash
# Open wizard for complex file
blacklake meta wizard complex_dataset.parquet

# Enrich existing metadata
blacklake meta enrich existing_file.pdf

# Validate all metadata
blacklake meta validate --all
```

### Policy Management

```bash
# Apply policy to file
blacklake meta policy apply open-data dataset.csv

# Validate against policy
blacklake meta validate --policy=open-data dataset.csv

# List available policies
blacklake meta policy list
```

## Configuration

### Environment Variables

```bash
# LLM Configuration
BL_LLM_MODEL=ollama:llama3
BL_LLM_ENDPOINT=http://localhost:11434/api/generate

# Organization Settings
BL_ORG_UUID=urn:uuid:your-org-uuid
BL_PROJECT_NAME=your-project
BL_USER_NAME=your-name
BL_USER_EMAIL=your-email@example.com

# OpenAI (if using)
OPENAI_API_KEY=your-openai-key
```

### BL.toml Configuration

```toml
[defaults]
license = "https://creativecommons.org/licenses/by/4.0/"
rights = "© 2025 Your Organization"
creator = "urn:uuid:{{ORG_UUID}}"
publisher = "{{PROJECT_NAME}}"
keyword = ["project:{{PROJECT_NAME}}", "domain:data"]

# File-specific overrides
[files]
"*.pdf" = { type = ["Object", "dcterms:Text"] }
"*.csv" = { type = ["Object", "dcterms:Dataset"] }
"*.parquet" = { type = ["Object", "dcterms:Dataset"] }
```

### Custom Templates

Create templates in `.bl/templates/`:

```bash
# Create template for specific MIME type
blacklake meta template create "application/vnd.ms-excel" excel_template.jsonld

# List available templates
blacklake meta template list
```

## Advanced Features

### Custom Extractors

Create custom extractors by implementing the `Extractor` interface:

```python
from blacklake.metadata.extractors import Extractor, ExtractionResult

class CustomExtractor(Extractor):
    handles = (".custom", "application/custom")
    name = "custom"

    def _sniff_confidence(self, path: Path) -> float:
        # Return confidence score
        return 1.0

    def extract(self, path: Path) -> ExtractionResult:
        # Extract metadata
        return ExtractionResult(...)
```

### Plugin System

Register custom extractors via entry points:

```python
# setup.py
entry_points={
    'blacklake.extractors': [
        'custom = mypackage.extractors:CustomExtractor',
    ],
}
```

### Watch Mode

```bash
# Watch directory for changes
blacklake meta watch data/

# Watch with specific policy
blacklake meta watch --policy=open-data data/
```

### API Integration

```python
from blacklake.metadata import AutoMetadataProcessor

processor = AutoMetadataProcessor(repo_path)
result = processor.process_file(file_path, policy="open-data")
```

## Troubleshooting

### Common Issues

#### Extractors Not Working
```bash
# Check available extractors
blacklake meta extractors

# Test specific extractor
blacklake meta add --auto --extractors=common path/to/file
```

#### LLM Enrichment Failing
```bash
# Check Ollama is running
curl http://localhost:11434/api/tags

# Test with different model
blacklake meta enrich --model=ollama:codellama path/to/file
```

#### Policy Validation Errors
```bash
# Check policy requirements
blacklake meta policy requirements open-data

# Validate specific file
blacklake meta validate --policy=open-data path/to/file
```

### Debug Mode

```bash
# Enable debug logging
export BL_DEBUG=1
blacklake meta add --auto path/to/file
```

## Best Practices

### 1. Template Design
- Keep templates minimal
- Use inheritance for common fields
- Include confidence scores

### 2. Policy Configuration
- Start with built-in policies
- Customize for your organization
- Test policies before applying

### 3. LLM Usage
- Use for complex content analysis
- Review suggestions before accepting
- Store provenance information

### 4. Batch Processing
- Use dry-run for large batches
- Process by file type
- Monitor confidence scores

### 5. Validation
- Validate before committing
- Use policy enforcement
- Regular validation checks

## Next Steps

- **[Metadata Model](model.md)** - Understanding the metadata schema
- **[Automatic metadata](automatic.md)** - Extractors and policy packs (this guide)
- **[Metadata model](model.md)** - Policy-related fields
- **[API Reference](../server/api.md)** - Programmatic access
