"""Thin wrapper around the Anthropic SDK.

This is the single seam the whole pipeline talks to Claude through, and the
single thing the test suite mocks — so the pipeline is fully testable without
network access or an API key.

All structured stages use structured outputs (`output_config.format` with a
JSON schema) so responses validate against each stage's Pydantic model. No
assistant prefill, no fragile string parsing.
"""

from __future__ import annotations

import json
from typing import TypeVar

from anthropic import Anthropic
from pydantic import BaseModel

from .config import settings

T = TypeVar("T", bound=BaseModel)

# Non-streaming default. Decks are small; stages stay well under SDK timeouts.
_MAX_TOKENS = 8000


class LLMClient:
    """Wraps `messages.create` with a structured-output helper."""

    def __init__(self, model: str | None = None) -> None:
        self._client = Anthropic()  # reads ANTHROPIC_API_KEY from the environment
        self.model = model or settings.model

    def structured(
        self,
        *,
        system: str,
        user: str,
        schema_model: type[T],
    ) -> T:
        """Call Claude and parse the response into `schema_model`.

        Uses `output_config.format` so the model is constrained to the schema.
        """
        response = self._client.messages.create(
            model=self.model,
            max_tokens=_MAX_TOKENS,
            system=system,
            messages=[{"role": "user", "content": user}],
            output_config={
                "format": {
                    "type": "json_schema",
                    "schema": _schema_for(schema_model),
                }
            },
        )
        payload = _first_text(response)
        return schema_model.model_validate_json(payload)


def _schema_for(model: type[BaseModel]) -> dict:
    """JSON schema for a Pydantic model, with object closure the API requires."""
    schema = model.model_json_schema()
    _close_objects(schema)
    return schema


def _close_objects(node: object) -> None:
    """Recursively set additionalProperties:false on every object schema."""
    if isinstance(node, dict):
        if node.get("type") == "object" and "additionalProperties" not in node:
            node["additionalProperties"] = False
        for value in node.values():
            _close_objects(value)
    elif isinstance(node, list):
        for item in node:
            _close_objects(item)


def _first_text(response: object) -> str:
    """Extract the first text block's string from a Messages response."""
    for block in getattr(response, "content", []):
        if getattr(block, "type", None) == "text":
            return block.text
    # Fall back to a JSON dump if the SDK shape is unexpected (keeps tests honest).
    return json.dumps(getattr(response, "content", ""))
