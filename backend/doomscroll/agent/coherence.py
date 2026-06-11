"""Stage 5 — Coherence pass.

Reads the whole deck at once and repairs the seams that independent per-slide
writing leaves behind. Preserves each slide's type and grounding.
"""

from __future__ import annotations

import json

from pydantic import BaseModel

from ..llm import LLMClient
from ..models import Slide
from . import prompts


class _SlideList(BaseModel):
    """Wrapper so the structured-output schema is a single object."""

    slides: list[Slide]


def smooth(title: str, slides: list[Slide], llm: LLMClient) -> list[Slide]:
    if len(slides) < 2:
        return slides

    slides_json = json.dumps([s.model_dump(exclude={"evaluation"}) for s in slides], indent=2)
    user = prompts.COHERENCE_USER.format(title=title, slides=slides_json)
    result = llm.structured(
        system=prompts.COHERENCE_SYSTEM,
        user=user,
        schema_model=_SlideList,
    )
    return _reconcile(slides, result.slides)


def _reconcile(original: list[Slide], edited: list[Slide]) -> list[Slide]:
    """Force type and source_chunks back to the originals, position by position.

    The coherence pass is allowed to touch prose only; if it returns a different
    slide count we keep the originals to avoid silently dropping content.
    """
    if len(edited) != len(original):
        return original
    return [
        e.model_copy(update={"type": o.type, "source_chunks": o.source_chunks})
        for o, e in zip(original, edited, strict=True)
    ]
