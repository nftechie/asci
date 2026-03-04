"""Tests for orchestrator module."""

from __future__ import annotations

import asyncio
from unittest.mock import AsyncMock, patch

from asci.models import AgentEvaluation, DimensionScore, FinalReport
from asci.orchestrator import run_evaluation
from asci.repo_reader import RepoContext


def _make_evaluation(name: str) -> AgentEvaluation:
    return AgentEvaluation(
        agent_name=name,
        dimensions=[
            DimensionScore(name="Test Dim", score=7, reasoning="Solid."),
        ],
        summary=f"{name} summary",
        strengths=["Good"],
        weaknesses=["Could improve"],
        suggestions=["Try harder"],
    )


def test_run_evaluation_all_succeed():
    context = RepoContext(repo_path="/tmp/test")

    mock_eval = AsyncMock(side_effect=[
        _make_evaluation("Hypothesis"),
        _make_evaluation("Evidence"),
        _make_evaluation("Implementation"),
        _make_evaluation("Novelty"),
    ])

    with patch("asci.orchestrator.HypothesisAgent") as h, \
         patch("asci.orchestrator.EvidenceAgent") as e, \
         patch("asci.orchestrator.ImplementationAgent") as i, \
         patch("asci.orchestrator.NoveltyAgent") as n:
        for mock_cls, name in zip([h, e, i, n], ["Hypothesis", "Evidence", "Implementation", "Novelty"]):
            instance = mock_cls.return_value
            instance.evaluate = mock_eval
            instance.name = name

        report = asyncio.run(run_evaluation(context))

    assert isinstance(report, FinalReport)
    assert len(report.evaluations) == 4
    assert report.overall_score == 7.0
    assert not report.errors


def test_run_evaluation_one_fails():
    context = RepoContext(repo_path="/tmp/test")

    call_count = 0

    async def side_effect(ctx):
        nonlocal call_count
        call_count += 1
        if call_count == 2:
            raise RuntimeError("API error")
        return _make_evaluation(f"Agent{call_count}")

    with patch("asci.orchestrator.HypothesisAgent") as h, \
         patch("asci.orchestrator.EvidenceAgent") as e, \
         patch("asci.orchestrator.ImplementationAgent") as i, \
         patch("asci.orchestrator.NoveltyAgent") as n:
        for mock_cls in [h, e, i, n]:
            instance = mock_cls.return_value
            instance.evaluate = AsyncMock(side_effect=side_effect)
            instance.name = "TestAgent"

        report = asyncio.run(run_evaluation(context))

    assert isinstance(report, FinalReport)
    assert len(report.evaluations) == 3
    assert len(report.errors) == 1
    assert "API error" in report.errors[0]


def test_final_report_from_evaluations():
    evals = [_make_evaluation("A"), _make_evaluation("B")]
    report = FinalReport.from_evaluations("/tmp/test", evals, errors=["oops"])
    assert report.overall_score == 7.0
    assert "oops" in report.errors
    assert "Overall score: 7.0/10" in report.executive_summary
