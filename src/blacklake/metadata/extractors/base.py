"""Base extractor classes for metadata extraction."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import mimetypes
import hashlib
import json
from datetime import datetime


@dataclass
class ExtractionResult:
    """Result of metadata extraction."""
    
    metadata: Dict[str, Any]
    confidence: float
    extractor_name: str
    extraction_time: datetime
    errors: List[str]
    
    def to_jsonld(self) -> Dict[str, Any]:
        """Convert to JSON-LD format."""
        return {
            "@context": "../contexts/blacklake.context.jsonld",
            **self.metadata,
            "bl:confidence": self.confidence,
            "bl:extractor": self.extractor_name,
            "bl:extracted": self.extraction_time.isoformat(),
        }


class Extractor(ABC):
    """Base class for metadata extractors."""
    
    # Override in subclasses
    handles: tuple = ()  # MIME types or file extensions
    name: str = ""
    version: str = "1.0.0"
    
    def __init__(self):
        if not self.name:
            self.name = self.__class__.__name__.lower()
    
    def can_handle(self, path: Path) -> bool:
        """Check if this extractor can handle the given file."""
        if not path.exists():
            return False
            
        # Check by MIME type
        mime_type, _ = mimetypes.guess_type(str(path))
        if mime_type and mime_type in self.handles:
            return True
            
        # Check by extension
        if path.suffix.lower() in self.handles:
            return True
            
        return False
    
    def sniff(self, path: Path) -> float:
        """Return confidence score (0.0-1.0) for this file."""
        if not self.can_handle(path):
            return 0.0
        return self._sniff_confidence(path)
    
    @abstractmethod
    def _sniff_confidence(self, path: Path) -> float:
        """Internal method to determine confidence score."""
        pass
    
    @abstractmethod
    def extract(self, path: Path) -> ExtractionResult:
        """Extract metadata from the file."""
        pass
    
    def _get_file_stats(self, path: Path) -> Dict[str, Any]:
        """Get basic file statistics."""
        stat = path.stat()
        mime_type, _ = mimetypes.guess_type(str(path))
        
        # Calculate checksum
        with open(path, 'rb') as f:
            content = f.read()
            sha256 = hashlib.sha256(content).hexdigest()
        
        return {
            "dcterms:title": path.name,
            "dcterms:identifier": f"bl:file:{sha256}",
            "dcterms:format": mime_type or "application/octet-stream",
            "dcterms:extent": str(stat.st_size),
            "dcterms:created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
            "dcterms:modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "bl:checksum": sha256,
            "bl:checksumAlgorithm": "sha256",
        }
    
    def _extract_path_keywords(self, path: Path) -> List[str]:
        """Extract keywords from file path."""
        keywords = []
        
        # Split path components
        for part in path.parts:
            if part in ('.', '..', ''):
                continue
                
            # Clean and split on common separators
            clean_part = part.replace('_', ' ').replace('-', ' ')
            keywords.extend(clean_part.split())
        
        # Remove common words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        keywords = [kw.lower() for kw in keywords if kw.lower() not in stop_words and len(kw) > 2]
        
        return keywords
    
    def _extract_filename_metadata(self, path: Path) -> Dict[str, Any]:
        """Extract metadata from filename patterns."""
        filename = path.stem
        metadata = {}
        
        # Date patterns (YYYY-MM-DD, YYYYMMDD, etc.)
        import re
        date_patterns = [
            r'(\d{4})-(\d{2})-(\d{2})',  # YYYY-MM-DD
            r'(\d{4})(\d{2})(\d{2})',    # YYYYMMDD
            r'(\d{2})-(\d{2})-(\d{4})',  # MM-DD-YYYY
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, filename)
            if match:
                groups = match.groups()
                if len(groups) == 3:
                    try:
                        if len(groups[0]) == 4:  # YYYY format
                            year, month, day = groups
                        else:  # MM-DD-YYYY format
                            month, day, year = groups
                        metadata["dcterms:created"] = f"{year}-{month.zfill(2)}-{day.zfill(2)}"
                        break
                    except (ValueError, IndexError):
                        continue
        
        # Version patterns (v1.0, version-2.1, etc.)
        version_match = re.search(r'[vV](\d+(?:\.\d+)*)', filename)
        if version_match:
            metadata["dcterms:hasVersion"] = version_match.group(1)
        
        # Sensor/device IDs
        sensor_match = re.search(r'(sensor|device|unit)[-_]?(\w+)', filename, re.IGNORECASE)
        if sensor_match:
            metadata["bl:sensorId"] = sensor_match.group(2)
        
        return metadata
