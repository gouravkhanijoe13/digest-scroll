"""End-to-end pipeline tests against a mocked LLM."""

from __future__ import annotations

from doomscroll.agent import planner
from doomscroll.agent.pipeline import Pipeline
from doomscroll.models import Deck, SlideType, Verdict


def test_pipeline_runs_end_to_end(fake_llm, parsed_doc):
    deck = Pipeline(llm=fake_llm).run_parsed(parsed_doc)

    assert isinstance(deck, Deck)
    assert deck.title == "Attention Is All You Need"
    assert deck.doc_type == parsed_doc.doc_type
    assert len(deck.slides) == 3
    # First and last slide types come from the plan's arc.
    assert deck.slides[0].type == SlideType.HOOK
    assert deck.slides[-1].type == SlideType.TLDR


def test_every_stage_is_called(fake_llm, parsed_doc):
    Pipeline(llm=fake_llm).run_parsed(parsed_doc)
    # analyzer, planner, 3x writer, coherence, 3x judge
    assert fake_llm.calls.count("DocAnalysis") == 1
    assert fake_llm.calls.count("SlidePlan") == 1
    assert fake_llm.calls.count("Slide") == 3
    assert fake_llm.calls.count("_SlideList") == 1
    assert fake_llm.calls.count("SlideEvaluation") == 3


def test_evaluation_can_be_disabled(fake_llm, parsed_doc):
    deck = Pipeline(llm=fake_llm, evaluate=False).run_parsed(parsed_doc)
    assert "SlideEvaluation" not in fake_llm.calls
    assert all(s.evaluation is None for s in deck.slides)


def test_evaluation_attached_when_enabled(fake_llm, parsed_doc):
    deck = Pipeline(llm=fake_llm).run_parsed(parsed_doc)
    assert all(s.evaluation is not None for s in deck.slides)
    assert deck.slides[0].evaluation.verdict == Verdict.GROUNDED


def test_planner_drops_bogus_chunk_ids(fake_llm, parsed_doc):
    from doomscroll.agent import analyzer

    analysis = analyzer.analyze(parsed_doc, fake_llm)
    plan = planner.plan(parsed_doc, analysis, fake_llm)

    # The hook stub cited c0 (valid) and c999 (bogus); only c0 should survive.
    hook_stub = plan.stubs[0]
    assert "c999" not in hook_stub.source_chunks
    assert "c0" in hook_stub.source_chunks
    # Sequences are renumbered contiguously.
    assert [s.sequence for s in plan.stubs] == [0, 1, 2]


def test_slides_preserve_grounding_from_plan(fake_llm, parsed_doc):
    deck = Pipeline(llm=fake_llm, evaluate=False).run_parsed(parsed_doc)
    # Writer carries the stub's source_chunks through, even though the canned
    # Slide object itself ships none.
    assert deck.slides[1].source_chunks == ["c1"]
