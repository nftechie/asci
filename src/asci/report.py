"""Rich terminal output and JSON export."""

from __future__ import annotations

import json
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from asci.models import AgentEvaluation, FinalReport


def _score_color(score: float) -> str:
    if score >= 8:
        return "green"
    if score >= 5:
        return "yellow"
    return "red"


def _render_agent(console: Console, evaluation: AgentEvaluation) -> None:
    """Render a single agent's evaluation as a Rich panel."""
    table = Table(show_header=True, header_style="bold cyan", expand=True)
    table.add_column("Dimension", style="bold")
    table.add_column("Score", justify="center", width=7)
    table.add_column("Reasoning")

    for dim in evaluation.dimensions:
        color = _score_color(dim.score)
        table.add_row(
            dim.name,
            Text(f"{dim.score}/10", style=f"bold {color}"),
            dim.reasoning,
        )

    avg = evaluation.average_score
    avg_color = _score_color(avg)

    parts = [table]

    if evaluation.strengths:
        strengths_text = "\n".join(f"  [green]+[/green] {s}" for s in evaluation.strengths)
        parts.append(Text(""))
        parts.append(Text("Strengths:", style="bold green"))
        console.print(Panel(
            "\n".join([
                str(table),
            ]),
            title=f"[bold]{evaluation.agent_name}[/bold] — avg [bold {avg_color}]{avg:.1f}/10[/bold {avg_color}]",
            border_style="blue",
        ))
        return

    console.print(Panel(
        table,
        title=f"[bold]{evaluation.agent_name}[/bold] — avg [bold {avg_color}]{avg:.1f}/10[/bold {avg_color}]",
        border_style="blue",
    ))


def render_report(report: FinalReport, console: Console | None = None) -> None:
    """Render the full report to the terminal using Rich."""
    console = console or Console()

    console.print()
    console.print(
        f"[bold blue]ASCI Research Evaluation[/bold blue] — {report.repo_path}",
    )
    console.print()

    for evaluation in report.evaluations:
        table = Table(show_header=True, header_style="bold cyan", expand=True)
        table.add_column("Dimension", style="bold")
        table.add_column("Score", justify="center", width=7)
        table.add_column("Reasoning")

        for dim in evaluation.dimensions:
            color = _score_color(dim.score)
            table.add_row(
                dim.name,
                Text(f"{dim.score}/10", style=f"bold {color}"),
                dim.reasoning,
            )

        avg = evaluation.average_score
        avg_color = _score_color(avg)

        console.print(Panel(
            table,
            title=f"[bold]{evaluation.agent_name}[/bold] — avg [bold {avg_color}]{avg:.1f}/10[/bold {avg_color}]",
            border_style="blue",
        ))

        if evaluation.strengths:
            for s in evaluation.strengths:
                console.print(f"  [green]+[/green] {s}")

        if evaluation.weaknesses:
            for w in evaluation.weaknesses:
                console.print(f"  [red]-[/red] {w}")

        if evaluation.suggestions:
            for s in evaluation.suggestions:
                console.print(f"  [yellow]>[/yellow] {s}")

        console.print()

    # Overall summary
    overall_color = _score_color(report.overall_score)
    console.print(Panel(
        f"[bold]Overall Score: [{overall_color}]{report.overall_score:.1f}/10[/{overall_color}][/bold]\n\n"
        f"{report.executive_summary}",
        title="[bold]Summary[/bold]",
        border_style="green",
    ))

    if report.errors:
        console.print()
        console.print("[bold red]Errors:[/bold red]")
        for err in report.errors:
            console.print(f"  [red]![/red] {err}")

    console.print()


def export_json(report: FinalReport, output_path: str | Path | None = None) -> str:
    """Export report as JSON. Returns the JSON string."""
    data = report.model_dump()
    json_str = json.dumps(data, indent=2)

    if output_path:
        Path(output_path).write_text(json_str)

    return json_str
