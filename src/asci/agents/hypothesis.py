"""Hypothesis evaluation agent — Clarity, Testability, Specificity, Falsifiability."""

from __future__ import annotations

from asci.agents.base import BaseAgent
from asci.repo_reader import RepoContext


class HypothesisAgent(BaseAgent):
    name = "Hypothesis"

    def system_prompt(self) -> str:
        return (
            "You are a scientific hypothesis evaluator. Your job is to assess the "
            "research hypothesis or central claim in a scientific repository.\n\n"
            "Evaluate across these four dimensions (score 1-10 each):\n"
            "1. **Clarity** — Is the hypothesis clearly stated and unambiguous?\n"
            "2. **Testability** — Can the hypothesis be empirically tested with the approach described?\n"
            "3. **Specificity** — Does the hypothesis make specific, measurable predictions?\n"
            "4. **Falsifiability** — Could evidence potentially disprove the hypothesis?\n\n"
            "Look for the hypothesis in README files, papers, abstracts, proposal documents, "
            "and introductory text. If no explicit hypothesis is found, evaluate the implicit "
            "research question. Be constructive but rigorous."
        )

    def build_messages(self, context: RepoContext) -> list[dict]:
        return [
            {
                "role": "user",
                "content": (
                    "Evaluate the research hypothesis in this repository. "
                    "Use the submit_evaluation tool with agent_name='Hypothesis'.\n\n"
                    f"{context.as_prompt_context()}"
                ),
            }
        ]
