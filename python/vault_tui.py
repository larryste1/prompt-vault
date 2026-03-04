"""
Prompt Vault - Interactive TUI

Run `vault` without arguments to open the interactive interface.
"""

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt
from rich.text import Text

from core.vault import Vault
from core.search import search_prompts
from utils.clipboard import copy_to_clipboard

app = typer.Typer(name="vault")
console = Console()

# Clear screen and show main menu
def clear_screen():
    console.clear()

def show_header():
    console.print(Panel.fit(
        "[bold blue]Prompt Vault[/bold blue]\n"
        "[dim]Save, tag, search, and version your best prompts[/dim]",
        border_style="blue"
    ))
    console.print()

def show_menu():
    console.print("[bold]Main Menu:[/bold]")
    console.print("  [cyan]1[/cyan] - List all prompts")
    console.print("  [cyan]2[/cyan] - Create new prompt")
    console.print("  [cyan]3[/cyan] - Search prompts")
    console.print("  [cyan]4[/cyan] - View tags")
    console.print("  [cyan]5[/cyan] - Get prompt (copy to clipboard)")
    console.print("  [cyan]6[/cyan] - Delete prompt")
    console.print("  [cyan]q[/cyan] - Quit")
    console.print()

def list_prompts(vault: Vault):
    result = vault.list_all()
    
    if not result["prompts"]:
        console.print("[yellow]No prompts in vault[/yellow]")
        return
    
    table = Table(title=f"Prompt Vault ({len(result['prompts'])} prompts)", show_lines=True)
    table.add_column("#", style="dim", width=3)
    table.add_column("Name", style="cyan")
    table.add_column("Tags", style="green")
    table.add_column("Version", style="yellow")
    table.add_column("Preview", style="dim")
    
    for i, prompt in enumerate(result["prompts"][:20], 1):
        preview = prompt["content"][:50].replace("\n", " ")
        table.add_row(
            str(i),
            prompt["name"],
            ", ".join(prompt.get("tags", [])) or "-",
            str(prompt.get("version", 1)),
            preview + "..." if len(prompt["content"]) > 50 else preview,
        )
    
    console.print(table)
    if len(result["prompts"]) > 20:
        console.print(f"[dim]... and {len(result['prompts']) - 20} more[/dim]")

def create_prompt(vault: Vault):
    console.print("\n[bold]Create New Prompt[/bold]\n")
    
    name = Prompt.ask("Prompt name")
    if not name:
        console.print("[yellow]Cancelled[/yellow]")
        return
    
    tags_input = Prompt.ask("Tags (comma-separated)", default="")
    tags = [t.strip() for t in tags_input.split(",") if t.strip()] if tags_input else []
    
    console.print("\n[dim]Enter prompt content (end with empty line):[/dim]")
    lines = []
    while True:
        try:
            line = input()
            if not line:
                break
            lines.append(line)
        except EOFError:
            break
    
    content = "\n".join(lines)
    if not content:
        console.print("[yellow]Cancelled - no content[/yellow]")
        return
    
    result = vault.create(name, content, tags, "Created via TUI")
    
    if result["success"]:
        console.print(f"\n[bold green]✓ Created '{name}'[/bold green]")
    else:
        console.print(f"\n[bold red]✗ Error: {result['error']}[/bold red]")

def search_prompts_tui(vault: Vault):
    console.print("\n[bold]Search Prompts[/bold]\n")
    
    query = Prompt.ask("Search query (leave empty for all)")
    tag_filter = Prompt.ask("Filter by tag (optional)", default="")
    
    result = vault.list_all()
    tags = [tag_filter.strip()] if tag_filter.strip() else []
    
    results = search_prompts(result["prompts"], query if query else None, tags, limit=20)
    
    if not results:
        console.print("[yellow]No results found[/yellow]")
        return
    
    table = Table(title=f"Search Results ({len(results)} found)", show_lines=True)
    table.add_column("Name", style="cyan")
    table.add_column("Tags", style="green")
    table.add_column("Score", style="yellow")
    table.add_column("Preview", style="dim")
    
    for r in results:
        preview = r["prompt"]["content"][:50].replace("\n", " ")
        table.add_row(
            r["prompt"]["name"],
            ", ".join(r["prompt"].get("tags", [])),
            f"{r['score']:.1f}",
            preview + "..." if len(r["prompt"]["content"]) > 50 else preview,
        )
    
    console.print(table)

def view_tags(vault: Vault):
    result = vault.list_all()
    tag_counts = {}
    
    for prompt in result["prompts"]:
        for tag in prompt.get("tags", []):
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
    
    if not tag_counts:
        console.print("[yellow]No tags found[/yellow]")
        return
    
    table = Table(title="Tags")
    table.add_column("Tag", style="green")
    table.add_column("Count", style="yellow", justify="right")
    
    for tag, count in sorted(tag_counts.items(), key=lambda x: x[1], reverse=True):
        table.add_row(tag, str(count))
    
    console.print(table)

def get_prompt(vault: Vault):
    console.print("\n[bold]Get Prompt[/bold]\n")
    
    name = Prompt.ask("Prompt name")
    if not name:
        return
    
    result = vault.get(name)
    
    if not result["success"]:
        console.print(f"[bold red]✗ {result['error']}[/bold red]")
        return
    
    prompt = result["prompt"]
    console.print(Panel(
        prompt["content"],
        title=f"[bold]{name}[/bold]",
        border_style="blue"
    ))
    
    if Prompt.ask("Copy to clipboard?", choices=["y", "n"], default="y") == "y":
        copy_to_clipboard(prompt["content"])
        console.print("[bold green]✓ Copied to clipboard![/bold green]")

def delete_prompt(vault: Vault):
    console.print("\n[bold]Delete Prompt[/bold]\n")
    
    name = Prompt.ask("Prompt name to delete")
    if not name:
        return
    
    if Prompt.ask(f"Really delete '{name}'?", choices=["y", "n"], default="n") != "y":
        console.print("[yellow]Cancelled[/yellow]")
        return
    
    result = vault.delete(name)
    
    if result["success"]:
        console.print(f"[bold green]✓ Deleted '{name}'[/bold green]")
    else:
        console.print(f"[bold red]✗ {result['error']}[/bold red]")

@app.command()
def tui():
    """Interactive TUI mode (default when no args)."""
    vault = Vault()
    
    while True:
        clear_screen()
        show_header()
        show_menu()
        
        choice = Prompt.ask("Select option", default="1")
        
        if choice == "q" or choice == "Q":
            console.print("\n[bold]Goodbye![/bold]")
            break
        elif choice == "1":
            list_prompts(vault)
            Prompt.ask("\nPress Enter to continue")
        elif choice == "2":
            create_prompt(vault)
            Prompt.ask("\nPress Enter to continue")
        elif choice == "3":
            search_prompts_tui(vault)
            Prompt.ask("\nPress Enter to continue")
        elif choice == "4":
            view_tags(vault)
            Prompt.ask("\nPress Enter to continue")
        elif choice == "5":
            get_prompt(vault)
            Prompt.ask("\nPress Enter to continue")
        elif choice == "6":
            delete_prompt(vault)
            Prompt.ask("\nPress Enter to continue")
        else:
            console.print("[red]Invalid option[/red]")
            Prompt.ask("Press Enter to continue")

# Make tui the default command when no args
def main():
    import sys
    if len(sys.argv) == 1:
        tui()
    else:
        app()

if __name__ == "__main__":
    main()
