"""FastAPI app: upload a PDF, get back a deck.

uvicorn doomscroll.api.main:app --reload
POST a multipart PDF to /api/decks
"""

from __future__ import annotations

import tempfile
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from ..agent.pipeline import Pipeline
from ..config import settings
from ..models import Deck

app = FastAPI(
    title="doomscroll-learn",
    version="0.1.0",
    description="Turn dense PDFs into swipeable slide decks.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_methods=["*"],
    allow_headers=["*"],
)

_MAX_BYTES = 25 * 1024 * 1024  # 25 MB upload cap for v0


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "model": settings.model}


@app.post("/api/decks", response_model=Deck)
async def create_deck(
    file: UploadFile = File(...),
    evaluate: bool = True,
) -> Deck:
    """Generate a deck from an uploaded PDF."""
    if file.content_type not in ("application/pdf", "application/octet-stream"):
        raise HTTPException(status_code=415, detail="Expected a PDF upload.")

    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Empty file.")
    if len(data) > _MAX_BYTES:
        raise HTTPException(status_code=413, detail="PDF exceeds the 25 MB limit.")

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=True) as tmp:
        tmp.write(data)
        tmp.flush()
        try:
            return Pipeline(evaluate=evaluate).run(Path(tmp.name))
        except Exception as exc:  # noqa: BLE001 — surface a clean 500 to the client
            raise HTTPException(status_code=500, detail=f"Pipeline failed: {exc}") from exc
