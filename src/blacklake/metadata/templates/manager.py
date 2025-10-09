"""Template manager for smart metadata templates."""

from pathlib import Path
from typing import Dict, Any, Optional, List
import json
import mimetypes
from datetime import datetime

from .inheritance import BLTomlLoader


class TemplateManager:
    """Manages smart templates and inheritance for metadata."""
    
    def __init__(self, repo_path: Path):
        self.repo_path = repo_path
        self.templates_dir = repo_path / ".bl" / "templates"
        self.templates_dir.mkdir(parents=True, exist_ok=True)
        self.bl_toml_loader = BLTomlLoader()
    
    def get_template_for_file(self, file_path: Path) -> Dict[str, Any]:
        """Get template for a specific file."""
        # Get MIME type
        mime_type, _ = mimetypes.guess_type(str(file_path))
        if not mime_type:
            mime_type = "application/octet-stream"
        
        # Look for specific template
        template_name = mime_type.replace("/", "_").replace("+", "_")
        template_path = self.templates_dir / f"{template_name}.jsonld"
        
        if template_path.exists():
            with open(template_path, 'r') as f:
                return json.load(f)
        
        # Look for generic template
        generic_template = self.templates_dir / "default.jsonld"
        if generic_template.exists():
            with open(generic_template, 'r') as f:
                return json.load(f)
        
        # Return minimal template
        return self._create_minimal_template()
    
    def _create_minimal_template(self) -> Dict[str, Any]:
        """Create a minimal template."""
        return {
            "@context": "../contexts/blacklake.context.jsonld",
            "type": ["Object", "dcterms:Dataset"],
            "dcterms:created": datetime.utcnow().isoformat(),
            "bl:confidence": 0.0,
        }
    
    def create_template(self, mime_type: str, template_data: Dict[str, Any]):
        """Create a new template for a MIME type."""
        template_name = mime_type.replace("/", "_").replace("+", "_")
        template_path = self.templates_dir / f"{template_name}.jsonld"
        
        with open(template_path, 'w') as f:
            json.dump(template_data, f, indent=2)
    
    def apply_inheritance(self, file_path: Path, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Apply inheritance from BL.toml and environment."""
        # Start with the metadata
        result = metadata.copy()
        
        # Apply BL.toml inheritance
        bl_toml_data = self.bl_toml_loader.load_for_path(file_path)
        if bl_toml_data:
            result = self._merge_metadata(result, bl_toml_data)
        
        # Apply environment variables
        env_data = self._get_env_metadata()
        if env_data:
            result = self._merge_metadata(result, env_data)
        
        return result
    
    def _merge_metadata(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """Merge metadata with inheritance rules."""
        result = base.copy()
        
        for key, value in override.items():
            if key in result:
                # Handle list merging
                if isinstance(result[key], list) and isinstance(value, list):
                    result[key] = result[key] + value
                elif isinstance(result[key], list):
                    result[key].append(value)
                else:
                    result[key] = value
            else:
                result[key] = value
        
        return result
    
    def _get_env_metadata(self) -> Dict[str, Any]:
        """Get metadata from environment variables."""
        import os
        
        env_data = {}
        
        # Map environment variables to metadata fields
        env_mapping = {
            "BL_LICENSE": "dcterms:license",
            "BL_RIGHTS": "dcterms:rights",
            "BL_CREATOR": "dcterms:creator",
            "BL_PUBLISHER": "dcterms:publisher",
            "BL_KEYWORDS": "dcterms:subject",
        }
        
        for env_var, metadata_key in env_mapping.items():
            value = os.getenv(env_var)
            if value:
                if metadata_key == "dcterms:subject":
                    # Split keywords by comma
                    env_data[metadata_key] = [kw.strip() for kw in value.split(",")]
                else:
                    env_data[metadata_key] = value
        
        return env_data
    
    def get_available_templates(self) -> List[str]:
        """Get list of available templates."""
        templates = []
        for template_file in self.templates_dir.glob("*.jsonld"):
            templates.append(template_file.stem)
        return templates
    
    def validate_template(self, template_data: Dict[str, Any]) -> List[str]:
        """Validate a template against the schema."""
        errors = []
        
        # Check required fields
        required_fields = ["@context", "type"]
        for field in required_fields:
            if field not in template_data:
                errors.append(f"Missing required field: {field}")
        
        # Check context
        if "@context" in template_data:
            context = template_data["@context"]
            if not isinstance(context, str) or not context.endswith(".jsonld"):
                errors.append("Invalid context format")
        
        # Check type
        if "type" in template_data:
            if not isinstance(template_data["type"], list):
                errors.append("Type must be a list")
        
        return errors
