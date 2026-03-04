"""Programmatic entry point for library use."""

from __future__ import annotations

import asyncio
from pathlib import Path

from asci.models import FinalReport
from asci.orchestrator import run_evaluation
from asci.repo_reader import read_repo


def evaluate_repo(
    path: str | Path,
    model: str | None = None,
) -> FinalReport:
    """Evaluate a research repository and return a FinalReport.

    Args:
        path: Path to the git repository to evaluate.
        model: Claude model to use. Defaults to claude-sonnet-4-20250514.

    Returns:
        FinalReport with evaluations from all agents.
    """
    context = read_repo(path)
    return asyncio.run(run_evaluation(context, model=model))
