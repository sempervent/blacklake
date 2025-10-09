#!/usr/bin/env python3
"""Check internal links in documentation."""

import re
import sys
from pathlib import Path


def find_markdown_files(docs_dir: Path) -> list[Path]:
    """Find all markdown files in docs directory."""
    return list(docs_dir.rglob("*.md"))


def extract_links(content: str) -> list[str]:
    """Extract internal links from markdown content."""
    # Markdown link pattern: [text](link)
    link_pattern = r"\[([^\]]+)\]\(([^)]+)\)"
    links = re.findall(link_pattern, content)

    # Filter internal links (not starting with http/https)
    internal_links = []
    for text, link in links:
        if not link.startswith(("http://", "https://", "mailto:")):
            internal_links.append(link)

    return internal_links


def resolve_link(link: str, base_path: Path, docs_root: Path) -> Path:
    """Resolve relative link to absolute path."""
    if link.startswith("#"):
        # Anchor link, return base path
        return base_path
    elif link.startswith("/"):
        # Absolute link from docs root
        return docs_root / link[1:]
    elif link.startswith("../"):
        # Relative link going up directories
        return base_path.parent / link
    else:
        # Relative link - try both current directory and docs root
        # First try relative to current file's directory
        relative_path = base_path.parent / link
        if relative_path.exists():
            return relative_path
        # If not found, try relative to docs root
        return docs_root / link


def check_links(docs_dir: Path) -> list[str]:
    """Check all internal links in documentation."""
    errors = []
    all_files = find_markdown_files(docs_dir)

    for file_path in all_files:
        try:
            with open(file_path, encoding="utf-8") as f:
                content = f.read()

            links = extract_links(content)
            for link in links:
                resolved_path = resolve_link(link, file_path, docs_dir)

                if link.startswith("#"):
                    # Check if anchor exists in file
                    anchor = link[1:]
                    if anchor not in content:
                        errors.append(f"{file_path}: Missing anchor #{anchor}")
                else:
                    # Check if file exists
                    if not resolved_path.exists():
                        errors.append(f"{file_path}: Missing link {link} -> {resolved_path}")

        except Exception as e:
            errors.append(f"{file_path}: Error reading file - {e}")

    return errors


def main():
    """Main function."""
    docs_dir = Path(__file__).parent.parent.parent / "docs"

    if not docs_dir.exists():
        print(f"Error: Documentation directory not found: {docs_dir}")
        sys.exit(1)

    print("Checking internal links...")
    errors = check_links(docs_dir)

    if errors:
        print(f"Found {len(errors)} link errors:")
        for error in errors:
            print(f"  {error}")
        sys.exit(1)
    else:
        print("✓ All internal links are valid")
        sys.exit(0)


if __name__ == "__main__":
    main()
