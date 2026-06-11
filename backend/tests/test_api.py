"""API smoke tests with the pipeline mocked out."""

from __future__ import annotations

import io

from fastapi.testclient import TestClient

from doomscroll.api import main as api_main
from doomscroll.api.main import app
from doomscroll.models import Deck, DocType, Slide, SlideEvaluation, SlideType, Verdict

client = TestClient(app)


def _fake_deck() -> Deck:
    return Deck(
        title="Test",
        hook="A hook.",
        doc_type=DocType.UNKNOWN,
        slides=[
            Slide(
                type=SlideType.HOOK,
                headline="Hello",
                bullets=["one"],
                aha="aha",
                source_chunks=["c0"],
                evaluation=SlideEvaluation(verdict=Verdict.GROUNDED, reason="ok"),
            )
        ],
    )


def test_health():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_rejects_non_pdf():
    resp = client.post(
        "/api/decks",
        files={"file": ("notes.txt", io.BytesIO(b"hi"), "text/plain")},
    )
    assert resp.status_code == 415


def test_rejects_empty_pdf():
    resp = client.post(
        "/api/decks",
        files={"file": ("empty.pdf", io.BytesIO(b""), "application/pdf")},
    )
    assert resp.status_code == 400


def test_create_deck_happy_path(monkeypatch):
    # Mock the pipeline so the endpoint logic is tested without an LLM.
    class _FakePipeline:
        def __init__(self, *a, **k):
            pass

        def run(self, _path):
            return _fake_deck()

    monkeypatch.setattr(api_main, "Pipeline", _FakePipeline)

    resp = client.post(
        "/api/decks",
        files={"file": ("paper.pdf", io.BytesIO(b"%PDF-1.4 fake"), "application/pdf")},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["title"] == "Test"
    assert body["slides"][0]["type"] == "hook"
