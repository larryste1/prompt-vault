"""
Prompt Vault - Output Utilities

Rich formatting for console output.
"""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

console = Console()


def display_prompt(prompt: dict) -> None:
    """Display a prompt with metadata."""
    console.print(
        Panel(
            prompt["content"],
            title=f"[bold cyan]{prompt['name']}[/bold cyan]",
            subtitle=f"v{prompt.get('version', 1)}",
            border_style="blue",
        )
    )

    # Metadata
    console.print(f"\n[dim]Tags:[/dim] {', '.join(prompt.get('tags', []))}")
    console.print(f"[dim]Created:[/dim] {prompt.get('created_at', 'N/A')[:19]}")
    console.print(f"[dim]Updated:[/dim] {prompt.get('updated_at', 'N/A')[:19]}")


def display_table(prompts: list, show_tags: bool = False) -> None:
    """Display prompts in a table."""
    table = Table(title=f"Prompt Vault ({len(prompts)} prompts)")
    table.add_column("Name", style="cyan")
    if show_tags:
        table.add_column("Tags", style="green")
    table.add_column("Version", style="yellow")
    table.add_column("Updated", style="dim")

    for prompt in prompts:
        row = [prompt["name"]]
        if show_tags:
            row.append(", ".join(prompt.get("tags", [])))
        row.append(str(prompt.get("version", 1)))
        row.append(prompt.get("updated_at", "")[:10])
        table.add_row(*row)

    console.print(table)


def display_tags(tag_counts: dict, show_count: bool = False) -> None:
    """Display tags with optional counts."""
    table = Table(title="Tags")
    table.add_column("Tag", style="green")
    if show_count:
        table.add_column("Count", style="yellow", justify="right")

    for tag, count in sorted(tag_counts.items(), key=lambda x: x[1], reverse=True):
        if show_count:
            table.add_row(tag, str(count))
        else:
            table.add_row(tag)

    console.print(table)


def display_versions(name: str, history: list, show_diff: int = None) -> None:
    """Display version history."""
    table = Table(title=f"Version History: {name}")
    table.add_column("Version", style="yellow", justify="right")
    table.add_column("Message", style="cyan")
    table.add_column("Timestamp", style="dim")

    for v in reversed(history):
        table.add_row(
            str(v["version"]),
            v.get("message", ""),
            v.get("timestamp", "")[:19],
        )

    console.print(table)

    if show_diff and len(history) >= show_diff:
        console.print("\n[bold]Diff from previous version:[/bold]\n")
        # Simple diff display
        current = history[-1]["content"] if history else ""
        target = history[show_diff - 1]["content"] if show_diff <= len(history) else ""

        if current and target:
            lines_current = current.splitlines()
            lines_target = target.splitlines()

            for i, (c, t) in enumerate(zip(lines_current, lines_target)):
                if c != t:
                    console.print(f"[red]- {t}[/red]")
                    console.print(f"[green]+ {c}[/green]")


def success_message(message: str) -> None:
    """Display success message."""
    console.print(f"[bold green]✓[/bold green] {message}")


def error_message(message: str) -> None:
    """Display error message."""
    console.print(f"[bold red]✗[/bold red] {message}")


def info_message(message: str) -> None:
    """Display info message."""
    console.print(f"[bold blue]ℹ[/bold blue] {message}")
