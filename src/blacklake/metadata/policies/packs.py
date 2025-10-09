"""Built-in policy packs for different organizational needs."""

from typing import Dict, Any, List
from datetime import datetime


class OpenDataPolicy:
    """Policy for open data publication."""
    
    def __init__(self):
        self.name = "open-data"
        self.description = "Policy for open data publication with public licensing"
    
    def apply(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Apply open data policy."""
        result = metadata.copy()
        
        # Set open data defaults
        defaults = {
            "dcterms:license": "https://creativecommons.org/licenses/by/4.0/",
            "dcterms:rights": "This work is licensed under a Creative Commons Attribution 4.0 International License",
            "dcterms:accessRights": "public",
            "bl:dataClassification": "public",
            "bl:retentionPolicy": "permanent",
        }
        
        for key, value in defaults.items():
            if key not in result:
                result[key] = value
        
        # Add open data keywords
        if "dcterms:subject" not in result:
            result["dcterms:subject"] = []
        
        open_data_keywords = ["open-data", "public", "cc-by-4.0"]
        for keyword in open_data_keywords:
            if keyword not in result["dcterms:subject"]:
                result["dcterms:subject"].append(keyword)
        
        return result
    
    def validate(self, metadata: Dict[str, Any]) -> List[str]:
        """Validate against open data policy."""
        errors = []
        
        # Check required fields
        required_fields = [
            "dcterms:title",
            "dcterms:description", 
            "dcterms:creator",
            "dcterms:license",
            "dcterms:created",
        ]
        
        for field in required_fields:
            if field not in metadata:
                errors.append(f"Missing required field for open data: {field}")
        
        # Check license is open
        license_value = metadata.get("dcterms:license", "")
        if not any(open_license in license_value for open_license in [
            "creativecommons.org", "opensource.org", "public", "cc-by"
        ]):
            errors.append("License must be open source for public data")
        
        # Check no sensitive data
        sensitive_keywords = ["confidential", "proprietary", "internal", "restricted"]
        subject = metadata.get("dcterms:subject", [])
        if any(keyword in str(subject).lower() for keyword in sensitive_keywords):
            errors.append("Open data cannot contain sensitive keywords")
        
        return errors
    
    def get_requirements(self) -> Dict[str, Any]:
        """Get policy requirements."""
        return {
            "name": self.name,
            "description": self.description,
            "requirements": {
                "dcterms:title": {"type": "string", "required": True},
                "dcterms:description": {"type": "string", "required": True},
                "dcterms:creator": {"type": "string", "required": True},
                "dcterms:license": {"type": "string", "required": True},
                "dcterms:created": {"type": "string", "required": True},
            },
            "defaults": {
                "dcterms:license": "https://creativecommons.org/licenses/by/4.0/",
                "dcterms:accessRights": "public",
                "bl:dataClassification": "public",
            },
            "rules": [
                {
                    "type": "add_keywords",
                    "keywords": ["open-data", "public", "cc-by-4.0"]
                }
            ]
        }


class InternalPolicy:
    """Policy for internal organizational data."""
    
    def __init__(self):
        self.name = "internal"
        self.description = "Policy for internal organizational data"
    
    def apply(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Apply internal policy."""
        result = metadata.copy()
        
        # Set internal defaults
        defaults = {
            "dcterms:accessRights": "restricted",
            "bl:dataClassification": "internal",
            "bl:retentionPolicy": "7-years",
            "dcterms:rights": "Internal use only",
        }
        
        for key, value in defaults.items():
            if key not in result:
                result[key] = value
        
        # Add internal keywords
        if "dcterms:subject" not in result:
            result["dcterms:subject"] = []
        
        internal_keywords = ["internal", "organizational", "confidential"]
        for keyword in internal_keywords:
            if keyword not in result["dcterms:subject"]:
                result["dcterms:subject"].append(keyword)
        
        return result
    
    def validate(self, metadata: Dict[str, Any]) -> List[str]:
        """Validate against internal policy."""
        errors = []
        
        # Check required fields
        required_fields = [
            "dcterms:title",
            "dcterms:creator",
            "dcterms:created",
            "bl:dataClassification",
        ]
        
        for field in required_fields:
            if field not in metadata:
                errors.append(f"Missing required field for internal data: {field}")
        
        # Check classification
        classification = metadata.get("bl:dataClassification", "")
        if classification not in ["internal", "confidential", "restricted"]:
            errors.append("Data classification must be internal, confidential, or restricted")
        
        return errors
    
    def get_requirements(self) -> Dict[str, Any]:
        """Get policy requirements."""
        return {
            "name": self.name,
            "description": self.description,
            "requirements": {
                "dcterms:title": {"type": "string", "required": True},
                "dcterms:creator": {"type": "string", "required": True},
                "dcterms:created": {"type": "string", "required": True},
                "bl:dataClassification": {"type": "string", "required": True},
            },
            "defaults": {
                "dcterms:accessRights": "restricted",
                "bl:dataClassification": "internal",
                "bl:retentionPolicy": "7-years",
            },
            "rules": [
                {
                    "type": "add_keywords",
                    "keywords": ["internal", "organizational"]
                }
            ]
        }


class ResearchPolicy:
    """Policy for research data."""
    
    def __init__(self):
        self.name = "research"
        self.description = "Policy for research data with academic standards"
    
    def apply(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Apply research policy."""
        result = metadata.copy()
        
        # Set research defaults
        defaults = {
            "dcterms:type": ["Object", "dcterms:Dataset"],
            "dcterms:accessRights": "restricted",
            "bl:dataClassification": "research",
            "bl:retentionPolicy": "10-years",
            "dcterms:rights": "Research data - access by permission",
        }
        
        for key, value in defaults.items():
            if key not in result:
                result[key] = value
        
        # Add research keywords
        if "dcterms:subject" not in result:
            result["dcterms:subject"] = []
        
        research_keywords = ["research", "academic", "scientific", "dataset"]
        for keyword in research_keywords:
            if keyword not in result["dcterms:subject"]:
                result["dcterms:subject"].append(keyword)
        
        return result
    
    def validate(self, metadata: Dict[str, Any]) -> List[str]:
        """Validate against research policy."""
        errors = []
        
        # Check required fields
        required_fields = [
            "dcterms:title",
            "dcterms:description",
            "dcterms:creator",
            "dcterms:created",
            "dcterms:subject",
        ]
        
        for field in required_fields:
            if field not in metadata:
                errors.append(f"Missing required field for research data: {field}")
        
        # Check description is detailed enough
        description = metadata.get("dcterms:description", "")
        if len(description) < 50:
            errors.append("Research data requires detailed description (min 50 characters)")
        
        # Check subject has research keywords
        subject = metadata.get("dcterms:subject", [])
        if not any(keyword in str(subject).lower() for keyword in ["research", "data", "study"]):
            errors.append("Research data should have research-related keywords")
        
        return errors
    
    def get_requirements(self) -> Dict[str, Any]:
        """Get policy requirements."""
        return {
            "name": self.name,
            "description": self.description,
            "requirements": {
                "dcterms:title": {"type": "string", "required": True},
                "dcterms:description": {"type": "string", "required": True, "min_length": 50},
                "dcterms:creator": {"type": "string", "required": True},
                "dcterms:created": {"type": "string", "required": True},
                "dcterms:subject": {"type": "list", "required": True},
            },
            "defaults": {
                "dcterms:type": ["Object", "dcterms:Dataset"],
                "dcterms:accessRights": "restricted",
                "bl:dataClassification": "research",
                "bl:retentionPolicy": "10-years",
            },
            "rules": [
                {
                    "type": "add_keywords",
                    "keywords": ["research", "academic", "scientific"]
                }
            ]
        }
