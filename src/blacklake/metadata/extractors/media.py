"""Media file metadata extractors."""

from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime

from .base import Extractor, ExtractionResult


class ImageExtractor(Extractor):
    """Extractor for image files."""
    
    handles = (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".webp", 
               "image/jpeg", "image/png", "image/gif", "image/bmp", "image/tiff")
    name = "image"
    
    def _sniff_confidence(self, path: Path) -> float:
        """Check if file is a valid image."""
        try:
            with open(path, 'rb') as f:
                header = f.read(16)
                # Check for common image file signatures
                if (header.startswith(b'\xff\xd8\xff') or  # JPEG
                    header.startswith(b'\x89PNG') or       # PNG
                    header.startswith(b'GIF8') or          # GIF
                    header.startswith(b'BM') or            # BMP
                    header.startswith(b'II*\x00') or       # TIFF
                    header.startswith(b'MM\x00*')):        # TIFF
                    return 1.0
        except (PermissionError, FileNotFoundError):
            pass
        return 0.0
    
    def extract(self, path: Path) -> ExtractionResult:
        """Extract image metadata."""
        errors = []
        metadata = {}
        
        try:
            # Basic file stats
            metadata.update(self._get_file_stats(path))
            
            # Try to extract image metadata
            try:
                from PIL import Image
                with Image.open(path) as img:
                    # Basic image info
                    metadata.update({
                        "bl:width": img.width,
                        "bl:height": img.height,
                        "bl:mode": img.mode,
                        "bl:format": img.format,
                    })
                    
                    # EXIF data
                    if hasattr(img, '_getexif') and img._getexif():
                        exif = img._getexif()
                        if exif:
                            exif_data = self._parse_exif(exif)
                            metadata.update(exif_data)
                    
            except ImportError:
                errors.append("PIL not available for image extraction")
            except Exception as e:
                errors.append(f"Error reading image: {e}")
            
        except Exception as e:
            errors.append(f"Error extracting image metadata: {e}")
        
        return ExtractionResult(
            metadata=metadata,
            confidence=0.9,
            extractor_name=self.name,
            extraction_time=datetime.utcnow(),
            errors=errors,
        )
    
    def _parse_exif(self, exif: Dict) -> Dict[str, Any]:
        """Parse EXIF data."""
        metadata = {}
        
        # Common EXIF tags
        exif_tags = {
            271: "dcterms:publisher",  # Make
            272: "dcterms:creator",    # Model
            306: "dcterms:created",    # DateTime
            315: "dcterms:creator",    # Artist
            33432: "dcterms:description",  # Copyright
        }
        
        for tag_id, field_name in exif_tags.items():
            if tag_id in exif:
                value = exif[tag_id]
                if isinstance(value, bytes):
                    value = value.decode('utf-8', errors='ignore')
                metadata[field_name] = str(value)
        
        return metadata


