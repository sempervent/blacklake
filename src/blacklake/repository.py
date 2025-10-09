"""Repository management for blacklake."""

import json
from pathlib import Path
from typing import Any

from blacklake.config import BlacklakeConfig
from blacklake.objects import Author, CommitObject, ObjectStore, TagObject


class Repository:
    """Blacklake repository management."""

    def __init__(self, repo_path: Path) -> None:
        """Initialize repository."""
        self.repo_path = repo_path
        self.bl_path = repo_path / ".bl"
        self.objects = ObjectStore(self.bl_path)
        self.config_path = self.bl_path / "config.yml"
        self.head_path = self.bl_path / "HEAD"
        self.refs_path = self.bl_path / "refs"
        self.index_path = self.bl_path / "index"
        self.hooks_path = self.bl_path / "hooks"
        self.remotes_path = self.bl_path / "remotes"

        # Create directory structure
        self._create_directory_structure()

    def _create_directory_structure(self) -> None:
        """Create .bl directory structure."""
        directories = [
            self.bl_path,
            self.refs_path / "heads",
            self.refs_path / "tags",
            self.index_path / "staged",
            self.index_path / "cache",
            self.hooks_path,
            self.remotes_path,
        ]

        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)

    def is_initialized(self) -> bool:
        """Check if repository is initialized."""
        return self.bl_path.exists() and self.config_path.exists()

    def initialize(self, config: BlacklakeConfig) -> bool:
        """Initialize repository with configuration."""
        try:
            # Save configuration
            config.save(self.config_path)

            # Create initial HEAD pointing to main branch
            self.set_head("refs/heads/main")

            # Create initial commit
            author = Author(name="blacklake", email="blacklake@localhost")
            initial_commit = CommitObject.create(
                tree_sha256="",  # Empty tree
                parent_sha256s=[],
                author=author,
                committer=author,
                message="Initial commit",
            )

            self.objects.store_commit(initial_commit)
            self.set_ref("refs/heads/main", initial_commit.sha256)

            return True
        except Exception:
            return False

    def load_config(self) -> BlacklakeConfig | None:
        """Load repository configuration."""
        if not self.config_path.exists():
            return None

        try:
            return BlacklakeConfig.load(self.config_path)
        except Exception:
            return None

    def save_config(self, config: BlacklakeConfig) -> bool:
        """Save repository configuration."""
        try:
            config.save(self.config_path)
            return True
        except Exception:
            return False

    def get_head(self) -> str | None:
        """Get current HEAD reference."""
        if not self.head_path.exists():
            return None

        try:
            with open(self.head_path) as f:
                return f.read().strip()
        except Exception:
            return None

    def set_head(self, ref: str) -> bool:
        """Set HEAD reference."""
        try:
            with open(self.head_path, "w") as f:
                f.write(ref)
            return True
        except Exception:
            return False

    def get_ref(self, ref_name: str) -> str | None:
        """Get reference SHA-256."""
        ref_path = self.bl_path / ref_name
        if not ref_path.exists():
            return None

        try:
            with open(ref_path) as f:
                return f.read().strip()
        except Exception:
            return None

    def set_ref(self, ref_name: str, sha256: str) -> bool:
        """Set reference SHA-256."""
        try:
            ref_path = self.bl_path / ref_name
            ref_path.parent.mkdir(parents=True, exist_ok=True)

            with open(ref_path, "w") as f:
                f.write(sha256)
            return True
        except Exception:
            return False

    def delete_ref(self, ref_name: str) -> bool:
        """Delete reference."""
        try:
            ref_path = self.bl_path / ref_name
            if ref_path.exists():
                ref_path.unlink()
                return True
            return False
        except Exception:
            return False

    def list_refs(self, prefix: str = "") -> list[str]:
        """List all references with optional prefix."""
        refs = []
        try:
            for ref_path in self.refs_path.rglob("*"):
                if ref_path.is_file():
                    ref_name = str(ref_path.relative_to(self.bl_path))
                    if ref_name.startswith(prefix):
                        refs.append(ref_name)
        except Exception:
            pass
        return sorted(refs)

    def get_current_branch(self) -> str | None:
        """Get current branch name."""
        head = self.get_head()
        if head and head.startswith("refs/heads/"):
            return head[11:]  # Remove "refs/heads/" prefix
        return None

    def get_current_commit(self) -> str | None:
        """Get current commit SHA-256."""
        head = self.get_head()
        if head:
            return self.get_ref(head)
        return None

    def create_branch(self, name: str, start_commit: str | None = None) -> bool:
        """Create new branch."""
        if start_commit is None:
            start_commit = self.get_current_commit()
            if start_commit is None:
                return False

        return self.set_ref(f"refs/heads/{name}", start_commit)

    def delete_branch(self, name: str) -> bool:
        """Delete branch."""
        return self.delete_ref(f"refs/heads/{name}")

    def list_branches(self) -> list[str]:
        """List all branches."""
        branches = []
        for ref in self.list_refs("refs/heads/"):
            branches.append(ref[11:])  # Remove "refs/heads/" prefix
        return sorted(branches)

    def create_tag(self, name: str, target_commit: str, tagger: Author, message: str = "") -> bool:
        """Create tag."""
        tag = TagObject(
            name=name,
            target_sha256=target_commit,
            tagger=tagger,
            message=message,
        )

        if self.objects.store_tag(tag):
            return self.set_ref(f"refs/tags/{name}", target_commit)
        return False

    def delete_tag(self, name: str) -> bool:
        """Delete tag."""
        return self.delete_ref(f"refs/tags/{name}")

    def list_tags(self) -> list[str]:
        """List all tags."""
        tags = []
        for ref in self.list_refs("refs/tags/"):
            tags.append(ref[10:])  # Remove "refs/tags/" prefix
        return sorted(tags)

    def checkout(self, ref: str) -> bool:
        """Checkout reference."""
        # Validate reference exists
        if not self.get_ref(f"refs/heads/{ref}") and not self.get_ref(f"refs/tags/{ref}"):
            return False

        # Update HEAD
        if self.get_ref(f"refs/heads/{ref}"):
            return self.set_head(f"refs/heads/{ref}")
        else:
            # Detached HEAD state
            return self.set_head(ref)

    def get_commit_history(
        self, commit_sha256: str | None = None, limit: int = 10
    ) -> list[CommitObject]:
        """Get commit history."""
        if commit_sha256 is None:
            commit_sha256 = self.get_current_commit()

        if commit_sha256 is None:
            return []

        history = []
        current = commit_sha256
        count = 0

        while current and count < limit:
            commit = self.objects.retrieve_commit(current)
            if commit is None:
                break

            history.append(commit)

            # Move to parent commit
            if commit.parent_sha256s:
                current = commit.parent_sha256s[0]  # Follow first parent
            else:
                break

            count += 1

        return history

    def get_working_tree_status(self) -> dict[str, Any]:
        """Get working tree status."""
        status: dict[str, Any] = {
            "branch": self.get_current_branch(),
            "commit": self.get_current_commit(),
            "staged_files": [],
            "modified_files": [],
            "untracked_files": [],
        }

        # TODO: Implement file status checking
        # This would involve comparing working directory with index and HEAD

        return status

    def add_remote(self, name: str, url: str, auth: dict[str, Any] | None = None) -> bool:
        """Add remote repository."""
        try:
            remote_path = self.remotes_path / name
            remote_path.mkdir(parents=True, exist_ok=True)

            # Save remote configuration
            config = {"url": url, "auth": auth or {}}
            with open(remote_path / "config.json", "w") as f:
                json.dump(config, f)

            return True
        except Exception:
            return False

    def remove_remote(self, name: str) -> bool:
        """Remove remote repository."""
        try:
            remote_path = self.remotes_path / name
            if remote_path.exists():
                import shutil

                shutil.rmtree(remote_path)
                return True
            return False
        except Exception:
            return False

    def list_remotes(self) -> list[str]:
        """List remote repositories."""
        remotes = []
        try:
            for remote_path in self.remotes_path.iterdir():
                if remote_path.is_dir():
                    remotes.append(remote_path.name)
        except Exception:
            pass
        return sorted(remotes)

    def get_remote_config(self, name: str) -> dict[str, Any] | None:
        """Get remote configuration."""
        try:
            remote_path = self.remotes_path / name / "config.json"
            if remote_path.exists():
                with open(remote_path) as f:
                    return json.load(f)
        except Exception:
            pass
        return None


def find_repository(start_path: Path | None = None) -> Repository | None:
    """Find repository starting from given path."""
    if start_path is None:
        start_path = Path.cwd()

    current = start_path
    while current != current.parent:
        bl_path = current / ".bl"
        if bl_path.exists() and (bl_path / "config.yml").exists():
            return Repository(current)
        current = current.parent

    return None


def init_repository(path: Path, config: BlacklakeConfig) -> Repository | None:
    """Initialize new repository."""
    repo = Repository(path)
    if repo.initialize(config):
        return repo
    return None
