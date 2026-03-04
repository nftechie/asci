"""Implementation evaluation agent — Code Quality, Reproducibility, Correctness."""

from __future__ import annotations

from asci.agents.base import BaseAgent
from asci.repo_reader import RepoContext


class ImplementationAgent(BaseAgent):
    name = "Implementation"

    def system_prompt(self) -> str:
        return (
            "You are a scientific implementation evaluator. Your job is to assess the "
            "code quality and reproducibility of a scientific repository.\n\n"
            "Evaluate across these three dimensions (score 1-10 each):\n"
            "1. **Code Quality** — Is the code well-structured, documented, and maintainable? "
            "Are there tests?\n"
            "2. **Reproducibility** — Can the results be reproduced? Are there clear instructions, "
            "dependency specs, random seeds, and environment configs?\n"
            "3. **Correctness** — Does the code appear to correctly implement the described methods? "
            "Are there obvious bugs or logical errors?\n\n"
            "Focus on source code, notebooks, build files, and documentation. "
            "Be constructive but rigorous."
        )

    def build_messages(self, context: RepoContext) -> list[dict]:
        return [
            {
                "role": "user",
                "content": (
                    "Evaluate the implementation quality in this repository. "
                    "Use the submit_evaluation tool with agent_name='Implementation'.\n\n"
                    f"{context.as_prompt_context()}"
                ),
            }
        ]
