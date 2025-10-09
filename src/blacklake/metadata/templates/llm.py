"""LLM-assisted metadata enrichment."""

from pathlib import Path
from typing import Dict, Any, List, Optional
import json
import hashlib
from datetime import datetime


class LLMEnricher:
    """LLM-assisted metadata enrichment."""
    
    def __init__(self, model: str = "ollama:llama3", endpoint: Optional[str] = None):
        self.model = model
        self.endpoint = endpoint or self._get_default_endpoint()
    
    def _get_default_endpoint(self) -> str:
        """Get default LLM endpoint."""
        if self.model.startswith("ollama:"):
            return "http://localhost:11434/api/generate"
        elif self.model.startswith("openai:"):
            return "https://api.openai.com/v1/chat/completions"
        else:
            return "http://localhost:11434/api/generate"
    
    def enrich_metadata(self, file_path: Path, existing_metadata: Dict[str, Any], 
                       content_sample: Optional[str] = None) -> Dict[str, Any]:
        """Enrich metadata using LLM."""
        try:
            # Prepare context for LLM
            context = self._prepare_context(file_path, existing_metadata, content_sample)
            
            # Generate enrichment
            enrichment = self._call_llm(context)
            
            # Add provenance
            enrichment["bl:algo"] = f"llm/{self.model}@{self._get_model_hash()}"
            enrichment["dcterms:source"] = f"file://{file_path.absolute()}"
            enrichment["bl:enriched"] = datetime.utcnow().isoformat()
            
            return enrichment
            
        except Exception as e:
            return {"bl:enrichment_error": str(e)}
    
    def _prepare_context(self, file_path: Path, existing_metadata: Dict[str, Any], 
                        content_sample: Optional[str]) -> str:
        """Prepare context for LLM."""
        context_parts = []
        
        # File information
        context_parts.append(f"File: {file_path.name}")
        context_parts.append(f"Path: {file_path}")
        context_parts.append(f"Size: {file_path.stat().st_size} bytes")
        
        # Existing metadata
        if existing_metadata:
            context_parts.append("Existing metadata:")
            for key, value in existing_metadata.items():
                if key not in ["@context", "bl:confidence", "bl:extractor"]:
                    context_parts.append(f"  {key}: {value}")
        
        # Content sample
        if content_sample:
            context_parts.append(f"Content sample (first 1000 chars):")
            context_parts.append(content_sample[:1000])
        
        # Instructions
        context_parts.append("""
Please suggest metadata for this file. Focus on:
1. A descriptive title (dcterms:title)
2. A brief description (dcterms:description) 
3. Relevant keywords (dcterms:subject)
4. Any other relevant Dublin Core fields

Respond with JSON in this format:
{
  "dcterms:title": "suggested title",
  "dcterms:description": "suggested description", 
  "dcterms:subject": ["keyword1", "keyword2"],
  "bl:confidence": 0.8
}
""")
        
        return "\n".join(context_parts)
    
    def _call_llm(self, context: str) -> Dict[str, Any]:
        """Call the LLM with the context."""
        if self.model.startswith("ollama:"):
            return self._call_ollama(context)
        elif self.model.startswith("openai:"):
            return self._call_openai(context)
        else:
            return self._call_ollama(context)
    
    def _call_ollama(self, context: str) -> Dict[str, Any]:
        """Call Ollama API."""
        try:
            import requests
            
            model_name = self.model.replace("ollama:", "")
            
            payload = {
                "model": model_name,
                "prompt": context,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "top_p": 0.9,
                }
            }
            
            response = requests.post(self.endpoint, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            response_text = result.get("response", "")
            
            # Try to parse JSON response
            try:
                # Look for JSON in the response
                import re
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass
            
            # Fallback: return basic enrichment
            return {
                "dcterms:title": f"LLM-generated title for {context.split('File: ')[1].split('\\n')[0] if 'File: ' in context else 'file'}",
                "dcterms:description": "LLM-generated description",
                "dcterms:subject": ["llm-generated"],
                "bl:confidence": 0.5,
            }
            
        except Exception as e:
            return {"bl:llm_error": str(e)}
    
    def _call_openai(self, context: str) -> Dict[str, Any]:
        """Call OpenAI API."""
        try:
            import requests
            
            model_name = self.model.replace("openai:", "")
            
            payload = {
                "model": model_name,
                "messages": [
                    {"role": "system", "content": "You are a metadata expert. Provide JSON responses only."},
                    {"role": "user", "content": context}
                ],
                "temperature": 0.7,
                "max_tokens": 500,
            }
            
            headers = {
                "Authorization": f"Bearer {os.getenv('OPENAI_API_KEY')}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(self.endpoint, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            response_text = result["choices"][0]["message"]["content"]
            
            # Parse JSON response
            try:
                return json.loads(response_text)
            except json.JSONDecodeError:
                return {
                    "dcterms:title": "OpenAI-generated title",
                    "dcterms:description": "OpenAI-generated description",
                    "dcterms:subject": ["ai-generated"],
                    "bl:confidence": 0.6,
                }
            
        except Exception as e:
            return {"bl:llm_error": str(e)}
    
    def _get_model_hash(self) -> str:
        """Get a hash of the model name for provenance."""
        return hashlib.sha256(self.model.encode()).hexdigest()[:8]
    
    def extract_content_sample(self, file_path: Path, max_size: int = 1000) -> Optional[str]:
        """Extract a content sample for LLM analysis."""
        try:
            # Try to read as text
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read(max_size)
                return content
        except (UnicodeDecodeError, PermissionError):
            # Try to read as binary and extract text
            try:
                with open(file_path, 'rb') as f:
                    content = f.read(max_size)
                    # Try to decode as text
                    return content.decode('utf-8', errors='ignore')
            except Exception:
                return None
