"""
Prompt Vault CLI - Main Entry Point

A CLI tool to save, tag, search, and version your best prompts.
"""

import typer
import sys
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt

from prompt_vault.core.vault import Vault
from prompt_vault.core.search import search_prompts
from prompt_vault.core.versioning import VersionManager
from prompt_vault.core.config import Config
from prompt_vault.utils.clipboard import copy_to_clipboard
from prompt_vault.utils.output import (
    display_prompt,
    display_table,
    display_tags,
    display_versions,
    success_message,
    error_message,
)

app = typer.Typer(
    name="vault",
    help="Save, tag, search, and version your best prompts",
    add_completion=False,
)
console = Console()

# Initialize vault
vault = Vault()
config = Config()


@app.command()
def create(
    name: str = typer.Option(..., "--name", "-n", help="Name for the prompt"),
    tags: str = typer.Option("", "--tags", "-t", help="Comma-separated tags"),
    file: str = typer.Option(None, "--file", "-f", help="Read prompt from file"),
    message: str = typer.Option("Initial version", "--message", "-m", help="Version message"),
):
    """Create a new prompt entry."""
    try:
        # Get content
        if file:
            with open(file, "r") as f:
                content = f.read()
        elif not sys.stdin.isatty():
            content = sys.stdin.read()
        else:
            content = Prompt.ask("Enter prompt content (or press Enter for empty)")

        # Parse tags
        tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []

        # Save
        result = vault.create(name, content, tag_list, message)

        if result["success"]:
            success_message(f"Created prompt '{name}' with {len(tag_list)} tags")
            if tag_list:
                console.print(f"  Tags: {', '.join(tag_list)}")
        else:
            error_message(result.get("error", "Failed to create prompt"))
            raise typer.Exit(1)

    except Exception as e:
        error_message(f"Error: {str(e)}")
        raise typer.Exit(1)


