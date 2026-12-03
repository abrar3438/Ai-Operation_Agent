from __future__ import annotations

from typing import Any

from app.models.adapter import ModelAdapter, ModelMessage, ModelResponse


class FakeModelAdapter(ModelAdapter):
    def __init__(self, responses: list[ModelResponse] | None = None):
        self.responses = responses or []
        self.call_count = 0
        self.last_messages: list[ModelMessage] | None = None
        self.last_tools: list[dict[str, Any]] | None = None

    def get_provider_name(self) -> str:
        return "fake"

    def validate_config(self) -> None:
        pass

    async def chat(
        self, messages: list[ModelMessage], tools: list[dict[str, Any]] | None = None
    ) -> ModelResponse:
        self.last_messages = messages
        self.last_tools = tools
        self.call_count += 1

        if self.responses:
            return self.responses.pop(0)

        # Default: no tool calls, empty response
        return ModelResponse(content="I don't have a response configured.")

    def set_responses(self, responses: list[ModelResponse]) -> None:
        self.responses = responses
