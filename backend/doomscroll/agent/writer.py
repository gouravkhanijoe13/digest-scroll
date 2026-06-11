"""Stage 4 — Slide Writer.

Writes each planned stub independently under a strict contract. Independence
keeps each call small and parallelizable; the coherence pass repairs flow.
"""

from __future__ import annotations

from ..llm import LLMClient
from ..models import ParsedDoc, Slide, SlideStub
from . import prompts


def write_slide(stub: SlideStub, doc: ParsedDoc, llm: LLMClient) -> Slide:
    source_text = _gather_source(stub, doc)
    user = prompts.WRITER_USER.format(
        slide_type=stub.type.value,
        core_idea=stub.core_idea,
        source_text=source_text or "(no source text available)",
    )
    slide = llm.structured(
        system=prompts.WRITER_SYSTEM,
        user=user,
        schema_model=Slide,
    )
    # Carry the stub's type and grounding through; the writer should not change them.
    return slide.model_copy(update={"type": stub.type, "source_chunks": stub.source_chunks})


def write_all(plan_stubs: list[SlideStub], doc: ParsedDoc, llm: LLMClient) -> list[Slide]:
    return [write_slide(stub, doc, llm) for stub in plan_stubs]


def _gather_source(stub: SlideStub, doc: ParsedDoc) -> str:
    chunk_map = doc.chunk_map()
    parts = [chunk_map[cid].text for cid in stub.source_chunks if cid in chunk_map]
    return "\n\n".join(parts)
