"""Novelty evaluation agent — Originality, Significance, Prior Work Awareness."""

from __future__ import annotations

from asci.agents.base import BaseAgent
from asci.repo_reader import RepoContext


class NoveltyAgent(BaseAgent):
    name = "Novelty"

    def system_prompt(self) -> str:
        return (
            "You are a scientific novelty evaluator. Your job is to assess the originality "
            "and significance of a scientific repository's contribution.\n\n"
            "Evaluate across these three dimensions (score 1-10 each):\n"
            "1. **Originality** — Does this work present new ideas, methods, or findings? "
            "How does it differ from existing work?\n"
            "2. **Significance** — If the claims are true, how impactful would this be? "
            "Does it advance the field meaningfully?\n"
            "3. **Prior Work Awareness** — Does the work reference and build on relevant "
            "prior research? Are comparisons to baselines adequate?\n\n"
            "Look at papers, README files, related work sections, citations, and methodology. "
            "Be constructive but rigorous."
        )

    def build_messages(self, context: RepoContext) -> list[dict]:
        return [
            {
                "role": "user",
                "content": (
                    "Evaluate the novelty and originality of this repository. "
                    "Use the submit_evaluation tool with agent_name='Novelty'.\n\n"
                    f"{context.as_prompt_context()}"
                ),
            }
        ]
