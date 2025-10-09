"""Automatic metadata processing pipeline."""

from pathlib import Path
from typing import Dict, Any, List, Optional
import json
from datetime import datetime

from .extractors import registry
from .templates import TemplateManager, LLMEnricher
from .policies import PolicyManager


class AutoMetadataProcessor:
    """Automatic metadata processing pipeline."""
    
    def __init__(self, repo_path: Path):
        self.repo_path = repo_path
        self.template_manager = TemplateManager(repo_path)
        self.policy_manager = PolicyManager(repo_path)
        self.llm_enricher = LLMEnricher()
    
    def process_file(self, file_path: Path, 
                    extractors: Optional[List[str]] = None,
                    policy: Optional[str] = None,
                    llm_enrich: bool = False,
                    dry_run: bool = False) -> Dict[str, Any]:
        """Process a file through the automatic metadata pipeline."""
        
        # Step 1: Extract metadata
        extraction_results = registry.extract_metadata(file_path, extractors)
        
        # Step 2: Merge extraction results
        merged_metadata = self._merge_extraction_results(extraction_results)
        
        # Step 3: Apply template
        template = self.template_manager.get_template_for_file(file_path)
        templated_metadata = self._merge_metadata(template, merged_metadata)
        
        # Step 4: Apply inheritance
        inherited_metadata = self.template_manager.apply_inheritance(file_path, templated_metadata)
        
        # Step 5: Apply policy
        if policy:
            policy_applied = self.policy_manager.apply_policy(policy, inherited_metadata)
        else:
            policy_applied = inherited_metadata
        
        # Step 6: LLM enrichment (optional)
        if llm_enrich:
            content_sample = self.llm_enricher.extract_content_sample(file_path)
            llm_enrichment = self.llm_enricher.enrich_metadata(
                file_path, policy_applied, content_sample
            )
            final_metadata = self._merge_metadata(policy_applied, llm_enrichment)
        else:
            final_metadata = policy_applied
        
        # Step 7: Add processing metadata
        final_metadata.update({
            "bl:processed": datetime.utcnow().isoformat(),
            "bl:processor": "blacklake-auto",
            "bl:confidence": self._calculate_confidence(extraction_results),
        })
        
        # Step 8: Save sidecar (if not dry run)
        if not dry_run:
            self._save_sidecar(file_path, final_metadata)
        
        return {
            "metadata": final_metadata,
            "extraction_results": extraction_results,
            "confidence": self._calculate_confidence(extraction_results),
            "sidecar_path": file_path.with_suffix(file_path.suffix + ".jsonld"),
        }
    
    def _merge_extraction_results(self, results: List) -> Dict[str, Any]:
        """Merge multiple extraction results."""
        merged = {}
        
        for result in results:
            for key, value in result.metadata.items():
                if key in merged:
                    # Handle list merging
                    if isinstance(merged[key], list) and isinstance(value, list):
                        merged[key] = merged[key] + value
                    elif isinstance(merged[key], list):
                        merged[key].append(value)
                    else:
                        # Prefer higher confidence values
                        if result.confidence > 0.8:
                            merged[key] = value
                else:
                    merged[key] = value
        
        return merged
    
    def _merge_metadata(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """Merge metadata dictionaries."""
        result = base.copy()
        
        for key, value in override.items():
            if key in result and isinstance(result[key], list) and isinstance(value, list):
                result[key] = result[key] + value
            elif key in result and isinstance(result[key], list):
                result[key].append(value)
            else:
                result[key] = value
        
        return result
    
    def _calculate_confidence(self, results: List) -> float:
        """Calculate overall confidence from extraction results."""
        if not results:
            return 0.0
        
        # Weight by confidence and number of extractors
        total_confidence = sum(result.confidence for result in results)
        return min(total_confidence / len(results), 1.0)
    
    def _save_sidecar(self, file_path: Path, metadata: Dict[str, Any]):
        """Save metadata to sidecar file."""
        sidecar_path = file_path.with_suffix(file_path.suffix + ".jsonld")
        
        with open(sidecar_path, 'w') as f:
            json.dump(metadata, f, indent=2)
    
    def validate_metadata(self, file_path: Path, policy: Optional[str] = None) -> List[str]:
        """Validate metadata against policy."""
        sidecar_path = file_path.with_suffix(file_path.suffix + ".jsonld")
        
        if not sidecar_path.exists():
            return ["No metadata sidecar found"]
        
        try:
            with open(sidecar_path, 'r') as f:
                metadata = json.load(f)
            
            if policy:
                return self.policy_manager.validate_policy(policy, metadata)
            else:
                return self._basic_validation(metadata)
                
        except Exception as e:
            return [f"Error reading metadata: {e}"]
    
    def _basic_validation(self, metadata: Dict[str, Any]) -> List[str]:
        """Basic metadata validation."""
        errors = []
        
        # Check required fields
        required_fields = ["dcterms:title", "dcterms:creator", "dcterms:created"]
        for field in required_fields:
            if field not in metadata:
                errors.append(f"Missing required field: {field}")
        
        # Check field formats
        if "dcterms:created" in metadata:
            created = metadata["dcterms:created"]
            if not isinstance(created, str) or not created.startswith("20"):
                errors.append("dcterms:created should be in ISO format")
        
        return errors
    
    def process_directory(self, directory: Path, 
                         pattern: str = "*",
                         extractors: Optional[List[str]] = None,
                         policy: Optional[str] = None,
                         llm_enrich: bool = False,
                         dry_run: bool = False) -> Dict[str, Any]:
        """Process all files in a directory."""
        results = {
            "processed": [],
            "errors": [],
            "summary": {
                "total_files": 0,
                "successful": 0,
                "failed": 0,
            }
        }
        
        for file_path in directory.rglob(pattern):
            if file_path.is_file() and not file_path.name.startswith('.'):
                results["summary"]["total_files"] += 1
                
                try:
                    result = self.process_file(
                        file_path, extractors, policy, llm_enrich, dry_run
                    )
                    results["processed"].append(result)
                    results["summary"]["successful"] += 1
                    
                except Exception as e:
                    results["errors"].append({
                        "file": str(file_path),
                        "error": str(e)
                    })
                    results["summary"]["failed"] += 1
        
        return results