@app.command()
def get(
    name: str = typer.Argument(..., help="Name of the prompt"),
    no_copy: bool = typer.Option(False, "--no-copy", help="Don't copy to clipboard"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show metadata"),
    version: int = typer.Option(None, "--version", help="Get specific version"),
):
    """Get prompt content (copies to clipboard)."""
    try:
        result = vault.get(name, version=version)

        if result["success"]:
            prompt = result["prompt"]
            content = prompt["content"]

            # Display
            if verbose:
                display_prompt(prompt)
            else:
                console.print(Panel(content, title=f"[bold]{name}[/bold]", border_style="blue"))

            # Copy to clipboard
            if not no_copy:
                copy_to_clipboard(content)
                success_message("Copied to clipboard!")
        else:
            error_message(result.get("error", "Prompt not found"))
            raise typer.Exit(1)

    except Exception as e:
        error_message(f"Error: {str(e)}")
        raise typer.Exit(1)


@app.command()
def search(
    query: str = typer.Argument(None, help="Search query"),
    tags: str = typer.Option("", "--tags", help="Filter by tags"),
    tag: str = typer.Option("", "--tag", "-t", help="Filter by single tag"),
    limit: int = typer.Option(10, "--limit", "-l", help="Max results"),
):
    """Fuzzy search prompts by keyword or tag."""
    try:
        # Combine tag filters
        tag_filter = []
        if tags:
            tag_filter = [t.strip() for t in tags.split(",") if t.strip()]
        if tag:
            tag_filter.append(tag.strip())

        results = search_prompts(vault.list_all()["prompts"], query, tag_filter, limit)

        if not results:
            console.print("[yellow]No results found[/yellow]")
            return

        # Display results
        table = Table(title=f"Search Results ({len(results)} found)")
        table.add_column("Name", style="cyan")
        table.add_column("Tags", style="green")
        table.add_column("Score", style="yellow")
        table.add_column("Preview", style="dim")

        for r in results:
            preview = r["prompt"]["content"][:50].replace("\n", " ") + "..."
            table.add_row(
                r["prompt"]["name"],
                ", ".join(r["prompt"].get("tags", [])),
                f"{r['score']:.1f}",
                preview,
            )

        console.print(table)

    except Exception as e:
        error_message(f"Error: {str(e)}")
        raise typer.Exit(1)


@app.command()
def list(
    show_tags: bool = typer.Option(False, "--tags", help="Show tags column"),
    limit: int = typer.Option(50, "--limit", "-l", help="Max results"),
):
    """List all prompts."""
    try:
        result = vault.list_all()

        if not result["prompts"]:
            console.print("[yellow]No prompts in vault[/yellow]")
            return

        table = Table(title=f"Prompt Vault ({len(result['prompts'])} prompts)")
        table.add_column("Name", style="cyan")
        if show_tags:
            table.add_column("Tags", style="green")
        table.add_column("Version", style="yellow")
        table.add_column("Updated", style="dim")

        for prompt in result["prompts"][:limit]:
            row = [prompt["name"]]
            if show_tags:
                row.append(", ".join(prompt.get("tags", [])))
            row.append(str(prompt.get("version", 1)))
            row.append(prompt.get("updated_at", "")[:10])
            table.add_row(*row)

        console.print(table)

    except Exception as e:
        error_message(f"Error: {str(e)}")
        raise typer.Exit(1)


@app.command()
def tags(
    count: bool = typer.Option(False, "--count", "-c", help="Show usage count"),
):
    """List all tags."""
    try:
        result = vault.list_all()
        tag_counts = {}

        for prompt in result["prompts"]:
            for tag in prompt.get("tags", []):
                tag_counts[tag] = tag_counts.get(tag, 0) + 1

        if not tag_counts:
            console.print("[yellow]No tags found[/yellow]")
            return

        display_tags(tag_counts, show_count=count)

    except Exception as e:
        error_message(f"Error: {str(e)}")
        raise typer.Exit(1)


@app.command()
def version(
    name: str = typer.Argument(..., help="Prompt name"),
    diff: int = typer.Option(None, "--diff", "-d", help="Show diff with version"),
    revert: int = typer.Option(None, "--revert", "-r", help="Revert to version"),
):
    """View version history, diff, or revert."""
    try:
        vm = VersionManager(vault.data_dir)

        if revert:
            result = vm.revert(name, revert)
            if result["success"]:
                success_message(f"Reverted '{name}' to version {revert}")
            else:
                error_message(result.get("error", "Failed to revert"))
                raise typer.Exit(1)
            return

        history = vm.get_history(name)

        if not history:
            error_message(f"No version history for '{name}'")
            raise typer.Exit(1)

        display_versions(name, history, show_diff=diff)

    except Exception as e:
        error_message(f"Error: {str(e)}")
        raise typer.Exit(1)


@app.command()
def export(
    output: str = typer.Option("vault_export.yaml", "--output", "-o", help="Output file"),
    fmt: str = typer.Option("yaml", "--format", help="Format: yaml or json"),
):
    """Export vault to file."""
    try:
        result = vault.list_all()
        fmt = fmt.lower()

        if fmt == "json":
            import json

            output = output.replace(".yaml", ".json")
            with open(output, "w") as f:
                json.dump(result, f, indent=2)
        else:
            import yaml

            with open(output, "w") as f:
                yaml.dump(result, f, default_flow_style=False)

        success_message(f"Exported {len(result['prompts'])} prompts to {output}")

    except Exception as e:
        error_message(f"Error: {str(e)}")
        raise typer.Exit(1)


@app.command()
def import_(
    file: str = typer.Argument(..., help="File to import"),
    merge: bool = typer.Option(False, "--merge", "-m", help="Don't overwrite existing"),
):
    """Import prompts from file."""
    try:
        import os

        if not os.path.exists(file):
            error_message(f"File not found: {file}")
            raise typer.Exit(1)

        if file.endswith(".json"):
            import json

            with open(file, "r") as f:
                data = json.load(f)
        else:
            import yaml

            with open(file, "r") as f:
                data = yaml.safe_load(f)

        prompts = data.get("prompts", [])
        imported = 0
        skipped = 0

        for prompt in prompts:
            result = vault.create(
                prompt["name"],
                prompt["content"],
                prompt.get("tags", []),
                f"Imported from {file}",
                force=not merge,
            )
            if result["success"]:
                imported += 1
            else:
                skipped += 1

        success_message(f"Imported {imported} prompts ({skipped} skipped)")

    except Exception as e:
        error_message(f"Error: {str(e)}")
        raise typer.Exit(1)


@app.command()
def delete(
    name: str = typer.Argument(..., help="Prompt name"),
    confirm: bool = typer.Option(False, "--confirm", "-y", help="Skip confirmation"),
):
    """Delete a prompt."""
    try:
        if not confirm:
            if not typer.confirm(f"Delete prompt '{name}'?"):
                console.print("[yellow]Cancelled[/yellow]")
                return

        result = vault.delete(name)

        if result["success"]:
            success_message(f"Deleted prompt '{name}'")
        else:
            error_message(result.get("error", "Failed to delete"))
            raise typer.Exit(1)

    except Exception as e:
        error_message(f"Error: {str(e)}")
        raise typer.Exit(1)


if __name__ == "__main__":
    # If no arguments, run TUI
    if len(sys.argv) == 1:
        from prompt_vault.vault_tui import tui
        tui()
    else:
        app()
