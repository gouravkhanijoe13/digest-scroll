"""Stage 6 — Accuracy judge (LLM-as-judge).

For each slide, the judge sees the slide and ONLY the source chunks it claims to
be grounded in, then scores faithfulness. In v0 this annotates rather than
blocks: verdicts are attached to each slide so the UI (or a human) can flag
low-confidence slides.
"""

from __future__ import annotations

import json

from ..agent import prompts
from ..llm import LLMClient
from ..models import ParsedDoc, Slide, SlideEvaluation, Verdict


def judge_slide(slide: Slide, doc: ParsedDoc, llm: LLMClient) -> SlideEvaluation:
    chunk_map = doc.chunk_map()
    source_text = "\n\n".join(
        chunk_map[cid].text for cid in slide.source_chunks if cid in chunk_map
    )
    if not source_text:
        # No grounding to check against — flag as drift rather than asserting grounded.
        return SlideEvaluation(
            verdict=Verdict.MINOR_DRIFT,
            reason="Slide cites no resolvable source chunks; grounding is unverifiable.",
        )

    slide_json = json.dumps(slide.model_dump(exclude={"evaluation", "source_chunks"}), indent=2)
    user = prompts.JUDGE_USER.format(slide=slide_json, source_text=source_text)
    return llm.structured(
        system=prompts.JUDGE_SYSTEM,
        user=user,
        schema_model=SlideEvaluation,
    )


def judge_deck(slides: list[Slide], doc: ParsedDoc, llm: LLMClient) -> list[Slide]:
    """Return slides with `evaluation` populated."""
    return [
        slide.model_copy(update={"evaluation": judge_slide(slide, doc, llm)}) for slide in slides
    ]
