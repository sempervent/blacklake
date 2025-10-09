"""Metadata extractors for automatic metadata generation."""

from .base import Extractor, ExtractionResult
from .common import CommonExtractor
from .text import TextExtractor, PDFExtractor
from .media import ImageExtractor, VideoExtractor, AudioExtractor
from .tabular import ParquetExtractor, CSVExtractor
from .geo import GeoExtractor
from .registry import ExtractorRegistry

__all__ = [
    "Extractor",
    "ExtractionResult", 
    "CommonExtractor",
    "TextExtractor",
    "PDFExtractor",
    "ImageExtractor",
    "VideoExtractor",
    "AudioExtractor",
    "ParquetExtractor",
    "CSVExtractor",
    "GeoExtractor",
    "ExtractorRegistry",
]
