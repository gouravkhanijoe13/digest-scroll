"""Pydantic data model shared across every pipeline stage.

Every boundary between stages is one of these types, so each artifact is
validated and JSON-serializable. The final `Deck` is the single output of the
whole system and the single input to the frontend.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field


class DocType(StrEnum):
    """Coarse document classification, detected by the parser."""

    RESEARCH_PAPER = "research_paper"
    BOOK_CHAPTER = "book_chapter"
    TECHNICAL_SPEC = "technical_spec"
    UNKNOWN = "unknown"


class SlideType(StrEnum):
    """The slide taxonomy. Each type has a distinct pedagogical purpose."""

    HOOK = "hook"
    PROBLEM = "problem"
    CONCEPT = "concept"
    INSIGHT = "insight"
    ANALOGY = "analogy"
    SO_WHAT = "so_what"
    TLDR = "tldr"


# ---------------------------------------------------------------------------
# Stage 1 — Parser output
# ---------------------------------------------------------------------------


class Chunk(BaseModel):
    """A structure-preserving slice of the source document.

    `id` is stable and is what every downstream slide references for grounding.
    """

    id: str
    text: str
    page: int
    heading: str | None = None


class ParsedDoc(BaseModel):
    title: str
    doc_type: DocType
    chunks: list[Chunk]

    def chunk_map(self) -> dict[str, Chunk]:
        return {c.id: c for c in self.chunks}


# ---------------------------------------------------------------------------
# Stage 2 — Analyzer output
# ---------------------------------------------------------------------------


class DocAnalysis(BaseModel):
    thesis: str = Field(description="The central idea in one or two sentences.")
    key_concepts: list[str] = Field(description="3-5 concepts a reader must understand.")
    assumed_knowledge: list[str] = Field(description="Prior knowledge the document assumes.")
    hard_parts: list[str] = Field(description="What is genuinely hard to grasp here.")


# ---------------------------------------------------------------------------
# Stage 3 — Planner output
# ---------------------------------------------------------------------------


class SlideStub(BaseModel):
    """A planned-but-unwritten slide: a type, a one-line idea, and its grounding."""

    type: SlideType
    core_idea: str
    sequence: int
    source_chunks: list[str] = Field(default_factory=list)


class SlidePlan(BaseModel):
    title: str
    hook: str = Field(description="One-line hook for the title slide.")
    stubs: list[SlideStub]


# ---------------------------------------------------------------------------
# Stage 4-6 — Slides, evaluation, and the final deck
# ---------------------------------------------------------------------------


class Verdict(StrEnum):
    GROUNDED = "grounded"
    MINOR_DRIFT = "minor_drift"
    MISREPRESENTS = "misrepresents"


class SlideEvaluation(BaseModel):
    verdict: Verdict
    reason: str


class Slide(BaseModel):
    """A fully written slide. The unit the frontend renders."""

    type: SlideType
    headline: str = Field(description="<= 8 words.")
    bullets: list[str] = Field(default_factory=list, description="<= 3 bullets, <= 12 words each.")
    aha: str = Field(description="The single 'aha moment' line.")
    analogy: str | None = Field(default=None, description="Optional analogy for abstract concepts.")
    source_chunks: list[str] = Field(default_factory=list)
    evaluation: SlideEvaluation | None = None


class Deck(BaseModel):
    """The end-to-end output: a swipeable story for one document."""

    title: str
    hook: str
    doc_type: DocType
    slides: list[Slide]
