"""Geospatial data metadata extractors."""

from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime

from .base import Extractor, ExtractionResult


class GeoExtractor(Extractor):
    """Extractor for geospatial files."""
    
    handles = (".shp", ".geojson", ".kml", ".gpkg", ".gdb", ".geopackage",
               "application/geo+json", "application/vnd.google-earth.kml+xml")
    name = "geo"
    
    def _sniff_confidence(self, path: Path) -> float:
        """Check if file is a valid geospatial file."""
        try:
            suffix = path.suffix.lower()
            if suffix in {'.shp', '.geojson', '.kml', '.gpkg', '.gdb'}:
                return 1.0
            
            # Check file content for GeoJSON
            if suffix == '.json':
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read(1024)
                    if '"type"' in content and '"geometry"' in content:
                        return 0.9
        except (PermissionError, FileNotFoundError, UnicodeDecodeError):
            pass
        return 0.0
    
    def extract(self, path: Path) -> ExtractionResult:
        """Extract geospatial metadata."""
        errors = []
        metadata = {}
        
        try:
            # Basic file stats
            metadata.update(self._get_file_stats(path))
            
            # Try to extract geospatial metadata
            try:
                import geopandas as gpd
                import fiona
                
                # Read geospatial file
                gdf = gpd.read_file(str(path))
                
                # Basic geometry info
                metadata.update({
                    "bl:featureCount": len(gdf),
                    "bl:geometryType": str(gdf.geometry.geom_type.iloc[0]) if len(gdf) > 0 else "unknown",
                    "bl:columnCount": len(gdf.columns),
                    "bl:columns": list(gdf.columns),
                })
                
                # CRS information
                if gdf.crs:
                    metadata.update({
                        "bl:crs": str(gdf.crs),
                        "bl:crsName": gdf.crs.name if hasattr(gdf.crs, 'name') else None,
                        "bl:crsAuth": gdf.crs.to_authority()[0] if gdf.crs.to_authority() else None,
                        "bl:crsCode": gdf.crs.to_authority()[1] if gdf.crs.to_authority() else None,
                    })
                
                # Bounding box
                if len(gdf) > 0:
                    bounds = gdf.total_bounds
                    metadata.update({
                        "bl:bbox": {
                            "minx": float(bounds[0]),
                            "miny": float(bounds[1]),
                            "maxx": float(bounds[2]),
                            "maxy": float(bounds[3]),
                        },
                        "bl:center": {
                            "x": float((bounds[0] + bounds[2]) / 2),
                            "y": float((bounds[1] + bounds[3]) / 2),
                        }
                    })
                
                # Geometry analysis
                if len(gdf) > 0:
                    geom_types = gdf.geometry.geom_type.value_counts().to_dict()
                    metadata["bl:geometryTypes"] = {str(k): int(v) for k, v in geom_types.items()}
                    
                    # Area and length statistics
                    if gdf.geometry.geom_type.iloc[0] in ['Polygon', 'MultiPolygon']:
                        areas = gdf.geometry.area
                        metadata["bl:areaStats"] = {
                            "min": float(areas.min()),
                            "max": float(areas.max()),
                            "mean": float(areas.mean()),
                            "total": float(areas.sum()),
                        }
                    elif gdf.geometry.geom_type.iloc[0] in ['LineString', 'MultiLineString']:
                        lengths = gdf.geometry.length
                        metadata["bl:lengthStats"] = {
                            "min": float(lengths.min()),
                            "max": float(lengths.max()),
                            "mean": float(lengths.mean()),
                            "total": float(lengths.sum()),
                        }
                
                # Attribute analysis
                if len(gdf) > 0:
                    attr_analysis = {}
                    for col in gdf.columns:
                        if col != 'geometry':
                            col_data = gdf[col].dropna()
                            if len(col_data) > 0:
                                if gdf[col].dtype in ['object', 'string']:
                                    # String analysis
                                    unique_values = col_data.nunique()
                                    attr_analysis[col] = {
                                        "type": "string",
                                        "uniqueCount": int(unique_values),
                                        "sampleValues": col_data.head(5).tolist(),
                                    }
                                elif gdf[col].dtype in ['int64', 'float64']:
                                    # Numeric analysis
                                    attr_analysis[col] = {
                                        "type": "numeric",
                                        "min": float(col_data.min()),
                                        "max": float(col_data.max()),
                                        "mean": float(col_data.mean()),
                                    }
                    
                    if attr_analysis:
                        metadata["bl:attributeAnalysis"] = attr_analysis
                
            except ImportError:
                errors.append("geopandas not available for geospatial extraction")
            except Exception as e:
                errors.append(f"Error reading geospatial file: {e}")
            
        except Exception as e:
            errors.append(f"Error extracting geospatial metadata: {e}")
        
        return ExtractionResult(
            metadata=metadata,
            confidence=0.9,
            extractor_name=self.name,
            extraction_time=datetime.utcnow(),
            errors=errors,
        )
