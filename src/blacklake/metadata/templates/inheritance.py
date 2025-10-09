"""BL.toml inheritance system for metadata defaults."""

from pathlib import Path
from typing import Dict, Any, Optional, List
import toml
import os


class BLTomlLoader:
    """Loader for BL.toml configuration files."""
    
    def load_for_path(self, file_path: Path) -> Optional[Dict[str, Any]]:
        """Load BL.toml configuration for a file path."""
        # Walk up the directory tree looking for BL.toml
        current_path = file_path.parent
        
        while current_path != current_path.parent:  # Not at root
            bl_toml_path = current_path / "BL.toml"
            if bl_toml_path.exists():
                return self._load_bl_toml(bl_toml_path)
            current_path = current_path.parent
        
        return None
    
    def _load_bl_toml(self, bl_toml_path: Path) -> Dict[str, Any]:
        """Load and parse a BL.toml file."""
        try:
            with open(bl_toml_path, 'r') as f:
                config = toml.load(f)
            
            # Extract metadata defaults
            metadata = {}
            
            if "defaults" in config:
                defaults = config["defaults"]
                
                # Map TOML fields to metadata fields
                field_mapping = {
                    "license": "dcterms:license",
                    "rights": "dcterms:rights",
                    "creator": "dcterms:creator",
                    "publisher": "dcterms:publisher",
                    "keyword": "dcterms:subject",
                    "language": "dcterms:language",
                    "coverage": "dcterms:coverage",
                    "temporal": "dcterms:temporal",
                }
                
                for toml_key, metadata_key in field_mapping.items():
                    if toml_key in defaults:
                        value = defaults[toml_key]
                        
                        # Handle template variables
                        if isinstance(value, str):
                            value = self._expand_template_variables(value)
                        
                        metadata[metadata_key] = value
            
            # Apply file-specific overrides
            if "files" in config:
                file_patterns = config["files"]
                for pattern, overrides in file_patterns.items():
                    if self._matches_pattern(file_path, pattern):
                        metadata.update(overrides)
            
            return metadata
            
        except Exception as e:
            print(f"Warning: Failed to load BL.toml from {bl_toml_path}: {e}")
            return {}
    
    def _expand_template_variables(self, value: str) -> str:
        """Expand template variables in a string."""
        # Get environment variables
        env_vars = dict(os.environ)
        
        # Add some common template variables
        template_vars = {
            "ORG_UUID": os.getenv("BL_ORG_UUID", "urn:uuid:00000000-0000-0000-0000-000000000000"),
            "PROJECT_NAME": os.getenv("BL_PROJECT_NAME", "blacklake"),
            "USER_NAME": os.getenv("BL_USER_NAME", os.getenv("USER", "unknown")),
            "USER_EMAIL": os.getenv("BL_USER_EMAIL", os.getenv("EMAIL", "unknown@example.com")),
        }
        
        # Expand variables
        for var_name, var_value in {**env_vars, **template_vars}.items():
            value = value.replace(f"{{{{{var_name}}}}}", var_value)
        
        return value
    
    def _matches_pattern(self, file_path: Path, pattern: str) -> bool:
        """Check if a file path matches a pattern."""
        import fnmatch
        
        # Convert pattern to relative path
        if pattern.startswith("/"):
            pattern = pattern[1:]
        
        # Check if file matches pattern
        return fnmatch.fnmatch(str(file_path), pattern)
    
    def create_bl_toml_template(self, output_path: Path):
        """Create a template BL.toml file."""
        template_content = """# Blacklake Configuration
# This file provides default metadata values for files in this directory and subdirectories

[defaults]
# License information
license = "https://creativecommons.org/licenses/by/4.0/"
rights = "© 2025 Your Organization"

# Creator information (supports template variables)
creator = "urn:uuid:{{ORG_UUID}}"
publisher = "{{PROJECT_NAME}}"

# Keywords (will be added to all files)
keyword = ["project:{{PROJECT_NAME}}", "domain:data"]

# Language
language = "en"

# Coverage (geographic or temporal)
# coverage = "United States"
# temporal = "2025"

# File-specific overrides
[files]
# Override defaults for specific file patterns
"*.pdf" = { type = ["Object", "dcterms:Text"], dcterms:format = "application/pdf" }
"*.csv" = { type = ["Object", "dcterms:Dataset"], dcterms:format = "text/csv" }
"*.parquet" = { type = ["Object", "dcterms:Dataset"], dcterms:format = "application/parquet" }

# Environment variables you can set:
# BL_ORG_UUID=urn:uuid:your-org-uuid
# BL_PROJECT_NAME=your-project
# BL_USER_NAME=your-name
# BL_USER_EMAIL=your-email@example.com
"""
        
        with open(output_path, 'w') as f:
            f.write(template_content)
