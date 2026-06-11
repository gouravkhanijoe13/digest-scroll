"""Parser unit tests that don't require a real PDF on disk."""

from __future__ import annotations

from doomscroll.models import DocType
from doomscroll.parser.pdf_extractor import (
    _classify,
    _looks_like_heading,
    _title_from_name,
)


def test_classify_research_paper():
    text = "Abstract. We propose a new model. Related Work. See et al. References."
    assert _classify(text) == DocType.RESEARCH_PAPER


def test_classify_technical_spec():
    text = "The API MUST return 200. The endpoint SHALL accept JSON per this specification."
    assert _classify(text) == DocType.TECHNICAL_SPEC


def test_classify_unknown_when_no_signals():
    assert _classify("the quick brown fox jumps over the lazy dog") == DocType.UNKNOWN


def test_heading_detection():
    assert _looks_like_heading("3 Model Architecture")
    assert _looks_like_heading("Introduction")
    assert not _looks_like_heading(
        "This is a long ordinary sentence that runs well past any plausible heading length."
    )
    assert not _looks_like_heading("ends with a period.")


def test_title_from_filename():
    from pathlib import Path

    assert _title_from_name(Path("attention_is_all_you_need.pdf")) == "Attention Is All You Need"
