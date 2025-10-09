"""Tabular data metadata extractors."""

from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime

from .base import Extractor, ExtractionResult


class ParquetExtractor(Extractor):
    """Extractor for Parquet files."""
    
    handles = (".parquet", "application/parquet", "application/x-parquet")
    name = "parquet"
    
    def _sniff_confidence(self, path: Path) -> float:
        """Check if file is a valid Parquet file."""
        try:
            with open(path, 'rb') as f:
                header = f.read(4)
                return 1.0 if header == b'PAR1' else 0.0
        except (PermissionError, FileNotFoundError):
            return 0.0
    
    def extract(self, path: Path) -> ExtractionResult:
        """Extract Parquet metadata."""
        errors = []
        metadata = {}
        
        try:
            # Basic file stats
            metadata.update(self._get_file_stats(path))
            
            # Try to extract Parquet metadata
            try:
                import pyarrow.parquet as pq
                
                with pq.ParquetFile(str(path)) as parquet_file:
                    # Schema information
                    schema = parquet_file.schema
                    columns = []
                    for field in schema:
                        columns.append({
                            "name": field.name,
                            "type": str(field.type),
                            "nullable": field.nullable,
                        })
                    
                    metadata.update({
                        "bl:columnCount": len(columns),
                        "bl:columns": columns,
                        "bl:rowCount": parquet_file.metadata.num_rows,
                        "bl:fileSize": parquet_file.metadata.serialized_size,
                    })
                    
                    # Check for geospatial data
                    geo_columns = self._detect_geospatial_columns(columns)
                    if geo_columns:
                        metadata["bl:hasGeospatialData"] = True
                        metadata["bl:geospatialColumns"] = geo_columns
                    
                    # Sample data for analysis
                    try:
                        sample_df = parquet_file.read_row_group(0).to_pandas()
                        if len(sample_df) > 0:
                            # Data type analysis
                            data_types = {}
                            for col in sample_df.columns:
                                data_types[col] = str(sample_df[col].dtype)
                            metadata["bl:dataTypes"] = data_types
                            
                            # Value ranges for numeric columns
                            numeric_ranges = {}
                            for col in sample_df.select_dtypes(include=['number']).columns:
                                col_data = sample_df[col].dropna()
                                if len(col_data) > 0:
                                    numeric_ranges[col] = {
                                        "min": float(col_data.min()),
                                        "max": float(col_data.max()),
                                        "mean": float(col_data.mean()),
                                    }
                            if numeric_ranges:
                                metadata["bl:numericRanges"] = numeric_ranges
                    
                    except Exception as e:
                        errors.append(f"Error analyzing sample data: {e}")
                
            except ImportError:
                errors.append("pyarrow not available for Parquet extraction")
            except Exception as e:
                errors.append(f"Error reading Parquet file: {e}")
            
        except Exception as e:
            errors.append(f"Error extracting Parquet metadata: {e}")
        
        return ExtractionResult(
            metadata=metadata,
            confidence=0.9,
            extractor_name=self.name,
            extraction_time=datetime.utcnow(),
            errors=errors,
        )
    
    def _detect_geospatial_columns(self, columns: List[Dict]) -> List[str]:
        """Detect geospatial columns by name and type."""
        geo_columns = []
        
        # Common geospatial column names
        geo_names = {
            'lat', 'latitude', 'lng', 'longitude', 'lon', 'lng', 'x', 'y',
            'geometry', 'geom', 'shape', 'bounds', 'bbox', 'extent'
        }
        
        for col in columns:
            col_name = col['name'].lower()
            col_type = str(col['type']).lower()
            
            # Check by name
            if any(geo_name in col_name for geo_name in geo_names):
                geo_columns.append(col['name'])
            # Check by type (geometry types)
            elif 'geometry' in col_type or 'point' in col_type or 'polygon' in col_type:
                geo_columns.append(col['name'])
        
        return geo_columns


class CSVExtractor(Extractor):
    """Extractor for CSV files."""
    
    handles = (".csv", ".tsv", "text/csv", "text/tab-separated-values")
    name = "csv"
    
    def _sniff_confidence(self, path: Path) -> float:
        """Check if file looks like CSV."""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                first_line = f.readline()
                # Check for common CSV patterns
                if ',' in first_line or '\t' in first_line:
                    return 1.0
        except (UnicodeDecodeError, PermissionError, FileNotFoundError):
            pass
        return 0.0
    
    def extract(self, path: Path) -> ExtractionResult:
        """Extract CSV metadata."""
        errors = []
        metadata = {}
        
        try:
            # Basic file stats
            metadata.update(self._get_file_stats(path))
            
            # Try to extract CSV metadata
            try:
                import pandas as pd
                
                # Read CSV with error handling
                try:
                    df = pd.read_csv(path, nrows=1000)  # Read first 1000 rows for analysis
                except Exception:
                    # Try with different separators
                    df = pd.read_csv(path, sep='\t', nrows=1000)
                
                # Basic info
                metadata.update({
                    "bl:columnCount": len(df.columns),
                    "bl:rowCount": len(df),
                    "bl:columns": list(df.columns),
                })
                
                # Data type analysis
                data_types = {}
                for col in df.columns:
                    data_types[col] = str(df[col].dtype)
                metadata["bl:dataTypes"] = data_types
                
                # Check for geospatial data
                geo_columns = self._detect_geospatial_columns(df.columns)
                if geo_columns:
                    metadata["bl:hasGeospatialData"] = True
                    metadata["bl:geospatialColumns"] = geo_columns
                
                # Value analysis for numeric columns
                numeric_analysis = {}
                for col in df.select_dtypes(include=['number']).columns:
                    col_data = df[col].dropna()
                    if len(col_data) > 0:
                        numeric_analysis[col] = {
                            "min": float(col_data.min()),
                            "max": float(col_data.max()),
                            "mean": float(col_data.mean()),
                            "std": float(col_data.std()),
                        }
                if numeric_analysis:
                    metadata["bl:numericAnalysis"] = numeric_analysis
                
                # Missing value analysis
                missing_analysis = {}
                for col in df.columns:
                    missing_count = df[col].isnull().sum()
                    if missing_count > 0:
                        missing_analysis[col] = int(missing_count)
                if missing_analysis:
                    metadata["bl:missingValues"] = missing_analysis
                
            except ImportError:
                errors.append("pandas not available for CSV extraction")
            except Exception as e:
                errors.append(f"Error reading CSV file: {e}")
            
        except Exception as e:
            errors.append(f"Error extracting CSV metadata: {e}")
        
        return ExtractionResult(
            metadata=metadata,
            confidence=0.8,
            extractor_name=self.name,
            extraction_time=datetime.utcnow(),
            errors=errors,
        )
    
    def _detect_geospatial_columns(self, columns: List[str]) -> List[str]:
        """Detect geospatial columns by name."""
        geo_columns = []
        
        # Common geospatial column names
        geo_names = {
            'lat', 'latitude', 'lng', 'longitude', 'lon', 'lng', 'x', 'y',
            'geometry', 'geom', 'shape', 'bounds', 'bbox', 'extent'
        }
        
        for col in columns:
            col_name = col.lower()
            if any(geo_name in col_name for geo_name in geo_names):
                geo_columns.append(col)
        
        return geo_columns
