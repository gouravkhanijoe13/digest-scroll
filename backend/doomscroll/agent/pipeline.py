"""The pipeline orchestrator.

Runs the fixed sequence of stages and returns the final `Deck`. This is the
single public entry point for turning a PDF into a swipeable deck.

    deck = Pipeline().run("attention_is_all_you_need.pdf")
"""

from __future__ import annotations

import logging
from pathlib import Path

from ..evaluator import judge_deck
from ..llm import LLMClient
from ..models import Deck, ParsedDoc
from ..parser import extract
from . import analyzer, coherence, planner, writer

logger = logging.getLogger("doomscroll.pipeline")


class Pipeline:
    """Parse -> analyze -> plan -> write -> smooth -> judge -> Deck."""

    def __init__(self, llm: LLMClient | None = None, *, evaluate: bool = True) -> None:
        self.llm = llm or LLMClient()
        self.evaluate = evaluate

    def run(self, pdf_path: str | Path) -> Deck:
        """Run the full pipeline on a PDF file path."""
        doc = extract(pdf_path)
        logger.info("parsed %s: type=%s chunks=%d", doc.title, doc.doc_type.value, len(doc.chunks))
        return self.run_parsed(doc)

    def run_parsed(self, doc: ParsedDoc) -> Deck:
        """Run every stage after parsing. Useful for testing and re-runs."""
        analysis = analyzer.analyze(doc, self.llm)
        logger.info("analyzed: %d key concepts", len(analysis.key_concepts))

        plan = planner.plan(doc, analysis, self.llm)
        logger.info("planned: %d slides", len(plan.stubs))

        slides = writer.write_all(plan.stubs, doc, self.llm)
        slides = coherence.smooth(plan.title, slides, self.llm)

        if self.evaluate:
            slides = judge_deck(slides, doc, self.llm)

        return Deck(
            title=plan.title,
            hook=plan.hook,
            doc_type=doc.doc_type,
            slides=slides,
        )
