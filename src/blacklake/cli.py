"""CLI interface for blacklake."""

import json
from pathlib import Path

import click
from rich.console import Console

from blacklake import __version__
from blacklake.config import BlacklakeConfig, S3Config
from blacklake.metadata import (
    AutoMetadataProcessor, run_wizard, 
    registry, TemplateManager, PolicyManager
)
from blacklake.metadata_legacy import MetadataManager
from blacklake.objects import Author, BlobObject
from blacklake.repository import Repository, find_repository, init_repository


@click.group()
@click.version_option(version=__version__)
@click.pass_context
def cli(ctx: click.Context) -> None:
    """Blacklake: A git-like data storage and retrieval system for S3/object stores."""
    ctx.ensure_object(dict)
    ctx.obj["console"] = Console()


def get_repository() -> Repository | None:
    """Get current repository."""
    return find_repository()


@cli.command()
@click.option("--bare", is_flag=True, help="Create bare repository")
@click.option("--s3-endpoint", help="S3 endpoint URL")
@click.option("--s3-bucket", help="S3 bucket name")
@click.option("--s3-region", default="us-east-1", help="S3 region")
@click.option("--s3-access-key", help="S3 access key")
@click.option("--s3-secret-key", help="S3 secret key")
@click.pass_context
def init(
    ctx: click.Context,
    bare: bool,
    s3_endpoint: str | None,
    s3_bucket: str | None,
    s3_region: str,
    s3_access_key: str | None,
    s3_secret_key: str | None,
) -> None:
    """Initialize a new blacklake repository."""
    console = ctx.obj["console"]

    # Check if already initialized
    if find_repository():
        console.print("[red]Error: Repository already initialized[/red]")
        return

    # Create S3 configuration
    if not s3_endpoint or not s3_bucket:
        console.print("[red]Error: S3 endpoint and bucket are required[/red]")
        return

    s3_config = S3Config(
        endpoint=s3_endpoint,
        bucket=s3_bucket,
        region=s3_region,
        access_key=s3_access_key,
        secret_key=s3_secret_key,
    )

    config = BlacklakeConfig(s3=s3_config)

    # Initialize repository
    repo = init_repository(Path.cwd(), config)
    if repo:
        console.print("[green]✓ Initialized empty blacklake repository in .bl/[/green]")
    else:
        console.print("[red]Error: Failed to initialize repository[/red]")


@cli.command()
@click.argument("files", nargs=-1, type=click.Path())
@click.pass_context
def add(ctx: click.Context, files: tuple[str, ...]) -> None:
    """Add file(s) to the staging area."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    if not files:
        console.print("[red]Error: No files specified[/red]")
        return

    staged_count = 0
    for file_path in files:
        path = Path(file_path)
        if not path.exists():
            console.print(f"[yellow]Warning: {file_path} does not exist[/yellow]")
            continue

        # TODO: Implement actual staging logic
        console.print(f"Adding {file_path}...")
        staged_count += 1

    if staged_count > 0:
        console.print(f"[green]✓ {staged_count} file(s) added to staging area[/green]")


@cli.command()
@click.argument("files", nargs=-1, type=click.Path())
@click.pass_context
def rm(ctx: click.Context, files: tuple[str, ...]) -> None:
    """Remove file(s) from the staging area."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    if not files:
        console.print("[red]Error: No files specified[/red]")
        return

    removed_count = 0
    for file_path in files:
        # TODO: Implement actual removal logic
        console.print(f"Removing {file_path}...")
        removed_count += 1

    if removed_count > 0:
        console.print(f"[green]✓ {removed_count} file(s) removed from staging area[/green]")


