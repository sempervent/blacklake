"""API endpoints for metadata suggestions and validation."""

from pathlib import Path
from typing import Dict, Any, List, Optional
import json
from datetime import datetime

from .auto import AutoMetadataProcessor
from .solr import SolrSuggestions, SolrIndexer
from .policies import PolicyManager


class MetadataAPI:
    """API for metadata suggestions and validation."""
    
    def __init__(self, repo_path: Path, solr_url: Optional[str] = None):
        self.repo_path = repo_path
        self.processor = AutoMetadataProcessor(repo_path)
        self.policy_manager = PolicyManager(repo_path)
        
        # Initialize Solr if available
        self.solr_suggestions = None
        self.solr_indexer = None
        if solr_url:
            self.solr_suggestions = SolrSuggestions(solr_url)
            self.solr_indexer = SolrIndexer(solr_url)
    
    def suggest_metadata(self, file_path: Path, 
                        extractors: Optional[List[str]] = None,
                        policy: Optional[str] = None,
                        llm_enrich: bool = False) -> Dict[str, Any]:
        """Suggest metadata for a file."""
        try:
            # Process file to get suggestions
            result = self.processor.process_file(
                file_path,
                extractors=extractors,
                policy=policy,
                llm_enrich=llm_enrich,
                dry_run=True  # Don't save, just suggest
            )
            
            # Get Solr suggestions if available
            solr_suggestions = {}
            if self.solr_suggestions:
                solr_suggestions = self._get_solr_suggestions(file_path, result['metadata'])
            
            return {
                "suggestions": result['metadata'],
                "confidence": result['confidence'],
                "extraction_results": [
                    {
                        "extractor": r.extractor_name,
                        "confidence": r.confidence,
                        "errors": r.errors
                    }
                    for r in result['extraction_results']
                ],
                "solr_suggestions": solr_suggestions,
                "file_path": str(file_path),
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            return {
                "error": str(e),
                "file_path": str(file_path),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    def _get_solr_suggestions(self, file_path: Path, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Get Solr-based suggestions."""
        try:
            suggestions = {}
            
            # Get keyword suggestions
            if "dcterms:subject" in metadata:
                subjects = metadata["dcterms:subject"]
                if isinstance(subjects, list):
                    for subject in subjects:
                        keyword_suggestions = self.solr_suggestions.get_keyword_suggestions(subject)
                        if keyword_suggestions:
                            suggestions["keywords"] = keyword_suggestions
                            break
            
            # Get similar metadata
            similar_docs = self.solr_suggestions.get_similar_metadata(metadata, limit=3)
            if similar_docs:
                suggestions["similar_files"] = similar_docs
            
            return suggestions
            
        except Exception as e:
            return {"error": f"Solr suggestions failed: {e}"}
    
    def validate_metadata(self, file_path: Path, 
                         policy: Optional[str] = None) -> Dict[str, Any]:
        """Validate metadata for a file."""
        try:
            # Load existing metadata
            sidecar_path = file_path.with_suffix(file_path.suffix + ".jsonld")
            if not sidecar_path.exists():
                return {
                    "valid": False,
                    "errors": ["No metadata sidecar found"],
                    "file_path": str(file_path),
                    "timestamp": datetime.utcnow().isoformat()
                }
            
            with open(sidecar_path, 'r') as f:
                metadata = json.load(f)
            
            # Validate against policy
            if policy:
                errors = self.policy_manager.validate_policy(policy, metadata)
            else:
                errors = self.processor.validate_metadata(file_path, policy)
            
            return {
                "valid": len(errors) == 0,
                "errors": errors,
                "metadata": metadata,
                "file_path": str(file_path),
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            return {
                "valid": False,
                "errors": [f"Validation error: {e}"],
                "file_path": str(file_path),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    def apply_metadata(self, file_path: Path, 
                      metadata: Dict[str, Any],
                      policy: Optional[str] = None) -> Dict[str, Any]:
        """Apply metadata to a file."""
        try:
            # Apply policy if specified
            if policy:
                metadata = self.policy_manager.apply_policy(policy, metadata)
            
            # Save metadata
            sidecar_path = file_path.with_suffix(file_path.suffix + ".jsonld")
            with open(sidecar_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            # Index in Solr if available
            if self.solr_indexer:
                self.solr_indexer.index_metadata(file_path, metadata)
            
            return {
                "success": True,
                "sidecar_path": str(sidecar_path),
                "file_path": str(file_path),
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "file_path": str(file_path),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    def get_vocabulary(self, field: str, limit: int = 50) -> Dict[str, Any]:
        """Get controlled vocabulary for a field."""
        try:
            if self.solr_suggestions:
                terms = self.solr_suggestions.get_controlled_terms(field, limit)
                return {
                    "field": field,
                    "terms": terms,
                    "count": len(terms),
                    "timestamp": datetime.utcnow().isoformat()
                }
            else:
                return {
                    "field": field,
                    "terms": [],
                    "count": 0,
                    "error": "Solr not available",
                    "timestamp": datetime.utcnow().isoformat()
                }
                
        except Exception as e:
            return {
                "field": field,
                "terms": [],
                "count": 0,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    def batch_validate(self, directory: Path, 
                      policy: Optional[str] = None,
                      pattern: str = "*.jsonld") -> Dict[str, Any]:
        """Batch validate all metadata files in a directory."""
        try:
            results = {
                "valid": 0,
                "invalid": 0,
                "errors": [],
                "files": []
            }
            
            for sidecar_path in directory.rglob(pattern):
                if sidecar_path.name.startswith('.'):
                    continue
                
                file_path = sidecar_path.with_suffix("")
                if not file_path.exists():
                    continue
                
                validation_result = self.validate_metadata(file_path, policy)
                
                if validation_result["valid"]:
                    results["valid"] += 1
                else:
                    results["invalid"] += 1
                    results["errors"].extend(validation_result["errors"])
                
                results["files"].append({
                    "file": str(file_path),
                    "valid": validation_result["valid"],
                    "errors": validation_result["errors"]
                })
            
            results["total"] = results["valid"] + results["invalid"]
            results["timestamp"] = datetime.utcnow().isoformat()
            
            return results
            
        except Exception as e:
            return {
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    def get_extractors(self) -> Dict[str, Any]:
        """Get available extractors."""
        from .extractors import registry
        
        extractors = registry.get_available_extractors()
        return {
            "extractors": extractors,
            "count": len(extractors),
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def get_policies(self) -> Dict[str, Any]:
        """Get available policies."""
        policies = self.policy_manager.list_policies()
        policy_info = []
        
        for policy_name in policies:
            try:
                requirements = self.policy_manager.get_policy_requirements(policy_name)
                policy_info.append({
                    "name": policy_name,
                    "description": requirements.get("description", ""),
                    "requirements": requirements.get("requirements", {}),
                    "defaults": requirements.get("defaults", {})
                })
            except Exception as e:
                policy_info.append({
                    "name": policy_name,
                    "error": str(e)
                })
        
        return {
            "policies": policy_info,
            "count": len(policies),
            "timestamp": datetime.utcnow().isoformat()
        }
