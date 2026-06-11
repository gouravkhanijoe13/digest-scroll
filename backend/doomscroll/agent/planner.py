"""Stage 3 — Slide Planner.

Produces the story arc as a typed outline *before* any prose is written. The
planner adapts the arc to the document type and grounds every stub in real
chunk IDs.
"""

from __future__ import annotations

from ..llm import LLMClient
from ..models import DocAnalysis, ParsedDoc, SlidePlan
from . import prompts


def plan(doc: ParsedDoc, analysis: DocAnalysis, llm: LLMClient) -> SlidePlan:
    chunk_index = "\n".join(f"{c.id}: {c.heading or '(no heading)'}" for c in doc.chunks)
    user = prompts.PLANNER_USER.format(
        title=doc.title,
        doc_type=doc.doc_type.value,
        thesis=analysis.thesis,
        key_concepts="; ".join(analysis.key_concepts),
        assumed_knowledge="; ".join(analysis.assumed_knowledge),
        hard_parts="; ".join(analysis.hard_parts),
        chunk_index=chunk_index,
    )
    result = llm.structured(
        system=prompts.PLANNER_SYSTEM,
        user=user,
        schema_model=SlidePlan,
    )
    return _sanitize(result, doc)


def _sanitize(planned: SlidePlan, doc: ParsedDoc) -> SlidePlan:
    """Drop hallucinated chunk references and renumber sequences."""
    valid_ids = set(doc.chunk_map())
    cleaned = []
    for i, stub in enumerate(planned.stubs):
        kept = [cid for cid in stub.source_chunks if cid in valid_ids]
        cleaned.append(stub.model_copy(update={"sequence": i, "source_chunks": kept}))
    return planned.model_copy(update={"stubs": cleaned})
