"""Stage 1 — PDF Parser.

Extracts text while preserving structure, splits the document into chunks with
stable IDs, and heuristically classifies the document type. No LLM involved.
"""

from __future__ import annotations

import re
from pathlib import Path

import pdfplumber

from ..models import Chunk, DocType, ParsedDoc

# A heading-ish line: short, no trailing period, often numbered or titlecased.
_HEADING_RE = re.compile(r"^(?:\d+(?:\.\d+)*\s+)?[A-Z][^.\n]{0,70}$")

# Cheap signals for document-type classification.
_RESEARCH_SIGNALS = ("abstract", "we propose", "related work", "et al.", "references")
_SPEC_SIGNALS = ("MUST", "SHALL", "RFC", "specification", "the API", "endpoint")
_BOOK_SIGNALS = ("chapter", "in this chapter", "as we saw", "the reader")


def extract(pdf_path: str | Path, *, max_chunk_chars: int = 1200) -> ParsedDoc:
    """Parse a PDF into a `ParsedDoc`.

    Chunks are split on detected headings and bounded by `max_chunk_chars` so a
    single dense section doesn't become one giant chunk.
    """
    path = Path(pdf_path)
    title = _title_from_name(path)
    chunks: list[Chunk] = []
    full_text_parts: list[str] = []

    with pdfplumber.open(str(path)) as pdf:
        first_page_done = False
        for page_no, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            full_text_parts.append(text)
            if not first_page_done:
                title = _title_from_first_page(text) or title
                first_page_done = True
            for chunk in _chunk_page(text, page_no, max_chunk_chars, start_index=len(chunks)):
                chunks.append(chunk)

    if not chunks:
        # Empty or image-only PDF: still return a valid (empty) doc.
        chunks = [Chunk(id="c0", text="", page=1, heading=None)]

    doc_type = _classify("\n".join(full_text_parts))
    return ParsedDoc(title=title, doc_type=doc_type, chunks=chunks)


def _chunk_page(text: str, page_no: int, max_chars: int, *, start_index: int) -> list[Chunk]:
    """Split one page into chunks, breaking on headings and a size cap."""
    chunks: list[Chunk] = []
    current_heading: str | None = None
    buffer: list[str] = []
    idx = start_index

    def flush() -> None:
        nonlocal idx, buffer
        body = "\n".join(buffer).strip()
        if body:
            chunks.append(Chunk(id=f"c{idx}", text=body, page=page_no, heading=current_heading))
            idx += 1
        buffer = []

    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if _looks_like_heading(stripped):
            flush()
            current_heading = stripped
            continue
        buffer.append(stripped)
        if sum(len(b) for b in buffer) >= max_chars:
            flush()

    flush()
    return chunks


def _looks_like_heading(line: str) -> bool:
    if len(line) > 80 or len(line.split()) > 12:
        return False
    return bool(_HEADING_RE.match(line))


def _classify(text: str) -> DocType:
    lower = text.lower()
    scores = {
        DocType.RESEARCH_PAPER: sum(s in lower for s in _RESEARCH_SIGNALS),
        DocType.TECHNICAL_SPEC: sum(s.lower() in lower for s in _SPEC_SIGNALS),
        DocType.BOOK_CHAPTER: sum(s in lower for s in _BOOK_SIGNALS),
    }
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else DocType.UNKNOWN


def _title_from_first_page(text: str) -> str | None:
    for line in text.splitlines():
        stripped = line.strip()
        if len(stripped) > 4:
            return stripped[:200]
    return None


def _title_from_name(path: Path) -> str:
    return path.stem.replace("_", " ").replace("-", " ").strip().title() or "Untitled"
