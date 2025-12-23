#!/usr/bin/env python3
"""
Skills Extraction Pipeline CLI
==============================

Command-line interface for the skills extraction pipeline.

Usage:
    python scripts/cli.py run --config configs/config.yaml
    python scripts/cli.py validate --config configs/config.yaml
    python scripts/cli.py info --file data/01_raw/jobs.csv
"""

import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

# Add src to path for development
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

app = typer.Typer(
    name="skills-extract",
    help="🎯 Skills Extraction Pipeline - Extract skills from job descriptions",
    add_completion=False,
)
console = Console()


def print_banner() -> None:
    """Print the application banner."""
    console.print(
        Panel.fit(
            "[bold blue]🎯 Skills Extraction Pipeline[/bold blue]\n"
            "[dim]Industry-grade skills extraction from job descriptions[/dim]",
            border_style="blue",
        )
    )


def print_success(message: str) -> None:
    """Print a success message."""
    console.print(f"[green]✓[/green] {message}")


def print_error(message: str) -> None:
    """Print an error message."""
    console.print(f"[red]✗[/red] {message}")


def print_warning(message: str) -> None:
    """Print a warning message."""
    console.print(f"[yellow]![/yellow] {message}")


@app.command()
def run(
    config: Path = typer.Option(
        Path("configs/config.yaml"),
        "--config",
        "-c",
        help="Path to configuration file",
        exists=True,
    ),
    input_file: Optional[Path] = typer.Option(
        None,
        "--input",
        "-i",
        help="Override input file path",
    ),
    limit: Optional[int] = typer.Option(
        None,
        "--limit",
        "-l",
        help="Limit number of records to process",
        min=1,
    ),
    preview: bool = typer.Option(
        False,
        "--preview",
        "-p",
        help="Preview mode - process but don't write output",
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose",
        "-v",
        help="Enable verbose logging",
    ),
) -> None:
    """Run the skills extraction pipeline."""
    from skills_extraction.pipeline import ExtractionPipeline
    from skills_extraction.utils.logger import setup_logging

    print_banner()

    # Setup logging
    log_level = "DEBUG" if verbose else "INFO"
    setup_logging(level=log_level, format="console")

    try:
        # Create and run pipeline
        console.print(f"\n[dim]Loading configuration from {config}...[/dim]")
        pipeline = ExtractionPipeline.from_config(config)

        console.print("[dim]Starting extraction...[/dim]\n")
        result = pipeline.run(
            input_path=input_file,
            preview=preview,
            limit=limit,
        )

        # Print results
        console.print("\n")
        if result.success:
            _print_results_table(result)
            print_success("Pipeline completed successfully!")
        else:
            print_error("Pipeline failed!")
            for error in result.errors:
                console.print(f"  [red]• {error}[/red]")
            raise typer.Exit(1)

    except Exception as e:
        print_error(f"Pipeline failed: {e}")
        if verbose:
            console.print_exception()
        raise typer.Exit(1)


def _print_results_table(result) -> None:  # type: ignore[no-untyped-def]
    """Print results in a nice table."""
    table = Table(title="Extraction Results", show_header=True, header_style="bold cyan")
    table.add_column("Metric", style="dim")
    table.add_column("Value", justify="right")

    table.add_row("Records Processed", f"{result.records_processed:,}")
    table.add_row("Total Skills Extracted", f"{result.total_skills:,}")
    table.add_row("Unique Skills", f"{result.unique_skills:,}")
    table.add_row("Time Elapsed", f"{result.elapsed_seconds:.2f}s")

    if result.output_file:
        table.add_row("Output File", str(result.output_file))

    console.print(table)


