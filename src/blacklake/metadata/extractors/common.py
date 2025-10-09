"""Common metadata extractor for basic file information."""

from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime

from .base import Extractor, ExtractionResult


class CommonExtractor(Extractor):
    """Extractor for common file metadata."""
    
    handles = ("*",)  # Handles all files
    name = "common"
    
    def _sniff_confidence(self, path: Path) -> float:
        """Always confident for basic file info."""
        return 1.0
    
    def extract(self, path: Path) -> ExtractionResult:
        """Extract basic file metadata."""
        errors = []
        metadata = {}
        
        try:
            # Get basic file stats
            metadata.update(self._get_file_stats(path))
            
            # Extract path keywords
            keywords = self._extract_path_keywords(path)
            if keywords:
                metadata["dcterms:subject"] = keywords
            
            # Extract filename metadata
            filename_metadata = self._extract_filename_metadata(path)
            metadata.update(filename_metadata)
            
            # Add file type classification
            metadata["bl:fileType"] = self._classify_file_type(path)
            
        except Exception as e:
            errors.append(f"Error extracting common metadata: {e}")
        
        return ExtractionResult(
            metadata=metadata,
            confidence=1.0,
            extractor_name=self.name,
            extraction_time=datetime.utcnow(),
            errors=errors,
        )
    
    def _classify_file_type(self, path: Path) -> str:
        """Classify file type based on extension and content."""
        suffix = path.suffix.lower()
        
        # Text files
        if suffix in {'.txt', '.md', '.rst', '.log'}:
            return "text"
        elif suffix in {'.py', '.js', '.java', '.cpp', '.c', '.h'}:
            return "code"
        elif suffix in {'.json', '.xml', '.yaml', '.yml', '.toml'}:
            return "structured"
        elif suffix in {'.csv', '.tsv'}:
            return "tabular"
        elif suffix in {'.pdf'}:
            return "document"
        elif suffix in {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff'}:
            return "image"
        elif suffix in {'.mp4', '.avi', '.mov', '.mkv', '.webm'}:
            return "video"
        elif suffix in {'.mp3', '.wav', '.flac', '.aac'}:
            return "audio"
        elif suffix in {'.zip', '.tar', '.gz', '.7z'}:
            return "archive"
        elif suffix in {'.parquet', '.feather'}:
            return "tabular"
        elif suffix in {'.shp', '.geojson', '.kml', '.gpkg'}:
            return "geospatial"
        else:
            return "unknown"
