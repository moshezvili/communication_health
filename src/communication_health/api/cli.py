"""Command-line interface for communication health analyzer."""

import sys
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from communication_health.config import get_logger, setup_logging
from communication_health.domain.normalization import auto_detect_and_parse
from communication_health.workflows import analyze_conversation

app = typer.Typer(help="Communication Health Analyzer - Analyze digital conversations")
console = Console()
logger = get_logger(__name__)


@app.command()
def analyze(
    input_file: str = typer.Argument(
        ...,
        help="Path to conversation file, or '-' to read from stdin",
    ),
    output_format: str = typer.Option(
        "text",
        "--format",
        "-f",
        help="Output format: 'text' or 'json'",
    ),
    thread_id: str | None = typer.Option(
        None,
        "--thread-id",
        "-t",
        help="Thread ID for checkpointing (default: auto-generated)",
    ),
):
    """
    Analyze a conversation and output communication health assessment.
    """
    setup_logging()
    
    # Read input
    try:
        if input_file == "-":
            console.print("[yellow]Reading from stdin...[/yellow]")
            text = sys.stdin.read()
            conversation_id = "stdin"
        else:
            path = Path(input_file)
            if not path.exists():
                console.print(f"[red]Error: File not found: {input_file}[/red]")
                raise typer.Exit(1)
            text = path.read_text()
            conversation_id = path.stem
        
        console.print(f"[green]Loaded conversation: {len(text)} characters[/green]")
        
    except Exception as e:
        console.print(f"[red]Error reading input: {e}[/red]")
        raise typer.Exit(1) from e
    
    # Parse conversation
    try:
        conversation = auto_detect_and_parse(text, conversation_id)
        console.print(f"[green]Parsed {len(conversation.turns)} turns from {len(set(t.speaker for t in conversation.turns))} speakers[/green]")
    except Exception as e:
        console.print(f"[red]Error parsing conversation: {e}[/red]")
        raise typer.Exit(1) from e
    
    # Analyze
    try:
        console.print("[yellow]Analyzing conversation...[/yellow]")
        
        tid = thread_id or f"cli-{conversation_id}"
        result = analyze_conversation(conversation, thread_id=tid)
        
        if not result.health:
            console.print("[red]Error: Analysis did not produce health assessment[/red]")
            raise typer.Exit(1)
        
        health = result.health
        
        # Output
        if output_format == "json":
            print(health.model_dump_json(indent=2))
        else:
            # Text format
            console.print("\n" + "=" * 80)
            console.print("[bold cyan]COMMUNICATION HEALTH REPORT[/bold cyan]")
            console.print("=" * 80 + "\n")
            
            console.print(f"[bold]Overall Score:[/bold] {health.overall_score_1_to_5}/5")
            console.print(f"\n[bold]Summary:[/bold]\n{health.summary}\n")
            
            # Dimension table
            table = Table(title="Dimension Scores", show_header=True)
            table.add_column("Dimension", style="cyan", width=35)
            table.add_column("Score", style="magenta", justify="center", width=8)
            table.add_column("Explanation", style="white", width=50)
            
            for dim in health.dimensions:
                score_color = "green" if dim.score_1_to_5 >= 4 else "yellow" if dim.score_1_to_5 >= 3 else "red"
                table.add_row(
                    dim.label,
                    f"[{score_color}]{dim.score_1_to_5}/5[/{score_color}]",
                    dim.explanation[:100] + "..." if len(dim.explanation) > 100 else dim.explanation,
                )
            
            console.print(table)
            
            # Flags
            if health.global_flags:
                console.print(f"\n[bold]Global Flags:[/bold] {', '.join(health.global_flags)}")
            
            console.print("\n" + "=" * 80 + "\n")
        
        console.print("[green]Analysis complete![/green]")
        
    except Exception as e:
        console.print(f"[red]Error during analysis: {e}[/red]")
        logger.exception("Analysis failed")
        raise typer.Exit(1) from e


@app.command()
def version():
    """Show version information."""
    from communication_health import __version__
    console.print(f"Communication Health Analyzer v{__version__}")


def main():
    """Main entry point."""
    app()


if __name__ == "__main__":
    main()