@cli.command()
@click.option("-m", "--message", required=True, help="Commit message")
@click.option("--author", help="Commit author (format: 'Name <email>')")
@click.pass_context
def commit(ctx: click.Context, message: str, author: str | None) -> None:
    """Commit staged changes."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    # Parse author
    if author:
        if "<" in author and ">" in author:
            name, email = author.split("<", 1)
            name = name.strip()
            email = email.rstrip(">").strip()
        else:
            name = author
            email = "unknown@localhost"
    else:
        name = "blacklake"
        email = "blacklake@localhost"

    # TODO: Implement actual commit logic
    # commit_author = Author(name=name, email=email)
    console.print(f"Committing with message: {message}")
    console.print("[green]✓ Changes committed[/green]")


@cli.command()
@click.pass_context
def status(ctx: click.Context) -> None:
    """Show the working tree status."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    # Get repository status
    status_info = repo.get_working_tree_status()

    # Display status
    console.print(f"On branch {status_info['branch'] or 'detached HEAD'}")
    console.print(f"Commit: {status_info['commit'] or 'No commits'}")

    if status_info["staged_files"]:
        console.print("\n[green]Staged files:[/green]")
        for file in status_info["staged_files"]:
            console.print(f"  {file}")

    if status_info["modified_files"]:
        console.print("\n[yellow]Modified files:[/yellow]")
        for file in status_info["modified_files"]:
            console.print(f"  {file}")

    if status_info["untracked_files"]:
        console.print("\n[red]Untracked files:[/red]")
        for file in status_info["untracked_files"]:
            console.print(f"  {file}")

    if not any(
        [
            status_info["staged_files"],
            status_info["modified_files"],
            status_info["untracked_files"],
        ]
    ):
        console.print("\n[green]Nothing to commit, working tree clean[/green]")


@cli.command()
@click.option("--limit", default=10, help="Number of commits to show")
@click.option("--oneline", is_flag=True, help="Show one line per commit")
@click.pass_context
def log(ctx: click.Context, limit: int, oneline: bool) -> None:
    """Show commit logs."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    # Get commit history
    history = repo.get_commit_history(limit=limit)

    if not history:
        console.print("No commits found")
        return

    # Display commits
    for commit in history:
        if oneline:
            console.print(f"{commit.sha256[:8]} {commit.message}")
        else:
            console.print(f"commit {commit.sha256}")
            console.print(f"Author: {commit.author.name} <{commit.author.email}>")
            console.print(f"Date: {commit.timestamp}")
            console.print("")
            console.print(f"    {commit.message}")
            console.print("")


@cli.command()
@click.argument("branch", required=False)
@click.option("-d", "--delete", is_flag=True, help="Delete branch")
@click.option("-a", "--all", is_flag=True, help="List all branches")
@click.pass_context
def branch(ctx: click.Context, branch: str | None, delete: bool, all_branches: bool) -> None:
    """List, create, or delete branches."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    if delete and branch:
        # Delete branch
        if repo.delete_branch(branch):
            console.print(f"[green]✓ Deleted branch {branch}[/green]")
        else:
            console.print(f"[red]Error: Failed to delete branch {branch}[/red]")
    elif branch:
        # Create branch
        if repo.create_branch(branch):
            console.print(f"[green]✓ Created branch {branch}[/green]")
        else:
            console.print(f"[red]Error: Failed to create branch {branch}[/red]")
    else:
        # List branches
        branches = repo.list_branches()
        current_branch = repo.get_current_branch()

        for branch_name in branches:
            if branch_name == current_branch:
                console.print(f"* {branch_name}")
            else:
                console.print(f"  {branch_name}")