class VideoExtractor(Extractor):
    """Extractor for video files."""
    
    handles = (".mp4", ".avi", ".mov", ".mkv", ".webm", ".flv", ".wmv",
               "video/mp4", "video/avi", "video/quicktime", "video/x-matroska")
    name = "video"
    
    def _sniff_confidence(self, path: Path) -> float:
        """Check if file is a valid video."""
        try:
            with open(path, 'rb') as f:
                header = f.read(16)
                # Check for common video file signatures
                if (header.startswith(b'\x00\x00\x00\x20ftypmp41') or  # MP4
                    header.startswith(b'RIFF') or                       # AVI
                    header.startswith(b'\x00\x00\x00\x14ftypqt') or     # MOV
                    header.startswith(b'\x1a\x45\xdf\xa3')):            # MKV
                    return 1.0
        except (PermissionError, FileNotFoundError):
            pass
        return 0.0
    
    def extract(self, path: Path) -> ExtractionResult:
        """Extract video metadata."""
        errors = []
        metadata = {}
        
        try:
            # Basic file stats
            metadata.update(self._get_file_stats(path))
            
            # Try to extract video metadata using ffprobe
            try:
                import subprocess
                import json
                
                # Run ffprobe to get video info
                cmd = [
                    'ffprobe', '-v', 'quiet', '-print_format', 'json',
                    '-show_format', '-show_streams', str(path)
                ]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                
                if result.returncode == 0:
                    probe_data = json.loads(result.stdout)
                    
                    # Extract format info
                    if 'format' in probe_data:
                        format_info = probe_data['format']
                        metadata.update({
                            "bl:duration": float(format_info.get('duration', 0)),
                            "bl:bitrate": int(format_info.get('bit_rate', 0)),
                            "bl:format": format_info.get('format_name', ''),
                        })
                    
                    # Extract stream info
                    if 'streams' in probe_data:
                        for stream in probe_data['streams']:
                            if stream.get('codec_type') == 'video':
                                metadata.update({
                                    "bl:width": stream.get('width'),
                                    "bl:height": stream.get('height'),
                                    "bl:codec": stream.get('codec_name'),
                                    "bl:fps": eval(stream.get('r_frame_rate', '0/1')),
                                })
                                break
                
            except (ImportError, subprocess.TimeoutExpired, FileNotFoundError):
                errors.append("ffprobe not available for video extraction")
            except Exception as e:
                errors.append(f"Error extracting video metadata: {e}")
            
        except Exception as e:
            errors.append(f"Error extracting video metadata: {e}")
        
        return ExtractionResult(
            metadata=metadata,
            confidence=0.8,
            extractor_name=self.name,
            extraction_time=datetime.utcnow(),
            errors=errors,
        )


class AudioExtractor(Extractor):
    """Extractor for audio files."""
    
    handles = (".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a",
               "audio/mpeg", "audio/wav", "audio/flac", "audio/aac", "audio/ogg")
    name = "audio"
    
    def _sniff_confidence(self, path: Path) -> float:
        """Check if file is a valid audio file."""
        try:
            with open(path, 'rb') as f:
                header = f.read(16)
                # Check for common audio file signatures
                if (header.startswith(b'ID3') or                    # MP3
                    header.startswith(b'RIFF') or                  # WAV
                    header.startswith(b'fLaC') or                  # FLAC
                    header.startswith(b'\xff\xf1') or             # AAC
                    header.startswith(b'OggS')):                   # OGG
                    return 1.0
        except (PermissionError, FileNotFoundError):
            pass
        return 0.0
    
    def extract(self, path: Path) -> ExtractionResult:
        """Extract audio metadata."""
        errors = []
        metadata = {}
        
        try:
            # Basic file stats
            metadata.update(self._get_file_stats(path))
            
            # Try to extract audio metadata
            try:
                import mutagen
                audio_file = mutagen.File(str(path))
                
                if audio_file:
                    # Basic audio info
                    metadata.update({
                        "bl:duration": float(audio_file.info.length) if hasattr(audio_file.info, 'length') else None,
                        "bl:bitrate": audio_file.info.bitrate if hasattr(audio_file.info, 'bitrate') else None,
                        "bl:format": audio_file.mime[0] if audio_file.mime else None,
                    })
                    
                    # ID3 tags
                    if hasattr(audio_file, 'tags') and audio_file.tags:
                        tags = audio_file.tags
                        if 'TIT2' in tags:  # Title
                            metadata["dcterms:title"] = str(tags['TIT2'][0])
                        if 'TPE1' in tags:  # Artist
                            metadata["dcterms:creator"] = str(tags['TPE1'][0])
                        if 'TALB' in tags:  # Album
                            metadata["dcterms:isPartOf"] = str(tags['TALB'][0])
                        if 'TYER' in tags:  # Year
                            metadata["dcterms:created"] = str(tags['TYER'][0])
                        if 'TCON' in tags:  # Genre
                            metadata["dcterms:subject"] = [str(tags['TCON'][0])]
                
            except ImportError:
                errors.append("mutagen not available for audio extraction")
            except Exception as e:
                errors.append(f"Error extracting audio metadata: {e}")
            
        except Exception as e:
            errors.append(f"Error extracting audio metadata: {e}")
        
        return ExtractionResult(
            metadata=metadata,
            confidence=0.8,
            extractor_name=self.name,
            extraction_time=datetime.utcnow(),
            errors=errors,
        )
