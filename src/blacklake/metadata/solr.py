"""Solr-backed suggestions and auto-indexing for metadata."""

from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
import json
import requests
from datetime import datetime

from .extractors import registry


class SolrSuggestions:
    """Solr-backed suggestions for metadata enrichment."""
    
    def __init__(self, solr_url: str = "http://localhost:8983/solr/blacklake"):
        self.solr_url = solr_url
        self.suggest_url = f"{solr_url}/suggest"
        self.search_url = f"{solr_url}/select"
    
    def get_suggestions(self, query: str, field: str = "keyword", limit: int = 10) -> List[Dict[str, Any]]:
        """Get suggestions from Solr."""
        try:
            # Use Solr suggest component
            params = {
                "q": query,
                "suggest": "true",
                "suggest.dictionary": "keywordSuggester",
                "suggest.count": limit,
                "wt": "json"
            }
            
            response = requests.get(self.suggest_url, params=params, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            suggestions = []
            
            if "suggest" in data and "keywordSuggester" in data["suggest"]:
                for term, suggestions_data in data["suggest"]["keywordSuggester"].items():
                    if "suggestions" in suggestions_data:
                        for suggestion in suggestions_data["suggestions"]:
                            suggestions.append({
                                "term": suggestion.get("term", ""),
                                "weight": suggestion.get("weight", 0),
                                "payload": suggestion.get("payload", ""),
                            })
            
            return suggestions
            
        except Exception as e:
            print(f"Warning: Solr suggestions failed: {e}")
            return []
    
    def get_similar_metadata(self, metadata: Dict[str, Any], limit: int = 5) -> List[Dict[str, Any]]:
        """Find similar metadata using Solr MoreLikeThis."""
        try:
            # Build query from metadata
            query_parts = []
            
            if "dcterms:subject" in metadata:
                subjects = metadata["dcterms:subject"]
                if isinstance(subjects, list):
                    query_parts.extend([f"keyword:{subject}" for subject in subjects])
                else:
                    query_parts.append(f"keyword:{subjects}")
            
            if "dcterms:title" in metadata:
                title = metadata["dcterms:title"]
                query_parts.append(f"title:{title}")
            
            if not query_parts:
                return []
            
            query = " OR ".join(query_parts)
            
            params = {
                "q": query,
                "mlt": "true",
                "mlt.fl": "title,description,keyword",
                "mlt.mintf": 1,
                "mlt.mindf": 1,
                "mlt.minwl": 1,
                "rows": limit,
                "wt": "json"
            }
            
            response = requests.get(self.search_url, params=params, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            similar_docs = []
            
            if "moreLikeThis" in data:
                for doc_id, similar_data in data["moreLikeThis"].items():
                    if "docs" in similar_data:
                        for doc in similar_data["docs"]:
                            similar_docs.append({
                                "id": doc.get("id", ""),
                                "title": doc.get("title", ""),
                                "description": doc.get("description", ""),
                                "keywords": doc.get("keyword", []),
                                "score": doc.get("score", 0),
                            })
            
            return similar_docs
            
        except Exception as e:
            print(f"Warning: Solr similarity search failed: {e}")
            return []
    
    def get_keyword_suggestions(self, partial: str, limit: int = 10) -> List[str]:
        """Get keyword suggestions for autocomplete."""
        try:
            params = {
                "q": f"keyword:{partial}*",
                "fl": "keyword",
                "rows": limit,
                "facet": "true",
                "facet.field": "keyword",
                "facet.limit": limit,
                "wt": "json"
            }
            
            response = requests.get(self.search_url, params=params, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            keywords = []
            
            if "facet_counts" in data and "facet_fields" in data["facet_counts"]:
                facet_fields = data["facet_counts"]["facet_fields"]
                if "keyword" in facet_fields:
                    keyword_facets = facet_fields["keyword"]
                    # Facets are returned as [term, count, term, count, ...]
                    for i in range(0, len(keyword_facets), 2):
                        if i + 1 < len(keyword_facets):
                            term = keyword_facets[i]
                            count = keyword_facets[i + 1]
                            if term.startswith(partial):
                                keywords.append(term)
            
            return keywords
            
        except Exception as e:
            print(f"Warning: Solr keyword suggestions failed: {e}")
            return []
    
    def get_controlled_terms(self, field: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get controlled terms for a field."""
        try:
            params = {
                "q": "*:*",
                "fl": field,
                "rows": limit,
                "facet": "true",
                "facet.field": field,
                "facet.limit": limit,
                "wt": "json"
            }
            
            response = requests.get(self.search_url, params=params, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            terms = []
            
            if "facet_counts" in data and "facet_fields" in data["facet_counts"]:
                facet_fields = data["facet_counts"]["facet_fields"]
                if field in facet_fields:
                    field_facets = facet_fields[field]
                    for i in range(0, len(field_facets), 2):
                        if i + 1 < len(field_facets):
                            term = field_facets[i]
                            count = field_facets[i + 1]
                            terms.append({
                                "term": term,
                                "count": count,
                                "field": field,
                            })
            
            return terms
            
        except Exception as e:
            print(f"Warning: Solr controlled terms failed: {e}")
            return []


class SolrIndexer:
    """Solr indexing for metadata."""
    
    def __init__(self, solr_url: str = "http://localhost:8983/solr/blacklake"):
        self.solr_url = solr_url
        self.update_url = f"{solr_url}/update"
    
    def index_metadata(self, file_path: Path, metadata: Dict[str, Any]) -> bool:
        """Index metadata in Solr."""
        try:
            # Prepare document for indexing
            doc = self._prepare_document(file_path, metadata)
            
            # Index document
            response = requests.post(
                f"{self.update_url}/json/docs",
                json=[doc],
                params={"commit": "true"},
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            response.raise_for_status()
            
            return True
            
        except Exception as e:
            print(f"Warning: Solr indexing failed: {e}")
            return False
    
    def _prepare_document(self, file_path: Path, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare document for Solr indexing."""
        doc = {
            "id": str(file_path.absolute()),
            "path": str(file_path),
            "filename": file_path.name,
            "extension": file_path.suffix,
            "size": file_path.stat().st_size,
            "modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat(),
        }
        
        # Map metadata fields to Solr fields
        field_mapping = {
            "dcterms:title": "title",
            "dcterms:description": "description",
            "dcterms:creator": "creator",
            "dcterms:publisher": "publisher",
            "dcterms:subject": "keyword",
            "dcterms:format": "format",
            "dcterms:created": "created",
            "dcterms:modified": "modified",
            "dcterms:language": "language",
            "dcterms:license": "license",
            "dcterms:rights": "rights",
            "bl:fileType": "fileType",
            "bl:confidence": "confidence",
        }
        
        for metadata_field, solr_field in field_mapping.items():
            if metadata_field in metadata:
                value = metadata[metadata_field]
                
                # Handle list fields
                if isinstance(value, list):
                    doc[solr_field] = value
                else:
                    doc[solr_field] = [value]
        
        # Add extracted fields
        if "bl:wordCount" in metadata:
            doc["wordCount"] = metadata["bl:wordCount"]
        if "bl:pageCount" in metadata:
            doc["pageCount"] = metadata["bl:pageCount"]
        if "bl:columnCount" in metadata:
            doc["columnCount"] = metadata["bl:columnCount"]
        if "bl:rowCount" in metadata:
            doc["rowCount"] = metadata["bl:rowCount"]
        
        return doc
    
    def delete_metadata(self, file_path: Path) -> bool:
        """Delete metadata from Solr."""
        try:
            doc_id = str(file_path.absolute())
            
            response = requests.post(
                f"{self.update_url}/json",
                json={"delete": {"id": doc_id}},
                params={"commit": "true"},
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            response.raise_for_status()
            
            return True
            
        except Exception as e:
            print(f"Warning: Solr deletion failed: {e}")
            return False
    
    def commit(self) -> bool:
        """Commit pending changes to Solr."""
        try:
            response = requests.post(
                f"{self.update_url}",
                data="<commit/>",
                headers={"Content-Type": "application/xml"},
                timeout=10
            )
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Warning: Solr commit failed: {e}")
            return False


class SolrAutoIndexer:
    """Automatic Solr indexing for metadata changes."""
    
    def __init__(self, solr_url: str = "http://localhost:8983/solr/blacklake"):
        self.solr_url = solr_url
        self.indexer = SolrIndexer(solr_url)
        self.suggestions = SolrSuggestions(solr_url)
    
    def auto_index_file(self, file_path: Path) -> bool:
        """Automatically index a file's metadata."""
        try:
            # Check if metadata sidecar exists
            sidecar_path = file_path.with_suffix(file_path.suffix + ".jsonld")
            if not sidecar_path.exists():
                return False
            
            # Load metadata
            with open(sidecar_path, 'r') as f:
                metadata = json.load(f)
            
            # Index in Solr
            return self.indexer.index_metadata(file_path, metadata)
            
        except Exception as e:
            print(f"Warning: Auto-indexing failed for {file_path}: {e}")
            return False
    
    def get_suggestions_for_file(self, file_path: Path, field: str = "keyword") -> List[str]:
        """Get suggestions for a file based on similar files."""
        try:
            # Load existing metadata
            sidecar_path = file_path.with_suffix(file_path.suffix + ".jsonld")
            if not sidecar_path.exists():
                return []
            
            with open(sidecar_path, 'r') as f:
                metadata = json.load(f)
            
            # Get similar metadata
            similar_docs = self.suggestions.get_similar_metadata(metadata, limit=5)
            
            # Extract suggestions
            suggestions = []
            for doc in similar_docs:
                if field in doc:
                    if isinstance(doc[field], list):
                        suggestions.extend(doc[field])
                    else:
                        suggestions.append(doc[field])
            
            # Remove duplicates and return
            return list(set(suggestions))
            
        except Exception as e:
            print(f"Warning: Suggestion generation failed for {file_path}: {e}")
            return []
    
    def batch_index_directory(self, directory: Path, pattern: str = "*.jsonld") -> Dict[str, Any]:
        """Batch index all metadata files in a directory."""
        results = {
            "indexed": 0,
            "failed": 0,
            "errors": []
        }
        
        for sidecar_path in directory.rglob(pattern):
            if sidecar_path.name.startswith('.'):
                continue
            
            # Get corresponding file path
            file_path = sidecar_path.with_suffix("")
            if not file_path.exists():
                continue
            
            try:
                if self.auto_index_file(file_path):
                    results["indexed"] += 1
                else:
                    results["failed"] += 1
                    results["errors"].append(f"Failed to index {file_path}")
            except Exception as e:
                results["failed"] += 1
                results["errors"].append(f"Error indexing {file_path}: {e}")
        
        return results
