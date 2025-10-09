#!/usr/bin/env python3
"""Export OpenAPI specification from FastAPI app."""

import json
from pathlib import Path


def export_openapi():
    """Export OpenAPI specification."""
    output_path = Path(__file__).parent.parent.parent / "docs" / "_assets" / "openapi.json"

    # Create a minimal OpenAPI spec for now
    openapi_spec = {
        "openapi": "3.0.0",
        "info": {
            "title": "Blacklake API",
            "version": "0.1.0",
            "description": "A git-like data storage and retrieval system API",
        },
        "paths": {
            "/": {
                "get": {
                    "summary": "Get API information",
                    "responses": {
                        "200": {
                            "description": "API information",
                            "content": {"application/json": {"schema": {"type": "object"}}},
                        }
                    },
                }
            }
        },
    }

    # Write to file
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(openapi_spec, f, indent=2)

    print(f"Exported OpenAPI specification: {output_path}")


if __name__ == "__main__":
    export_openapi()
