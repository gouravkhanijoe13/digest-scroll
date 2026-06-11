"""Stage 2 — Doc Analyzer.

The most important step: given the parsed document, figure out how a human would
teach it. A weak analysis caps the quality of everything downstream.
"""

from __future__ import annotations

from ..llm import LLMClient
from ..models import DocAnalysis, ParsedDoc
from . import prompts

# Keep the analyzer prompt bounded; the first N chunks carry the thesis and the
# hard parts for almost every document shape we target.
_MAX_CHUNKS_FOR_ANALYSIS = 40


def analyze(doc: ParsedDoc, llm: LLMClient) -> DocAnalysis:
    rendered_chunks = "\n\n".join(
        f"[{c.id}]" + (f" ({c.heading})" if c.heading else "") + f"\n{c.text}"
        for c in doc.chunks[:_MAX_CHUNKS_FOR_ANALYSIS]
    )
    user = prompts.ANALYZER_USER.format(
        title=doc.title,
        doc_type=doc.doc_type.value,
        chunks=rendered_chunks,
    )
    return llm.structured(
        system=prompts.ANALYZER_SYSTEM,
        user=user,
        schema_model=DocAnalysis,
    )
