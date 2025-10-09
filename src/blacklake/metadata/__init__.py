"""Automatic metadata system for Blacklake."""

from .extractors import registry, Extractor, ExtractionResult
from .templates import TemplateManager, BLTomlLoader, LLMEnricher
from .policies import PolicyManager, OpenDataPolicy, InternalPolicy, ResearchPolicy
from .wizard import run_wizard
from .auto import AutoMetadataProcessor

__all__ = [
    "registry",
    "Extractor", 
    "ExtractionResult",
    "TemplateManager",
    "BLTomlLoader",
    "LLMEnricher",
    "PolicyManager",
    "OpenDataPolicy",
    "InternalPolicy", 
    "ResearchPolicy",
    "run_wizard",
    "AutoMetadataProcessor",
]
