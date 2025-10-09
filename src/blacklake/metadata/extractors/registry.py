"""Extractor registry for managing metadata extractors."""

from pathlib import Path
from typing import List, Optional, Dict, Any
import importlib
import pkgutil

from .base import Extractor, ExtractionResult
from .common import CommonExtractor
from .text import TextExtractor, PDFExtractor
from .media import ImageExtractor, VideoExtractor, AudioExtractor
from .tabular import ParquetExtractor, CSVExtractor
from .geo import GeoExtractor


class ExtractorRegistry:
    """Registry for managing metadata extractors."""
    
    def __init__(self):
        self._extractors: List[Extractor] = []
        self._register_builtin_extractors()
    
    def _register_builtin_extractors(self):
        """Register built-in extractors."""
        builtin_extractors = [
            CommonExtractor(),
            TextExtractor(),
            PDFExtractor(),
            ImageExtractor(),
            VideoExtractor(),
            AudioExtractor(),
            ParquetExtractor(),
            CSVExtractor(),
            GeoExtractor(),
        ]
        
        for extractor in builtin_extractors:
            self.register(extractor)
    
    def register(self, extractor: Extractor):
        """Register an extractor."""
        if extractor not in self._extractors:
            self._extractors.append(extractor)
    
    def unregister(self, extractor: Extractor):
        """Unregister an extractor."""
        if extractor in self._extractors:
            self._extractors.remove(extractor)
    
    def get_extractors_for_file(self, path: Path) -> List[Extractor]:
        """Get extractors that can handle the given file."""
        suitable_extractors = []
        
        for extractor in self._extractors:
            if extractor.can_handle(path):
                confidence = extractor.sniff(path)
                if confidence > 0:
                    suitable_extractors.append((extractor, confidence))
        
        # Sort by confidence (highest first)
        suitable_extractors.sort(key=lambda x: x[1], reverse=True)
        return [extractor for extractor, _ in suitable_extractors]
    
    def extract_metadata(self, path: Path, extractor_names: Optional[List[str]] = None) -> List[ExtractionResult]:
        """Extract metadata using suitable extractors."""
        results = []
        
        if extractor_names:
            # Use specific extractors
            for extractor in self._extractors:
                if extractor.name in extractor_names and extractor.can_handle(path):
                    try:
                        result = extractor.extract(path)
                        results.append(result)
                    except Exception as e:
                        # Create error result
                        error_result = ExtractionResult(
                            metadata={},
                            confidence=0.0,
                            extractor_name=extractor.name,
                            extraction_time=datetime.utcnow(),
                            errors=[f"Extraction failed: {e}"],
                        )
                        results.append(error_result)
        else:
            # Auto-select extractors
            suitable_extractors = self.get_extractors_for_file(path)
            
            for extractor in suitable_extractors:
                try:
                    result = extractor.extract(path)
                    results.append(result)
                except Exception as e:
                    # Create error result
                    error_result = ExtractionResult(
                        metadata={},
                        confidence=0.0,
                        extractor_name=extractor.name,
                        extraction_time=datetime.utcnow(),
                        errors=[f"Extraction failed: {e}"],
                    )
                    results.append(error_result)
        
        return results
    
    def get_available_extractors(self) -> List[Dict[str, Any]]:
        """Get list of available extractors."""
        return [
            {
                "name": extractor.name,
                "version": extractor.version,
                "handles": extractor.handles,
            }
            for extractor in self._extractors
        ]
    
    def load_plugin_extractors(self, plugin_path: Optional[Path] = None):
        """Load extractor plugins from entry points or directory."""
        try:
            # Try to load from entry points
            import pkg_resources
            
            for entry_point in pkg_resources.iter_entry_points('blacklake.extractors'):
                try:
                    extractor_class = entry_point.load()
                    extractor = extractor_class()
                    self.register(extractor)
                except Exception as e:
                    print(f"Warning: Failed to load extractor plugin {entry_point.name}: {e}")
        
        except ImportError:
            # pkg_resources not available
            pass
        
        # Load from plugin directory if specified
        if plugin_path and plugin_path.exists():
            self._load_extractors_from_directory(plugin_path)
    
    def _load_extractors_from_directory(self, plugin_path: Path):
        """Load extractors from a directory."""
        for py_file in plugin_path.glob("*.py"):
            if py_file.name.startswith("_"):
                continue
            
            try:
                spec = importlib.util.spec_from_file_location(py_file.stem, py_file)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                # Look for extractor classes
                for attr_name in dir(module):
                    attr = getattr(module, attr_name)
                    if (isinstance(attr, type) and 
                        issubclass(attr, Extractor) and 
                        attr != Extractor):
                        extractor = attr()
                        self.register(extractor)
            
            except Exception as e:
                print(f"Warning: Failed to load extractor from {py_file}: {e}")


# Global registry instance
registry = ExtractorRegistry()
