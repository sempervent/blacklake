"""Text and PDF metadata extractors."""

from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime
import re

from .base import Extractor, ExtractionResult


class TextExtractor(Extractor):
    """Extractor for plain text files."""
    
    handles = (".txt", ".md", ".rst", ".log", "text/plain")
    name = "text"
    
    def _sniff_confidence(self, path: Path) -> float:
        """Check if file is readable text."""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                f.read(1024)  # Read first 1KB
            return 1.0
        except (UnicodeDecodeError, PermissionError):
            return 0.0
    
    def extract(self, path: Path) -> ExtractionResult:
        """Extract text metadata."""
        errors = []
        metadata = {}
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Basic stats
            metadata.update(self._get_file_stats(path))
            
            # Text analysis
            lines = content.splitlines()
            words = content.split()
            
            metadata.update({
                "bl:lineCount": len(lines),
                "bl:wordCount": len(words),
                "bl:characterCount": len(content),
            })
            
            # Extract title from first line or filename
            title = self._extract_title(content, path)
            if title:
                metadata["dcterms:title"] = title
            
            # Extract keywords using simple heuristics
            keywords = self._extract_keywords(content)
            if keywords:
                metadata["dcterms:subject"] = keywords
            
            # Language detection (simple)
            language = self._detect_language(content)
            if language:
                metadata["dcterms:language"] = language
            
            # Extract dates from content
            dates = self._extract_dates(content)
            if dates:
                metadata["dcterms:temporal"] = dates
            
        except Exception as e:
            errors.append(f"Error extracting text metadata: {e}")
        
        return ExtractionResult(
            metadata=metadata,
            confidence=0.9,
            extractor_name=self.name,
            extraction_time=datetime.utcnow(),
            errors=errors,
        )
    
    def _extract_title(self, content: str, path: Path) -> str:
        """Extract title from content or filename."""
        lines = content.splitlines()
        
        # Look for title in first few lines
        for line in lines[:5]:
            line = line.strip()
            if line and len(line) > 10 and len(line) < 100:
                # Remove common prefixes
                title = re.sub(r'^#+\s*', '', line)  # Remove markdown headers
                title = re.sub(r'^title:\s*', '', title, flags=re.IGNORECASE)
                if title:
                    return title
        
        # Fall back to filename
        return path.stem.replace('_', ' ').replace('-', ' ')
    
    def _extract_keywords(self, content: str) -> List[str]:
        """Extract keywords using simple frequency analysis."""
        # Convert to lowercase and split into words
        words = re.findall(r'\b[a-zA-Z]{3,}\b', content.lower())
        
        # Count word frequency
        word_count = {}
        for word in words:
            word_count[word] = word_count.get(word, 0) + 1
        
        # Filter out common stop words
        stop_words = {
            'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by',
            'this', 'that', 'these', 'those', 'is', 'are', 'was', 'were', 'be', 'been',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should'
        }
        
        # Get top keywords
        keywords = [
            word for word, count in sorted(word_count.items(), key=lambda x: x[1], reverse=True)
            if word not in stop_words and count > 1
        ][:10]
        
        return keywords
    
    def _detect_language(self, content: str) -> str:
        """Simple language detection."""
        # Check for common patterns
        if re.search(r'\b(the|and|or|but|in|on|at|to|for|of|with|by)\b', content.lower()):
            return "en"
        elif re.search(r'\b(der|die|das|und|oder|aber|in|auf|zu|für|von|mit|bei)\b', content.lower()):
            return "de"
        elif re.search(r'\b(le|la|les|et|ou|mais|dans|sur|à|pour|de|avec|par)\b', content.lower()):
            return "fr"
        elif re.search(r'\b(el|la|los|las|y|o|pero|en|sobre|a|para|de|con|por)\b', content.lower()):
            return "es"
        else:
            return "unknown"
    
    def _extract_dates(self, content: str) -> List[str]:
        """Extract dates from content."""
        date_patterns = [
            r'\b(\d{4})-(\d{2})-(\d{2})\b',  # YYYY-MM-DD
            r'\b(\d{2})/(\d{2})/(\d{4})\b',   # MM/DD/YYYY
            r'\b(\d{1,2})\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+(\d{4})\b',  # DD Mon YYYY
        ]
        
        dates = []
        for pattern in date_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                if len(match) == 3:
                    try:
                        if match[1] in ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                                      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']:
                            # DD Mon YYYY format
                            day, month, year = match
                            month_num = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                                        'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'].index(month) + 1
                            dates.append(f"{year}-{month_num:02d}-{int(day):02d}")
                        else:
                            # YYYY-MM-DD or MM/DD/YYYY format
                            if len(match[0]) == 4:  # YYYY-MM-DD
                                dates.append(f"{match[0]}-{match[1]}-{match[2]}")
                            else:  # MM/DD/YYYY
                                dates.append(f"{match[2]}-{match[0]}-{match[1]}")
                    except (ValueError, IndexError):
                        continue
        
        return list(set(dates))  # Remove duplicates


class PDFExtractor(Extractor):
    """Extractor for PDF files."""
    
    handles = (".pdf", "application/pdf")
    name = "pdf"
    
    def _sniff_confidence(self, path: Path) -> float:
        """Check if file is a valid PDF."""
        try:
            with open(path, 'rb') as f:
                header = f.read(4)
                return 1.0 if header == b'%PDF' else 0.0
        except (PermissionError, FileNotFoundError):
            return 0.0
    
    def extract(self, path: Path) -> ExtractionResult:
        """Extract PDF metadata."""
        errors = []
        metadata = {}
        
        try:
            # Basic file stats
            metadata.update(self._get_file_stats(path))
            
            # Try to extract PDF metadata
            try:
                import PyPDF2
                with open(path, 'rb') as f:
                    pdf_reader = PyPDF2.PdfReader(f)
                    
                    # Get PDF info
                    if pdf_reader.metadata:
                        pdf_info = pdf_reader.metadata
                        if pdf_info.title:
                            metadata["dcterms:title"] = pdf_info.title
                        if pdf_info.author:
                            metadata["dcterms:creator"] = pdf_info.author
                        if pdf_info.subject:
                            metadata["dcterms:description"] = pdf_info.subject
                        if pdf_info.creator:
                            metadata["dcterms:publisher"] = pdf_info.creator
                    
                    # Page count
                    metadata["bl:pageCount"] = len(pdf_reader.pages)
                    
            except ImportError:
                errors.append("PyPDF2 not available for PDF extraction")
            except Exception as e:
                errors.append(f"Error reading PDF: {e}")
            
            # Extract text for keyword analysis (if possible)
            try:
                import PyPDF2
                with open(path, 'rb') as f:
                    pdf_reader = PyPDF2.PdfReader(f)
                    text = ""
                    for page in pdf_reader.pages[:5]:  # First 5 pages only
                        text += page.extract_text()
                    
                    if text:
                        # Extract keywords from text
                        keywords = self._extract_keywords(text)
                        if keywords:
                            metadata["dcterms:subject"] = keywords
                        
                        # Word count
                        words = text.split()
                        metadata["bl:wordCount"] = len(words)
                        
            except Exception as e:
                errors.append(f"Error extracting PDF text: {e}")
            
        except Exception as e:
            errors.append(f"Error extracting PDF metadata: {e}")
        
        return ExtractionResult(
            metadata=metadata,
            confidence=0.8,
            extractor_name=self.name,
            extraction_time=datetime.utcnow(),
            errors=errors,
        )
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from PDF text."""
        # Use the same keyword extraction as TextExtractor
        text_extractor = TextExtractor()
        return text_extractor._extract_keywords(text)
