"""Pydantic models for structured evaluation output."""

from __future__ import annotations

from pydantic import BaseModel, Field


class DimensionScore(BaseModel):
    """A score for a single evaluation dimension."""

    name: str = Field(description="Name of the dimension being scored")
    score: int = Field(ge=1, le=10, description="Score from 1-10")
    reasoning: str = Field(description="Explanation for the score")


class AgentEvaluation(BaseModel):
    """Structured evaluation from a single agent."""

    agent_name: str = Field(description="Name of the evaluating agent")
    dimensions: list[DimensionScore] = Field(description="Scored dimensions")
    summary: str = Field(description="Overall summary of findings")
    strengths: list[str] = Field(description="Key strengths identified")
    weaknesses: list[str] = Field(description="Key weaknesses identified")
    suggestions: list[str] = Field(description="Actionable suggestions for improvement")

    @property
    def average_score(self) -> float:
        if not self.dimensions:
            return 0.0
        return sum(d.score for d in self.dimensions) / len(self.dimensions)


class FinalReport(BaseModel):
    """Aggregated report from all agents."""

    repo_path: str = Field(description="Path to the evaluated repository")
    evaluations: list[AgentEvaluation] = Field(description="Individual agent evaluations")
    overall_score: float = Field(description="Weighted overall score")
    executive_summary: str = Field(description="High-level summary across all dimensions")
    errors: list[str] = Field(default_factory=list, description="Errors from failed agents")

    @classmethod
    def from_evaluations(
        cls,
        repo_path: str,
        evaluations: list[AgentEvaluation],
        errors: list[str] | None = None,
    ) -> FinalReport:
        if evaluations:
            overall = sum(e.average_score for e in evaluations) / len(evaluations)
        else:
            overall = 0.0

        all_strengths = []
        all_weaknesses = []
        for e in evaluations:
            all_strengths.extend(e.strengths[:2])
            all_weaknesses.extend(e.weaknesses[:2])

        summary_parts = [f"Evaluated {len(evaluations)} dimensions."]
        if all_strengths:
            summary_parts.append(f"Key strengths: {'; '.join(all_strengths[:4])}.")
        if all_weaknesses:
            summary_parts.append(f"Key weaknesses: {'; '.join(all_weaknesses[:4])}.")
        summary_parts.append(f"Overall score: {overall:.1f}/10.")

        return cls(
            repo_path=repo_path,
            evaluations=evaluations,
            overall_score=round(overall, 2),
            executive_summary=" ".join(summary_parts),
            errors=errors or [],
        )


# Tool schema used by Claude API for structured output
EVALUATION_TOOL_SCHEMA = {
    "name": "submit_evaluation",
    "description": "Submit a structured evaluation of the research repository.",
    "input_schema": AgentEvaluation.model_json_schema(),
}