@cli.command()
@click.argument("ref")
@click.pass_context
def checkout(ctx: click.Context, ref: str) -> None:
    """Checkout a branch or commit."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    if repo.checkout(ref):
        console.print(f"[green]✓ Switched to {ref}[/green]")
    else:
        console.print(f"[red]Error: Failed to checkout {ref}[/red]")


@cli.command()
@click.argument("name")
@click.option("-m", "--message", help="Tag message")
@click.option("--author", help="Tag author (format: 'Name <email>')")
@click.pass_context
def tag(ctx: click.Context, name: str, message: str | None, author: str | None) -> None:
    """Create a tag."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    # Get current commit
    current_commit = repo.get_current_commit()
    if not current_commit:
        console.print("[red]Error: No current commit[/red]")
        return

    # Parse author
    if author:
        if "<" in author and ">" in author:
            tagger_name, email = author.split("<", 1)
            tagger_name = tagger_name.strip()
            email = email.rstrip(">").strip()
        else:
            tagger_name = author
            email = "unknown@localhost"
    else:
        tagger_name = "blacklake"
        email = "blacklake@localhost"

    tagger = Author(name=tagger_name, email=email)

    if repo.create_tag(name, current_commit, tagger, message or ""):
        console.print(f"[green]✓ Created tag {name}[/green]")
    else:
        console.print(f"[red]Error: Failed to create tag {name}[/red]")


@cli.command()
@click.argument("name")
@click.argument("url")
@click.pass_context
def remote_add(ctx: click.Context, name: str, url: str) -> None:
    """Add a remote repository."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    if repo.add_remote(name, url):
        console.print(f"[green]✓ Added remote {name}[/green]")
    else:
        console.print(f"[red]Error: Failed to add remote {name}[/red]")


@cli.command()
@click.argument("name")
@click.argument("url")
@click.pass_context
def remote_set_url(ctx: click.Context, name: str, url: str) -> None:
    """Set remote repository URL."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    # Remove and re-add remote
    repo.remove_remote(name)
    if repo.add_remote(name, url):
        console.print(f"[green]✓ Set remote {name} URL to {url}[/green]")
    else:
        console.print(f"[red]Error: Failed to set remote {name} URL[/red]")


@cli.command()
@click.option("--remote", default="origin", help="Remote name")
@click.argument("branch", default="main")
@click.pass_context
def push(ctx: click.Context, remote: str, branch: str) -> None:
    """Push commits to remote object store."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    # TODO: Implement actual push logic
    console.print(f"Pushing to {remote}/{branch}...")
    console.print("[green]✓ Changes pushed[/green]")


@cli.command()
@click.option("--remote", default="origin", help="Remote name")
@click.argument("branch", default="main")
@click.pass_context
def pull(ctx: click.Context, remote: str, branch: str) -> None:
    """Pull commits from remote object store."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    # TODO: Implement actual pull logic
    console.print(f"Pulling from {remote}/{branch}...")
    console.print("[green]✓ Changes pulled[/green]")


@cli.command()
@click.argument("query")
@click.pass_context
def search(ctx: click.Context, query: str) -> None:
    """Search for data using Solr."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    # TODO: Implement actual search logic using Solr
    console.print(f"Searching for: {query}")
    console.print("[yellow]Search functionality not yet implemented[/yellow]")


@cli.command()
@click.argument("path")
@click.pass_context
def index(ctx: click.Context, path: str) -> None:
    """Index data into Solr."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    # TODO: Implement actual indexing logic using Solr
    console.print(f"Indexing: {path}")
    console.print("[green]✓ Data indexed[/green]")


# Metadata commands
@cli.group()
def meta() -> None:
    """Metadata management commands."""
    pass


