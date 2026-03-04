"""Base agent with Claude tool-use integration for structured output."""

from __future__ import annotations

from abc import ABC, abstractmethod

import anthropic

from asci.config import DEFAULT_MODEL, MAX_TOKENS
from asci.models import AgentEvaluation, EVALUATION_TOOL_SCHEMA
from asci.repo_reader import RepoContext


class BaseAgent(ABC):
    """Abstract base class for evaluation agents."""

    name: str = "base"

    def __init__(self, model: str = DEFAULT_MODEL) -> None:
        self.model = model
        self.client = anthropic.AsyncAnthropic()

    @abstractmethod
    def build_messages(self, context: RepoContext) -> list[dict]:
        """Build the messages list for the Claude API call."""

    @abstractmethod
    def system_prompt(self) -> str:
        """Return the system prompt for this agent."""

    async def evaluate(self, context: RepoContext) -> AgentEvaluation:
        """Run evaluation via Claude API with tool use for structured output."""
        messages = self.build_messages(context)

        response = await self.client.messages.create(
            model=self.model,
            max_tokens=MAX_TOKENS,
            system=self.system_prompt(),
            messages=messages,
            tools=[EVALUATION_TOOL_SCHEMA],
            tool_choice={"type": "tool", "name": "submit_evaluation"},
        )

        # Extract the tool use result
        for block in response.content:
            if block.type == "tool_use" and block.name == "submit_evaluation":
                return AgentEvaluation.model_validate(block.input)

        raise RuntimeError(f"{self.name} agent did not return a tool_use response")
