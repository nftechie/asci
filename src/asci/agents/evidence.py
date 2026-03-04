"""Evidence evaluation agent — Data Sufficiency, Relevance, Statistical Rigor."""

from __future__ import annotations

from asci.agents.base import BaseAgent
from asci.repo_reader import RepoContext


class EvidenceAgent(BaseAgent):
    name = "Evidence"

    def system_prompt(self) -> str:
        return (
            "You are a scientific evidence evaluator. Your job is to assess the quality "
            "and sufficiency of evidence in a scientific repository.\n\n"
            "Evaluate across these three dimensions (score 1-10 each):\n"
            "1. **Data Sufficiency** — Is there enough data to support the claims? "
            "Are sample sizes adequate?\n"
            "2. **Relevance** — Is the evidence directly relevant to the hypothesis? "
            "Are the right variables measured?\n"
            "3. **Statistical Rigor** — Are appropriate statistical methods used? "
            "Are results properly analyzed with correct tests and reported uncertainties?\n\n"
            "Look at data files, analysis scripts, results, figures, and methodology descriptions. "
            "Be constructive but rigorous."
        )

    def build_messages(self, context: RepoContext) -> list[dict]:
        return [
            {
                "role": "user",
                "content": (
                    "Evaluate the evidence quality in this repository. "
                    "Use the submit_evaluation tool with agent_name='Evidence'.\n\n"
                    f"{context.as_prompt_context()}"
                ),
            }
        ]
