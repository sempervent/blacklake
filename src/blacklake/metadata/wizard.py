"""Progressive TUI wizard for metadata editing."""

from pathlib import Path
from typing import Dict, Any, List, Optional
import json
from datetime import datetime

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import (
    Header, Footer, Static, Input, TextArea, Button, 
    DataTable, Label, Select, Checkbox
)
from textual.screen import Screen
from textual.binding import Binding

from .extractors import registry
from .templates import TemplateManager, LLMEnricher


class MetadataWizard(App):
    """TUI wizard for metadata editing."""
    
    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("ctrl+s", "save", "Save"),
        Binding("ctrl+r", "refresh", "Refresh"),
        Binding("ctrl+l", "llm_enrich", "LLM Enrich"),
    ]
    
    def __init__(self, file_path: Path, metadata: Optional[Dict[str, Any]] = None):
        super().__init__()
        self.file_path = file_path
        self.metadata = metadata or {}
        self.template_manager = TemplateManager(file_path.parent)
        self.llm_enricher = LLMEnricher()
        self.extraction_results = []
    
    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header()
        yield Container(
            Horizontal(
                Vertical(
                    Static("File Preview", id="preview-title"),
                    Static(id="file-preview"),
                    Static("Extracted Facts", id="facts-title"),
                    Static(id="extracted-facts"),
                ),
                Vertical(
                    Static("Metadata Editor", id="editor-title"),
                    Static(id="metadata-editor"),
                    Static("SHACL Validation", id="validation-title"),
                    Static(id="validation-status"),
                ),
            ),
            id="main-container"
        )
        yield Footer()
    
    def on_mount(self) -> None:
        """Called when app starts."""
        self.title = f"Blacklake Metadata Wizard - {self.file_path.name}"
        self._load_file_preview()
        self._extract_metadata()
        self._load_metadata_editor()
        self._validate_metadata()
    
    def _load_file_preview(self) -> None:
        """Load file preview."""
        try:
            # Get file stats
            stat = self.file_path.stat()
            preview_text = f"""
File: {self.file_path.name}
Path: {self.file_path}
Size: {stat.st_size:,} bytes
Modified: {datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')}
Type: {self.file_path.suffix or 'unknown'}
"""
            
            # Add content preview
            try:
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    content = f.read(500)
                    preview_text += f"\nContent Preview:\n{content}..."
            except (UnicodeDecodeError, PermissionError):
                preview_text += "\nContent: Binary file (preview not available)"
            
            self.query_one("#file-preview", Static).update(preview_text)
            
        except Exception as e:
            self.query_one("#file-preview", Static).update(f"Error loading file: {e}")
    
    def _extract_metadata(self) -> None:
        """Extract metadata using available extractors."""
        try:
            # Get extraction results
            self.extraction_results = registry.extract_metadata(self.file_path)
            
            # Display results
            facts_text = "Extraction Results:\n\n"
            for result in self.extraction_results:
                facts_text += f"Extractor: {result.extractor_name}\n"
                facts_text += f"Confidence: {result.confidence:.2f}\n"
                facts_text += f"Errors: {len(result.errors)}\n"
                if result.errors:
                    facts_text += f"  {', '.join(result.errors)}\n"
                facts_text += "\n"
            
            self.query_one("#extracted-facts", Static).update(facts_text)
            
        except Exception as e:
            self.query_one("#extracted-facts", Static).update(f"Error extracting metadata: {e}")
    
    def _load_metadata_editor(self) -> None:
        """Load metadata editor."""
        try:
            # Get template
            template = self.template_manager.get_template_for_file(self.file_path)
            
            # Apply inheritance
            inherited = self.template_manager.apply_inheritance(self.file_path, self.metadata)
            
            # Merge with template
            merged = self._merge_metadata(template, inherited)
            
            # Display editor
            editor_text = "Metadata Fields:\n\n"
            for key, value in merged.items():
                if key.startswith("bl:"):
                    continue
                editor_text += f"{key}: {value}\n"
            
            self.query_one("#metadata-editor", Static).update(editor_text)
            
        except Exception as e:
            self.query_one("#metadata-editor", Static).update(f"Error loading editor: {e}")
    
    def _validate_metadata(self) -> None:
        """Validate metadata against SHACL."""
        try:
            # Simple validation
            errors = []
            warnings = []
            
            # Check required fields
            required_fields = ["dcterms:title", "dcterms:creator", "dcterms:created"]
            for field in required_fields:
                if field not in self.metadata:
                    errors.append(f"Missing required field: {field}")
            
            # Check field formats
            if "dcterms:created" in self.metadata:
                created = self.metadata["dcterms:created"]
                if not isinstance(created, str) or not created.startswith("20"):
                    warnings.append("dcterms:created should be in ISO format")
            
            # Display validation results
            validation_text = "Validation Results:\n\n"
            if errors:
                validation_text += "Errors:\n"
                for error in errors:
                    validation_text += f"  ❌ {error}\n"
            else:
                validation_text += "✅ No errors found\n"
            
            if warnings:
                validation_text += "\nWarnings:\n"
                for warning in warnings:
                    validation_text += f"  ⚠️ {warning}\n"
            
            self.query_one("#validation-status", Static).update(validation_text)
            
        except Exception as e:
            self.query_one("#validation-status", Static).update(f"Validation error: {e}")
    
    def _merge_metadata(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """Merge metadata dictionaries."""
        result = base.copy()
        for key, value in override.items():
            if key in result and isinstance(result[key], list) and isinstance(value, list):
                result[key] = result[key] + value
            else:
                result[key] = value
        return result
    
    def action_save(self) -> None:
        """Save metadata to sidecar file."""
        try:
            # Create sidecar path
            sidecar_path = self.file_path.with_suffix(self.file_path.suffix + ".jsonld")
            
            # Prepare metadata
            metadata = self.metadata.copy()
            metadata["@context"] = "../contexts/blacklake.context.jsonld"
            metadata["bl:modified"] = datetime.utcnow().isoformat()
            
            # Save to file
            with open(sidecar_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            self.notify(f"Metadata saved to {sidecar_path.name}")
            
        except Exception as e:
            self.notify(f"Error saving metadata: {e}", severity="error")
    
    def action_refresh(self) -> None:
        """Refresh the wizard."""
        self._load_file_preview()
        self._extract_metadata()
        self._load_metadata_editor()
        self._validate_metadata()
    
    def action_llm_enrich(self) -> None:
        """Enrich metadata using LLM."""
        try:
            # Extract content sample
            content_sample = self.llm_enricher.extract_content_sample(self.file_path)
            
            # Enrich metadata
            enrichment = self.llm_enricher.enrich_metadata(
                self.file_path, 
                self.metadata, 
                content_sample
            )
            
            # Merge enrichment
            self.metadata.update(enrichment)
            
            # Refresh display
            self._load_metadata_editor()
            self._validate_metadata()
            
            self.notify("Metadata enriched with LLM suggestions")
            
        except Exception as e:
            self.notify(f"Error enriching metadata: {e}", severity="error")


def run_wizard(file_path: Path, metadata: Optional[Dict[str, Any]] = None):
    """Run the metadata wizard for a file."""
    app = MetadataWizard(file_path, metadata)
    app.run()
