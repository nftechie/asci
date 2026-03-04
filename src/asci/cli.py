"""CLI entry point — asci evaluate <path>."""

from __future__ import annotations

import asyncio
import subprocess
import sys
import tempfile
import uuid

import click
from rich.console import Console

from asci.config import DEFAULT_MODEL, MIN_SUBMIT_SCORE
from asci.orchestrator import run_evaluation
from asci.repo_reader import read_repo
from asci.report import export_json, render_report
from asci.scaffold import scaffold_repo
from asci.validator import validate_repo


@click.group()
def cli() -> None:
    """ASCI — AI Scientific Research Evaluator."""


@cli.command()
@click.argument("path", type=click.Path(exists=True))
@click.option("--model", "-m", default=DEFAULT_MODEL, help="Claude model to use.")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON to stdout.")
@click.option("--output", "-o", type=click.Path(), help="Write JSON report to file.")
def evaluate(path: str, model: str, as_json: bool, output: str | None) -> None:
    """Evaluate a scientific research repository."""
    console = Console(stderr=True) if as_json else Console()

    with console.status("[bold blue]Reading repository..."):
        try:
            context = read_repo(path)
        except ValueError as e:
            console.print(f"[red]Error:[/red] {e}")
            sys.exit(1)

    console.print(
        f"[dim]Read {len(context.files)} files "
        f"({context.total_chars:,} chars) from {context.repo_path}[/dim]"
    )

    with console.status("[bold blue]Running evaluation agents..."):
        report = asyncio.run(run_evaluation(context, model=model))

    if as_json or output:
        json_str = export_json(report, output_path=output)
        if as_json:
            click.echo(json_str)
        if output:
            console.print(f"[green]Report written to {output}[/green]")
    else:
        render_report(report, console=console)


# Alias: asci eval = asci evaluate
cli.add_command(evaluate, name="eval")


@cli.command()
@click.argument("path", type=click.Path())
def new(path: str) -> None:
    """Scaffold a new research repository with required files."""
    console = Console()
    created = scaffold_repo(path)

    if created:
        console.print(f"[green]Created research repo at {path}:[/green]")
        for item in created:
            console.print(f"  [dim]+ {item}[/dim]")
    else:
        console.print(f"[yellow]All files already exist at {path}[/yellow]")


@cli.command()
@click.option("--repo", required=True, help="Local path or GitHub URL to evaluate.")
@click.option("--model", "-m", default=DEFAULT_MODEL, help="Claude model to use.")
@click.option(
    "--min-score",
    default=MIN_SUBMIT_SCORE,
    type=float,
    help=f"Minimum overall score to accept (default {MIN_SUBMIT_SCORE}).",
)
def submit(repo: str, model: str, min_score: float) -> None:
    """Validate, evaluate, and submit a research repository to the journal."""
    console = Console()
    cleanup_dir = None

    # Clone if GitHub URL
    if "github.com" in repo:
        tmpdir = tempfile.mkdtemp(prefix="asci-submit-")
        cleanup_dir = tmpdir
        console.print(f"[dim]Cloning {repo}...[/dim]")
        try:
            subprocess.run(
                ["git", "clone", "--depth", "1", repo, tmpdir],
                check=True,
                capture_output=True,
                text=True,
            )
        except subprocess.CalledProcessError as e:
            console.print(f"[red]Failed to clone repository:[/red] {e.stderr.strip()}")
            sys.exit(1)
        local_path = tmpdir
    else:
        local_path = repo

    try:
        # Validate required files
        issues = validate_repo(local_path)
        if issues:
            console.print("[red]Repository is missing required files:[/red]")
            for issue in issues:
                console.print(f"  [red]✗[/red] {issue}")
            sys.exit(1)

        console.print("[green]✓ All required files present[/green]")

        # Run evaluation
        with console.status("[bold blue]Reading repository..."):
            try:
                context = read_repo(local_path)
            except ValueError as e:
                console.print(f"[red]Error:[/red] {e}")
                sys.exit(1)

        console.print(
            f"[dim]Read {len(context.files)} files "
            f"({context.total_chars:,} chars)[/dim]"
        )

        with console.status("[bold blue]Running evaluation agents..."):
            report = asyncio.run(run_evaluation(context, model=model))

        render_report(report, console=console)

        # Check score threshold
        if report.overall_score >= min_score:
            submission_id = str(uuid.uuid4())
            console.print()
            console.print(
                f"[bold green]✓ Submission accepted![/bold green] "
                f"Score: {report.overall_score:.1f} (threshold: {min_score})"
            )
            console.print(f"  Submission ID: [bold]{submission_id}[/bold]")
        else:
            console.print()
            console.print(
                f"[bold yellow]✗ Not ready for submission.[/bold yellow] "
                f"Score: {report.overall_score:.1f} (threshold: {min_score})"
            )
            console.print("  Review the report above and address the suggestions.")
            sys.exit(1)
    finally:
        if cleanup_dir:
            import shutil

            shutil.rmtree(cleanup_dir, ignore_errors=True)
