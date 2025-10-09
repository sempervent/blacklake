"""Solr integration for indexing and searching."""

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import pysolr  # type: ignore[import-not-found]
else:
    try:
        import pysolr
    except ImportError:
        # Optional dependency
        pysolr = None  # type: ignore[assignment]

from blacklake.config import SolrConfig


class SolrIndex:
    """Solr indexing and search interface."""

    def __init__(self, config: SolrConfig) -> None:
        """Initialize Solr connection."""
        if pysolr is None:
            raise ImportError(
                "pysolr is not installed. Install with: pip install 'blacklake[server]'"
            )
        self.config = config
        self.solr = pysolr.Solr(
            f"{config.url}/{config.collection}",
            always_commit=True
        )

    def index_document(self, doc: dict[str, Any]) -> bool:
        """Index a single document."""
        try:
            self.solr.add([doc])
            return True
        except Exception as e:
            print(f"Error indexing document: {e}")
            return False

    def index_documents(self, docs: list[dict[str, Any]]) -> bool:
        """Index multiple documents."""
        try:
            self.solr.add(docs)
            return True
        except Exception as e:
            print(f"Error indexing documents: {e}")
            return False

    def search(
        self,
        query: str,
        rows: int = 10,
        start: int = 0,
        **kwargs: Any
    ) -> dict[str, Any]:
        """Search for documents."""
        try:
            results = self.solr.search(query, rows=rows, start=start, **kwargs)
            return {
                "hits": results.hits,
                "docs": list(results.docs),
                "qtime": results.qtime,
            }
        except Exception as e:
            print(f"Error searching: {e}")
            return {"hits": 0, "docs": [], "qtime": 0}

    def delete_by_id(self, doc_id: str) -> bool:
        """Delete a document by ID."""
        try:
            self.solr.delete(id=doc_id)
            return True
        except Exception as e:
            print(f"Error deleting document: {e}")
            return False

    def delete_by_query(self, query: str) -> bool:
        """Delete documents matching a query."""
        try:
            self.solr.delete(q=query)
            return True
        except Exception as e:
            print(f"Error deleting documents: {e}")
            return False

    def clear_all(self) -> bool:
        """Clear all documents from the collection."""
        return self.delete_by_query("*:*")
