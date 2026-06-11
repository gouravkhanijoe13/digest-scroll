"""Shared test fixtures.

`FakeLLM` stands in for `LLMClient` so the whole pipeline runs offline with no
API key. It returns a schema-valid object for each stage based on the requested
`schema_model`, so tests exercise real stage logic (sanitizing, reconciling,
grounding) without touching the network.
"""

from __future__ import annotations

import pytest

from doomscroll.models import (
    Chunk,
    DocAnalysis,
    DocType,
    ParsedDoc,
    Slide,
    SlideEvaluation,
    SlidePlan,
    SlideStub,
    SlideType,
    Verdict,
)


class FakeLLM:
    """A deterministic stand-in for LLMClient.

    Records calls and returns a canned, schema-valid instance per stage.
    """

    def __init__(self) -> None:
        self.model = "fake-model"
        self.calls: list[str] = []

    def structured(self, *, system: str, user: str, schema_model):  # noqa: ANN001
        name = schema_model.__name__
        self.calls.append(name)

        if name == "DocAnalysis":
            return DocAnalysis(
                thesis="Attention lets models weigh all tokens directly.",
                key_concepts=["self-attention", "positional encoding", "multi-head"],
                assumed_knowledge=["sequence modeling", "softmax"],
                hard_parts=["why scaled dot-product attention works"],
            )
        if name == "SlidePlan":
            return SlidePlan(
                title="Attention Is All You Need",
                hook="The paper that replaced recurrence with attention.",
                stubs=[
                    SlideStub(
                        type=SlideType.HOOK,
                        core_idea="Why this paper changed NLP.",
                        sequence=0,
                        # includes one bogus id to exercise the planner sanitizer
                        source_chunks=["c0", "c999"],
                    ),
                    SlideStub(
                        type=SlideType.CONCEPT,
                        core_idea="Self-attention weighs every token.",
                        sequence=1,
                        source_chunks=["c1"],
                    ),
                    SlideStub(
                        type=SlideType.TLDR,
                        core_idea="Three things to remember.",
                        sequence=2,
                        source_chunks=["c0"],
                    ),
                ],
            )
        if name == "Slide":
            return Slide(
                type=SlideType.CONCEPT,
                headline="Attention weighs every token",
                bullets=["No recurrence needed", "Parallelizable", "Captures long-range links"],
                aha="Distance stops mattering for context.",
                analogy=None,
            )
        if name == "_SlideList":
            return schema_model(
                slides=[
                    Slide(
                        type=SlideType.CONCEPT,
                        headline="Attention weighs every token",
                        bullets=["Parallelizable"],
                        aha="Distance stops mattering.",
                    )
                ]
                * 3
            )
        if name == "SlideEvaluation":
            return SlideEvaluation(verdict=Verdict.GROUNDED, reason="Supported by the source.")

        raise AssertionError(f"FakeLLM got an unexpected schema_model: {name}")


@pytest.fixture
def fake_llm() -> FakeLLM:
    return FakeLLM()


@pytest.fixture
def parsed_doc() -> ParsedDoc:
    return ParsedDoc(
        title="Attention Is All You Need",
        doc_type=DocType.RESEARCH_PAPER,
        chunks=[
            Chunk(id="c0", text="We propose the Transformer.", page=1, heading="Abstract"),
            Chunk(id="c1", text="Self-attention relates all positions.", page=2, heading="Model"),
        ],
    )
