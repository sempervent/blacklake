"""Smart templates and inheritance for metadata."""

from .manager import TemplateManager
from .inheritance import BLTomlLoader
from .llm import LLMEnricher

__all__ = ["TemplateManager", "BLTomlLoader", "LLMEnricher"]