@app.command()
def validate(
    config: Path = typer.Option(
        Path("configs/config.yaml"),
        "--config",
        "-c",
        help="Path to configuration file",
        exists=True,
    ),
) -> None:
    """Validate configuration file."""
    from skills_extraction.config.loader import load_config

    print_banner()

    try:
        console.print(f"\n[dim]Validating {config}...[/dim]\n")
        cfg = load_config(config)

        # Print configuration summary
        table = Table(title="Configuration Summary", show_header=True, header_style="bold cyan")
        table.add_column("Setting", style="dim")
        table.add_column("Value")

        table.add_row("Input File", str(cfg.input.file_path))
        table.add_row("Text Column", cfg.input.text_column)
        table.add_row("ID Column", cfg.input.id_column or "Auto-generated")
        table.add_row("Output File", str(cfg.output.file_path))
        table.add_row("Output Format", cfg.output.format)
        table.add_row("Record Limit", str(cfg.processing.limit) or "None")

        console.print(table)
        print_success("Configuration is valid!")

    except Exception as e:
        print_error(f"Configuration error: {e}")
        raise typer.Exit(1)


@app.command()
def info(
    file: Path = typer.Argument(
        ...,
        help="Path to data file",
        exists=True,
    ),
) -> None:
    """Show information about a data file."""
    from skills_extraction.data.readers import get_file_info

    print_banner()

    try:
        console.print(f"\n[dim]Analyzing {file}...[/dim]\n")
        info_dict = get_file_info(file)

        table = Table(title="File Information", show_header=True, header_style="bold cyan")
        table.add_column("Property", style="dim")
        table.add_column("Value")

        table.add_row("File Name", info_dict["name"])
        table.add_row("Extension", info_dict["extension"])
        table.add_row("Size", f"{info_dict['size_mb']} MB")
        table.add_row("Rows", str(info_dict.get("row_count", "Unknown")))
        table.add_row("Columns", str(len(info_dict.get("columns", []))))

        console.print(table)

        if "columns" in info_dict and isinstance(info_dict["columns"], list):
            console.print("\n[bold]Columns:[/bold]")
            for col in info_dict["columns"]:
                console.print(f"  • {col}")

    except Exception as e:
        print_error(f"Error reading file: {e}")
        raise typer.Exit(1)


@app.command()
def report(
    input_file: Path = typer.Option(
        Path("data/03_processed/extracted_skills.csv"),
        "--input",
        "-i",
        help="Path to extracted skills CSV",
        exists=True,
    ),
    top_n: int = typer.Option(
        20,
        "--top",
        "-n",
        help="Number of top skills to show",
        min=1,
        max=100,
    ),
) -> None:
    """Generate and display extraction report."""
    import pandas as pd

    from skills_extraction.analytics import get_skills_summary, get_skill_frequencies

    print_banner()

    try:
        console.print(f"\n[dim]Loading {input_file}...[/dim]\n")
        df = pd.read_csv(input_file)

        # Parse skills column
        if "extracted_skills" in df.columns:
            df["extracted_skills"] = df["extracted_skills"].apply(
                lambda x: x.split(", ") if isinstance(x, str) and x else []
            )

        # Get summary
        summary = get_skills_summary(df)

        # Summary table
        table = Table(title="Extraction Summary", show_header=True, header_style="bold cyan")
        table.add_column("Metric", style="dim")
        table.add_column("Value", justify="right")

        for key, value in summary.items():
            table.add_row(key.replace("_", " ").title(), str(value))

        console.print(table)

        # Top skills table
        frequencies = get_skill_frequencies(df, top_n=top_n)

        skills_table = Table(
            title=f"Top {top_n} Skills", show_header=True, header_style="bold cyan"
        )
        skills_table.add_column("Rank", style="dim", justify="right")
        skills_table.add_column("Skill")
        skills_table.add_column("Count", justify="right")

        for rank, (skill, count) in enumerate(frequencies.items(), 1):
            skills_table.add_row(str(rank), skill, str(count))

        console.print("\n")
        console.print(skills_table)

    except Exception as e:
        print_error(f"Error generating report: {e}")
        raise typer.Exit(1)


@app.command()
def version() -> None:
    """Show version information."""
    try:
        from skills_extraction import __version__

        version_str = __version__
    except ImportError:
        version_str = "unknown"

    console.print(f"Skills Extraction Pipeline v{version_str}")


if __name__ == "__main__":
    app()
