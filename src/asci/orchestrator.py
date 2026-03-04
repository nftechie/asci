"""Orchestrator — runs agents concurrently and synthesizes results."""

from __future__ import annotations

import asyncio

from asci.agents import HypothesisAgent, EvidenceAgent, ImplementationAgent, NoveltyAgent
from asci.models import AgentEvaluation, FinalReport
from asci.repo_reader import RepoContext


async def run_evaluation(
    context: RepoContext,
    model: str | None = None,
) -> FinalReport:
    """Run all agents concurrently and produce a final report."""
    kwargs = {"model": model} if model else {}
    agents = [
        HypothesisAgent(**kwargs),
        EvidenceAgent(**kwargs),
        ImplementationAgent(**kwargs),
        NoveltyAgent(**kwargs),
    ]

    results = await asyncio.gather(
        *(agent.evaluate(context) for agent in agents),
        return_exceptions=True,
    )

    evaluations: list[AgentEvaluation] = []
    errors: list[str] = []

    for agent, result in zip(agents, results):
        if isinstance(result, Exception):
            errors.append(f"{agent.name}: {result}")
        else:
            evaluations.append(result)

    return FinalReport.from_evaluations(
        repo_path=context.repo_path,
        evaluations=evaluations,
        errors=errors,
    )
