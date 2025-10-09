"""Automatic metadata system for Blacklake."""

from .extractors import registry, Extractor, ExtractionResult
from .templates import TemplateManager, BLTomlLoader, LLMEnricher
from .policies import PolicyManager, OpenDataPolicy, InternalPolicy, ResearchPolicy
from .wizard import run_wizard
from .auto import AutoMetadataProcessor
from .solr import SolrSuggestions, SolrIndexer, SolrAutoIndexer
from .daemon import MetadataDaemon, MetadataWatcher
from .api import MetadataAPI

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
    "SolrSuggestions",
    "SolrIndexer", 
    "SolrAutoIndexer",
    "MetadataDaemon",
    "MetadataWatcher",
    "MetadataAPI",
]
