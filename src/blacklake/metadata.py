"""Metadata management for blacklake using JSON-LD, Dublin Core, FOAF, and OWL."""

import json
import uuid
from pathlib import Path
from typing import Any

from pyld import jsonld
from pyshacl import validate
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF

from blacklake.objects import Author, BlobObject, CommitObject


class MetadataManager:
    """Manages metadata using JSON-LD, Dublin Core, FOAF, and OWL."""

    def __init__(self, repo_path: Path) -> None:
        """Initialize metadata manager."""
        self.repo_path = repo_path
        self.bl_path = repo_path / ".bl"
        self.contexts_path = self.bl_path / "contexts"
        self.ontologies_path = self.bl_path / "ontologies"
        self.agents_path = self.bl_path / "agents"
        self.objects_path = self.bl_path / "objects"
        self.commits_path = self.bl_path / "commits"

        # Load context
        self.context = self._load_context()

        # Initialize namespaces
        self.BL = Namespace("https://sempervent.github.io/blacklake/ns#")
        self.DCTERMS = Namespace("http://purl.org/dc/terms/")
        self.FOAF = Namespace("http://xmlns.com/foaf/0.1/")

    def _load_context(self) -> dict[str, Any]:
        """Load JSON-LD context."""
        context_path = self.contexts_path / "blacklake.context.jsonld"
        if context_path.exists():
            with open(context_path) as f:
                return json.load(f)
        return {}

    def initialize_metadata(self) -> bool:
        """Initialize metadata directory structure."""
        try:
            # Create directories
            for path in [
                self.contexts_path,
                self.ontologies_path,
                self.agents_path,
                self.objects_path,
                self.commits_path,
            ]:
                path.mkdir(parents=True, exist_ok=True)

            # Create default agents if not exists
            agents_path = self.agents_path / "people.jsonld"
            if not agents_path.exists():
                self._create_default_agents()

            return True
        except Exception:
            return False

    def _create_default_agents(self) -> None:
        """Create default agents file."""
        default_agents = {
            "@context": "../contexts/blacklake.context.jsonld",
            "@graph": [
                {
                    "id": f"urn:uuid:{uuid.uuid4()}",
                    "type": "Person",
                    "name": "Blacklake System",
                    "mbox": "mailto:blacklake@localhost",
                }
            ],
        }

        agents_path = self.agents_path / "people.jsonld"
        with open(agents_path, "w") as f:
            json.dump(default_agents, f, indent=2)

    def create_object_metadata(
        self,
        blob: BlobObject,
        title: str,
        description: str = "",
        creator: Author | None = None,
        keywords: list[str] | None = None,
        rights: str = "",
        license_url: str = "",
        commit_id: str | None = None,
    ) -> dict[str, Any]:
        """Create object metadata JSON-LD."""
        creator_urn = f"urn:uuid:{uuid.uuid4()}"
        if creator:
            creator_urn = f"urn:uuid:{uuid.uuid4()}"

        metadata = {
            "@context": "../contexts/blacklake.context.jsonld",
            "id": f"bl:obj:sha256:{blob.sha256}",
            "type": ["Object", "dcterms:Dataset"],
            "title": title,
            "description": description,
            "mime": blob.content_type,
            "size": blob.size,
            "checksum": blob.sha256,
            "algo": "sha256",
            "created": blob.created_at.isoformat(),
            "creator": {
                "id": creator_urn,
                "type": "Person",
                "name": creator.name if creator else "Unknown",
                "mbox": (f"mailto:{creator.email}" if creator else "mailto:unknown@localhost"),
            },
            "rights": rights,
            "keyword": keywords or [],
        }

        if license_url:
            metadata["license"] = {"id": license_url}

        if commit_id:
            metadata["relation"] = [f"bl:commit:{commit_id}"]

        return metadata

    def create_commit_metadata(
        self, commit: CommitObject, title: str = "", branch: str = "main"
    ) -> dict[str, Any]:
        """Create commit metadata JSON-LD."""
        creator_urn = f"urn:uuid:{uuid.uuid4()}"

        metadata = {
            "@context": "../contexts/blacklake.context.jsonld",
            "id": f"bl:commit:{commit.sha256}",
            "type": "Commit",
            "title": title or commit.message.split("\n")[0],
            "description": commit.message,
            "created": commit.timestamp.isoformat(),
            "creator": {
                "id": creator_urn,
                "type": "Person",
                "name": commit.author.name,
                "mbox": f"mailto:{commit.author.email}",
            },
            "relation": [f"bl:branch:{branch}"],
            "keyword": ["commit", "blacklake"],
        }

        return metadata

    def save_object_metadata(self, sha256: str, metadata: dict[str, Any]) -> bool:
        """Save object metadata to file."""
        try:
            metadata_path = self.objects_path / f"{sha256}.jsonld"
            with open(metadata_path, "w") as f:
                json.dump(metadata, f, indent=2)
            return True
        except Exception:
            return False

    def save_commit_metadata(self, commit_id: str, metadata: dict[str, Any]) -> bool:
        """Save commit metadata to file."""
        try:
            metadata_path = self.commits_path / f"{commit_id}.jsonld"
            with open(metadata_path, "w") as f:
                json.dump(metadata, f, indent=2)
            return True
        except Exception:
            return False

    def load_object_metadata(self, sha256: str) -> dict[str, Any] | None:
        """Load object metadata from file."""
        try:
            metadata_path = self.objects_path / f"{sha256}.jsonld"
            if metadata_path.exists():
                with open(metadata_path) as f:
                    return json.load(f)
        except Exception:
            pass
        return None

    def load_commit_metadata(self, commit_id: str) -> dict[str, Any] | None:
        """Load commit metadata from file."""
        try:
            metadata_path = self.commits_path / f"{commit_id}.jsonld"
            if metadata_path.exists():
                with open(metadata_path) as f:
                    return json.load(f)
        except Exception:
            pass
        return None

    def validate_metadata(
        self, metadata: dict[str, Any], shape_type: str = "object"
    ) -> tuple[bool, str]:
        """Validate metadata using SHACL shapes."""
        try:
            # Load SHACL shape
            shape_path = self.ontologies_path / f"{shape_type}.shape.ttl"
            if not shape_path.exists():
                return True, "No shape file found"

            # Convert JSON-LD to RDF
            rdf_data = jsonld.expand(metadata)
            data_graph = Graph()
            for triple in rdf_data:
                if len(triple) >= 3:
                    subj = URIRef(triple[0]["@id"]) if "@id" in triple[0] else Literal(triple[0])
                    pred = URIRef(triple[1]["@id"]) if "@id" in triple[1] else Literal(triple[1])
                    obj = URIRef(triple[2]["@id"]) if "@id" in triple[2] else Literal(triple[2])
                    data_graph.add((subj, pred, obj))

            # Load SHACL shape
            shacl_graph = Graph()
            shacl_graph.parse(shape_path, format="turtle")

            # Validate
            conforms, results_graph, results_text = validate(
                data_graph=data_graph,
                shacl_graph=shacl_graph,
                ont_graph=None,
                inference="rdfs",
                abort_on_first=False,
                allow_warnings=False,
                meta_shacl=False,
                debug=False,
                advanced=False,
            )

            return conforms, results_text

        except Exception as e:
            return False, str(e)

    def compact_metadata(self, metadata: dict[str, Any]) -> dict[str, Any]:
        """Compact JSON-LD metadata using context."""
        try:
            return jsonld.compact(metadata, self.context)
        except Exception:
            return metadata

    def expand_metadata(self, metadata: dict[str, Any]) -> list[dict[str, Any]]:
        """Expand JSON-LD metadata."""
        try:
            return jsonld.expand(metadata)
        except Exception:
            return [metadata]

    def export_metadata(self, format: str = "ttl") -> str:
        """Export all metadata in specified format."""
        try:
            # Collect all metadata
            all_metadata = []

            # Load object metadata
            for obj_file in self.objects_path.glob("*.jsonld"):
                with open(obj_file) as f:
                    all_metadata.append(json.load(f))

            # Load commit metadata
            for commit_file in self.commits_path.glob("*.jsonld"):
                with open(commit_file) as f:
                    all_metadata.append(json.load(f))

            # Convert to RDF
            graph = Graph()
            for metadata in all_metadata:
                expanded = self.expand_metadata(metadata)
                for item in expanded:
                    # Convert to RDF triples
                    for key, value in item.items():
                        if key == "@id":
                            subject = URIRef(value)
                        elif key == "@type":
                            if isinstance(value, list):
                                for v in value:
                                    graph.add((subject, RDF.type, URIRef(v)))
                            else:
                                graph.add((subject, RDF.type, URIRef(value)))
                        else:
                            if isinstance(value, dict) and "@id" in value:
                                graph.add((subject, URIRef(key), URIRef(value["@id"])))
                            else:
                                graph.add((subject, URIRef(key), Literal(value)))

            # Serialize in requested format
            if format.lower() == "ttl":
                return graph.serialize(format="turtle")
            elif format.lower() == "nquads":
                return graph.serialize(format="nquads")
            else:
                return graph.serialize(format="json-ld")

        except Exception as e:
            return f"Error exporting metadata: {e}"

    def add_agent(self, agent_type: str, name: str, email: str = "", homepage: str = "") -> bool:
        """Add a new agent (person or organization)."""
        try:
            agents_path = self.agents_path / "people.jsonld"

            # Load existing agents
            if agents_path.exists():
                with open(agents_path) as f:
                    agents_data = json.load(f)
            else:
                agents_data = {
                    "@context": "../contexts/blacklake.context.jsonld",
                    "@graph": [],
                }

            # Create new agent
            agent_id = f"urn:uuid:{uuid.uuid4()}"
            new_agent = {"id": agent_id, "type": agent_type, "name": name}

            if email:
                new_agent["mbox"] = f"mailto:{email}"
            if homepage:
                new_agent["homepage"] = homepage

            agents_data["@graph"].append(new_agent)

            # Save updated agents
            with open(agents_path, "w") as f:
                json.dump(agents_data, f, indent=2)

            return True
        except Exception:
            return False

    def list_agents(self) -> list[dict[str, Any]]:
        """List all agents."""
        try:
            agents_path = self.agents_path / "people.jsonld"
            if agents_path.exists():
                with open(agents_path) as f:
                    agents_data = json.load(f)
                    return agents_data.get("@graph", [])
        except Exception:
            pass
        return []