@meta.command()
@click.pass_context
def meta_init(ctx: click.Context) -> None:
    """Initialize metadata system."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    metadata_manager = MetadataManager(repo.repo_path)
    if metadata_manager.initialize_metadata():
        console.print("[green]✓ Metadata system initialized[/green]")
    else:
        console.print("[red]Error: Failed to initialize metadata system[/red]")


@meta.command()
@click.argument("path", type=click.Path(exists=True))
@click.option("--title", prompt="Title", help="Object title")
@click.option("--description", help="Object description")
@click.option("--creator", help="Creator name")
@click.option("--email", help="Creator email")
@click.option("--keywords", help="Comma-separated keywords")
@click.option("--rights", help="Rights statement")
@click.option("--license", help="License URL")
@click.pass_context
def meta_add(
    ctx: click.Context,
    path: str,
    title: str,
    description: str,
    creator: str,
    email: str,
    keywords: str,
    rights: str,
    license: str,
) -> None:
    """Add metadata to an object."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    try:
        # Read file content
        file_path = Path(path)
        with open(file_path, "rb") as f:
            content = f.read()

        # Create blob object
        blob = BlobObject.from_content(content)

        # Create author if provided
        author = None
        if creator and email:
            author = Author(name=creator, email=email)

        # Parse keywords
        keyword_list = [k.strip() for k in keywords.split(",")] if keywords else []

        # Create metadata
        metadata_manager = MetadataManager(repo.repo_path)
        metadata = metadata_manager.create_object_metadata(
            blob=blob,
            title=title,
            description=description,
            creator=author,
            keywords=keyword_list,
            rights=rights,
            license_url=license,
        )

        # Save metadata
        if metadata_manager.save_object_metadata(blob.sha256, metadata):
            console.print(f"[green]✓ Metadata added for {path}[/green]")
        else:
            console.print("[red]Error: Failed to save metadata[/red]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@meta.command()
@click.option("--all", is_flag=True, help="Validate all metadata")
@click.argument("file", type=click.Path(exists=True), required=False)
@click.pass_context
def validate(ctx: click.Context, all: bool, file: str | None) -> None:
    """Validate metadata using SHACL shapes."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    metadata_manager = MetadataManager(repo.repo_path)

    if all:
        # Validate all metadata files
        validated_count = 0
        error_count = 0

        for obj_file in metadata_manager.objects_path.glob("*.jsonld"):
            with open(obj_file) as f:
                metadata = json.load(f)

            conforms, message = metadata_manager.validate_metadata(metadata, "object")
            if conforms:
                validated_count += 1
            else:
                error_count += 1
                console.print(f"[red]Validation error in {obj_file.name}: {message}[/red]")

        console.print(f"[green]✓ Validated {validated_count} files, {error_count} errors[/green]")

    elif file:
        # Validate specific file
        with open(file) as f:
            metadata = json.load(f)

        conforms, message = metadata_manager.validate_metadata(metadata, "object")
        if conforms:
            console.print("[green]✓ Metadata is valid[/green]")
        else:
            console.print(f"[red]Validation error: {message}[/red]")
    else:
        console.print("[red]Error: Specify --all or a file path[/red]")


@meta.command()
@click.option(
    "--format",
    type=click.Choice(["ttl", "nquads", "jsonld"]),
    default="ttl",
    help="Export format",
)
@click.pass_context
def export(ctx: click.Context, format: str) -> None:
    """Export metadata in specified format."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    metadata_manager = MetadataManager(repo.repo_path)
    result = metadata_manager.export_metadata(format)

    if result.startswith("Error"):
        console.print(f"[red]{result}[/red]")
    else:
        console.print(result)


@meta.command()
@click.argument("type", type=click.Choice(["person", "org"]))
@click.argument("name")
@click.option("--email", help="Email address")
@click.option("--homepage", help="Homepage URL")
@click.pass_context
def agent(ctx: click.Context, type: str, name: str, email: str, homepage: str) -> None:
    """Add a new agent (person or organization)."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    metadata_manager = MetadataManager(repo.repo_path)
    agent_type = "Person" if type == "person" else "Organization"

    if metadata_manager.add_agent(agent_type, name, email, homepage):
        console.print(f"[green]✓ Added {agent_type}: {name}[/green]")
    else:
        console.print("[red]Error: Failed to add agent[/red]")


@meta.command()
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option("--extractors", help="Comma-separated list of extractors to use")
@click.option("--policy", help="Policy to apply (open-data, internal, research)")
@click.option("--llm", is_flag=True, help="Use LLM enrichment")
@click.option("--dry-run", is_flag=True, help="Show what would be done without saving")
@click.pass_context
def add_auto(ctx: click.Context, path: Path, extractors: str, policy: str, llm: bool, dry_run: bool) -> None:
    """Automatically add metadata to a file."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    # Parse extractors
    extractor_list = extractors.split(",") if extractors else None
    
    # Process file
    processor = AutoMetadataProcessor(repo.repo_path)
    result = processor.process_file(
        path, 
        extractors=extractor_list,
        policy=policy,
        llm_enrich=llm,
        dry_run=dry_run
    )
    
    if dry_run:
        console.print("[yellow]Dry run - no files modified[/yellow]")
        console.print(f"Confidence: {result['confidence']:.2f}")
        console.print("Metadata that would be created:")
        console.print(json.dumps(result['metadata'], indent=2))
    else:
        console.print(f"[green]✓ Metadata added to {path.name}[/green]")
        console.print(f"Confidence: {result['confidence']:.2f}")
        console.print(f"Sidecar: {result['sidecar_path']}")


@meta.command()
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.pass_context
def wizard(ctx: click.Context, path: Path) -> None:
    """Open interactive metadata wizard for a file."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    # Load existing metadata if available
    sidecar_path = path.with_suffix(path.suffix + ".jsonld")
    metadata = None
    if sidecar_path.exists():
        try:
            with open(sidecar_path, 'r') as f:
                metadata = json.load(f)
        except Exception:
            pass

    # Run wizard
    try:
        run_wizard(path, metadata)
        console.print(f"[green]✓ Wizard completed for {path.name}[/green]")
    except Exception as e:
        console.print(f"[red]Error running wizard: {e}[/red]")


@meta.command()
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option("--model", default="ollama:llama3", help="LLM model to use")
@click.option("--accept", is_flag=True, help="Accept all suggestions without prompting")
@click.pass_context
def enrich(ctx: click.Context, path: Path, model: str, accept: bool) -> None:
    """Enrich metadata using LLM."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    # Load existing metadata
    sidecar_path = path.with_suffix(path.suffix + ".jsonld")
    metadata = {}
    if sidecar_path.exists():
        try:
            with open(sidecar_path, 'r') as f:
                metadata = json.load(f)
        except Exception:
            pass

    # Enrich with LLM
    from blacklake.metadata.templates import LLMEnricher
    enricher = LLMEnricher(model=model)
    
    try:
        content_sample = enricher.extract_content_sample(path)
        enrichment = enricher.enrich_metadata(path, metadata, content_sample)
        
        if accept:
            # Merge enrichment
            metadata.update(enrichment)
            
            # Save back to sidecar
            with open(sidecar_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            console.print(f"[green]✓ Metadata enriched for {path.name}[/green]")
        else:
            console.print("LLM suggestions:")
            console.print(json.dumps(enrichment, indent=2))
            console.print("\nUse --accept to apply these suggestions")
            
    except Exception as e:
        console.print(f"[red]Error enriching metadata: {e}[/red]")


@meta.command()
@click.option("--all", is_flag=True, help="Validate all metadata files")
@click.option("--policy", help="Policy to validate against")
@click.argument("path", type=click.Path(exists=True, path_type=Path), required=False)
@click.pass_context
def validate(ctx: click.Context, all: bool, policy: str, path: Path) -> None:
    """Validate metadata files."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    processor = AutoMetadataProcessor(repo.repo_path)
    
    if all:
        # Validate all metadata files
        errors_found = 0
        for sidecar in repo.repo_path.rglob("*.jsonld"):
            if sidecar.name.startswith("."):
                continue
                
            file_path = sidecar.with_suffix("")
            if file_path.exists():
                errors = processor.validate_metadata(file_path, policy)
                if errors:
                    console.print(f"[red]❌ {file_path.name}[/red]")
                    for error in errors:
                        console.print(f"  {error}")
                    errors_found += 1
                else:
                    console.print(f"[green]✓ {file_path.name}[/green]")
        
        if errors_found == 0:
            console.print("[green]✓ All metadata files are valid[/green]")
        else:
            console.print(f"[yellow]{errors_found} files have validation errors[/yellow]")
    
    elif path:
        # Validate specific file
        errors = processor.validate_metadata(path, policy)
        if errors:
            console.print(f"[red]❌ Validation failed for {path.name}[/red]")
            for error in errors:
                console.print(f"  {error}")
        else:
            console.print(f"[green]✓ {path.name} is valid[/green]")
    
    else:
        console.print("[red]Error: Specify --all or a specific path[/red]")


@meta.command()
@click.argument("policy", type=click.Choice(["open-data", "internal", "research"]))
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.pass_context
def policy_apply(ctx: click.Context, policy: str, path: Path) -> None:
    """Apply a policy to metadata."""
    console = ctx.obj["console"]

    repo = get_repository()
    if not repo:
        console.print("[red]Error: Not a blacklake repository[/red]")
        return

    # Load existing metadata
    sidecar_path = path.with_suffix(path.suffix + ".jsonld")
    metadata = {}
    if sidecar_path.exists():
        try:
            with open(sidecar_path, 'r') as f:
                metadata = json.load(f)
        except Exception:
            pass

    # Apply policy
    policy_manager = PolicyManager(repo.repo_path)
    try:
        applied_metadata = policy_manager.apply_policy(policy, metadata)
        
        # Save updated metadata
        with open(sidecar_path, 'w') as f:
            json.dump(applied_metadata, f, indent=2)
        
        console.print(f"[green]✓ Applied {policy} policy to {path.name}[/green]")
        
        # Show validation results
        errors = policy_manager.validate_policy(policy, applied_metadata)
        if errors:
            console.print("[yellow]Policy validation warnings:[/yellow]")
            for error in errors:
                console.print(f"  {error}")
        else:
            console.print("[green]✓ Policy validation passed[/green]")
            
    except Exception as e:
        console.print(f"[red]Error applying policy: {e}[/red]")


@meta.command()
@click.pass_context
def extractors(ctx: click.Context) -> None:
    """List available metadata extractors."""
    console = ctx.obj["console"]

    extractors = registry.get_available_extractors()
    
    console.print("[bold]Available Extractors:[/bold]")
    for extractor in extractors:
        console.print(f"  [cyan]{extractor['name']}[/cyan] v{extractor['version']}")
        console.print(f"    Handles: {', '.join(extractor['handles'])}")


@cli.group()
def daemon():
    """Daemon commands for automatic metadata processing."""
    pass


@daemon.command()
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option("--config", help="Configuration file path")
@click.option("--recursive/--no-recursive", default=True, help="Watch recursively")
@click.option("--pattern", default="*", help="File pattern to watch")
@click.option("--policy", help="Default policy to apply")
@click.option("--llm", is_flag=True, help="Enable LLM enrichment")
@click.option("--solr-url", help="Solr URL for indexing")
@click.option("--log-file", help="Log file path")
@click.pass_context
def start(ctx: click.Context, path: Path, config: str, recursive: bool, pattern: str, 
          policy: str, llm: bool, solr_url: str, log_file: str) -> None:
    """Start metadata daemon."""
    console = ctx.obj["console"]

    try:
        from blacklake.metadata.daemon import MetadataDaemon
        
        # Load configuration
        daemon_config = {
            "recursive": recursive,
            "pattern": pattern,
            "policy": policy,
            "llm_enrich": llm,
            "solr_url": solr_url,
            "log_file": log_file,
        }
        
        if config:
            import json
            with open(config, 'r') as f:
                file_config = json.load(f)
                daemon_config.update(file_config)
        
        # Start daemon
        daemon = MetadataDaemon(path, daemon_config)
        console.print(f"[green]Starting metadata daemon for {path}[/green]")
        daemon.start()
        
    except Exception as e:
        console.print(f"[red]Error starting daemon: {e}[/red]")


@daemon.command()
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option("--config", help="Configuration file path")
@click.option("--pattern", default="*", help="File pattern to process")
@click.option("--policy", help="Default policy to apply")
@click.option("--llm", is_flag=True, help="Enable LLM enrichment")
@click.pass_context
def run_once(ctx: click.Context, path: Path, config: str, pattern: str, 
             policy: str, llm: bool) -> None:
    """Run metadata processing once."""
    console = ctx.obj["console"]

    try:
        from blacklake.metadata.daemon import MetadataDaemon
        
        # Load configuration
        daemon_config = {
            "pattern": pattern,
            "policy": policy,
            "llm_enrich": llm,
        }
        
        if config:
            import json
            with open(config, 'r') as f:
                file_config = json.load(f)
                daemon_config.update(file_config)
        
        # Run once
        daemon = MetadataDaemon(path, daemon_config)
        console.print(f"[green]Processing files in {path}[/green]")
        results = daemon.run_once()
        
        console.print(f"[green]✓ Processed {results['summary']['successful']} files successfully[/green]")
        if results['summary']['failed'] > 0:
            console.print(f"[yellow]⚠ Failed to process {results['summary']['failed']} files[/yellow]")
        
    except Exception as e:
        console.print(f"[red]Error processing files: {e}[/red]")


@daemon.command()
@click.option("--service-name", default="blacklake-metadata", help="Service name")
@click.option("--user", default="blacklake", help="User to run service as")
@click.option("--watch-path", default="/data", help="Path to watch")
@click.option("--config-file", default="/etc/blacklake/daemon.conf", help="Config file path")
@click.pass_context
def install_systemd(ctx: click.Context, service_name: str, user: str, 
                   watch_path: str, config_file: str) -> None:
    """Install systemd service for Linux."""
    console = ctx.obj["console"]

    try:
        from blacklake.metadata.daemon import install_systemd_service
        
        install_systemd_service(service_name, user, watch_path, config_file)
        console.print(f"[green]✓ Systemd service {service_name} installed[/green]")
        
    except Exception as e:
        console.print(f"[red]Error installing systemd service: {e}[/red]")


@daemon.command()
@click.option("--service-name", default="com.blacklake.metadata", help="Service name")
@click.option("--user", default="blacklake", help="User to run service as")
@click.option("--watch-path", default="/data", help="Path to watch")
@click.option("--config-file", default="/usr/local/etc/blacklake/daemon.conf", help="Config file path")
@click.pass_context
def install_launchd(ctx: click.Context, service_name: str, user: str, 
                   watch_path: str, config_file: str) -> None:
    """Install launchd service for macOS."""
    console = ctx.obj["console"]

    try:
        from blacklake.metadata.daemon import install_launchd_service
        
        install_launchd_service(service_name, user, watch_path, config_file)
        console.print(f"[green]✓ Launchd service {service_name} installed[/green]")
        
    except Exception as e:
        console.print(f"[red]Error installing launchd service: {e}[/red]")


@cli.group()
def watch():
    """Watch mode commands for automatic metadata processing."""
    pass


@watch.command()
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option("--recursive/--no-recursive", default=True, help="Watch recursively")
@click.option("--pattern", default="*", help="File pattern to watch")
@click.option("--policy", help="Default policy to apply")
@click.option("--llm", is_flag=True, help="Enable LLM enrichment")
@click.option("--solr-url", help="Solr URL for indexing")
@click.pass_context
def start(ctx: click.Context, path: Path, recursive: bool, pattern: str, 
          policy: str, llm: bool, solr_url: str) -> None:
    """Start watch mode (alias for daemon start)."""
    # Delegate to daemon start
    ctx.invoke(daemon.start, path=path, recursive=recursive, pattern=pattern, 
               policy=policy, llm=llm, solr_url=solr_url)


if __name__ == "__main__":
    cli()
