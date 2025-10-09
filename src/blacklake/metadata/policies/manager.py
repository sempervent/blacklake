"""Policy manager for metadata enforcement."""

from pathlib import Path
from typing import Dict, Any, List, Optional
import json
import yaml
from datetime import datetime

from .packs import OpenDataPolicy, InternalPolicy, ResearchPolicy


class PolicyManager:
    """Manages metadata policy enforcement."""
    
    def __init__(self, repo_path: Path):
        self.repo_path = repo_path
        self.policies_dir = repo_path / ".bl" / "policies"
        self.policies_dir.mkdir(parents=True, exist_ok=True)
        
        # Register built-in policies
        self.policies = {
            "open-data": OpenDataPolicy(),
            "internal": InternalPolicy(),
            "research": ResearchPolicy(),
        }
    
    def apply_policy(self, policy_name: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Apply a policy to metadata."""
        if policy_name not in self.policies:
            raise ValueError(f"Unknown policy: {policy_name}")
        
        policy = self.policies[policy_name]
        return policy.apply(metadata)
    
    def validate_policy(self, policy_name: str, metadata: Dict[str, Any]) -> List[str]:
        """Validate metadata against a policy."""
        if policy_name not in self.policies:
            raise ValueError(f"Unknown policy: {policy_name}")
        
        policy = self.policies[policy_name]
        return policy.validate(metadata)
    
    def get_policy_requirements(self, policy_name: str) -> Dict[str, Any]:
        """Get policy requirements."""
        if policy_name not in self.policies:
            raise ValueError(f"Unknown policy: {policy_name}")
        
        policy = self.policies[policy_name]
        return policy.get_requirements()
    
    def list_policies(self) -> List[str]:
        """List available policies."""
        return list(self.policies.keys())
    
    def create_custom_policy(self, name: str, policy_config: Dict[str, Any]):
        """Create a custom policy."""
        policy_path = self.policies_dir / f"{name}.yml"
        
        with open(policy_path, 'w') as f:
            yaml.dump(policy_config, f, default_flow_style=False)
        
        # Load the custom policy
        self.policies[name] = CustomPolicy(policy_config)
    
    def load_custom_policies(self):
        """Load custom policies from the policies directory."""
        for policy_file in self.policies_dir.glob("*.yml"):
            try:
                with open(policy_file, 'r') as f:
                    policy_config = yaml.safe_load(f)
                
                policy_name = policy_file.stem
                self.policies[policy_name] = CustomPolicy(policy_config)
                
            except Exception as e:
                print(f"Warning: Failed to load policy {policy_file}: {e}")


class CustomPolicy:
    """Custom policy implementation."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.name = config.get("name", "custom")
        self.description = config.get("description", "")
        self.requirements = config.get("requirements", {})
        self.defaults = config.get("defaults", {})
        self.rules = config.get("rules", [])
    
    def apply(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Apply policy defaults."""
        result = metadata.copy()
        
        # Apply defaults
        for key, value in self.defaults.items():
            if key not in result:
                result[key] = value
        
        # Apply rules
        for rule in self.rules:
            if rule.get("type") == "set_if_missing":
                field = rule.get("field")
                value = rule.get("value")
                if field and field not in result:
                    result[field] = value
            elif rule.get("type") == "add_keywords":
                keywords = rule.get("keywords", [])
                if "dcterms:subject" not in result:
                    result["dcterms:subject"] = []
                result["dcterms:subject"].extend(keywords)
        
        return result
    
    def validate(self, metadata: Dict[str, Any]) -> List[str]:
        """Validate metadata against policy."""
        errors = []
        
        # Check required fields
        for field, requirement in self.requirements.items():
            if field not in metadata:
                errors.append(f"Missing required field: {field}")
            elif requirement.get("type") == "string" and not isinstance(metadata[field], str):
                errors.append(f"Field {field} must be a string")
            elif requirement.get("type") == "list" and not isinstance(metadata[field], list):
                errors.append(f"Field {field} must be a list")
        
        # Check rules
        for rule in self.rules:
            if rule.get("type") == "forbid_publish_if":
                condition = rule.get("condition")
                if condition and self._evaluate_condition(metadata, condition):
                    errors.append(f"Publish blocked: {rule.get('message', 'Policy violation')}")
        
        return errors
    
    def get_requirements(self) -> Dict[str, Any]:
        """Get policy requirements."""
        return {
            "name": self.name,
            "description": self.description,
            "requirements": self.requirements,
            "defaults": self.defaults,
            "rules": self.rules,
        }
    
    def _evaluate_condition(self, metadata: Dict[str, Any], condition: Dict[str, Any]) -> bool:
        """Evaluate a condition."""
        if condition.get("type") == "field_equals":
            field = condition.get("field")
            value = condition.get("value")
            return metadata.get(field) == value
        elif condition.get("type") == "field_missing":
            field = condition.get("field")
            return field not in metadata
        elif condition.get("type") == "field_contains":
            field = condition.get("field")
            value = condition.get("value")
            field_value = metadata.get(field, "")
            if isinstance(field_value, list):
                return value in field_value
            else:
                return value in str(field_value)
        
        return False
