# Architecture

This document explains *how* `doomscroll-learn` is built and *why* it's built that way. For a high-level pitch, see the [README](README.md).

## The core idea: pedagogical decomposition

The agent's job is **not** summarization. Summarization compresses; teaching restructures. A good teacher doesn't hand you a shorter paper — they figure out the dependency graph of ideas, decide what you must understand first, find an analogy for the hard part, and sequence it so each step earns the next.

That reframing drives every design decision below.

## Why a pipeline, not a loop

This is a **pipeline agent**: a fixed sequence of stages, each with a narrow job. It is deliberately *not* a ReAct / tool-calling loop where one model decides its own trajectory.

The full reasoning is in [ADR-001](docs/decisions/001-why-pipeline-not-loop.md), but the short version: the task decomposes cleanly into stages with stable contracts (parse → analyze → plan → write → check). A fixed pipeline is cheaper, debuggable stage-by-stage, independently testable, and doesn't risk a loop wandering off. We reach for agency only where the task genuinely needs open-ended exploration — and slide generation doesn't.

## The stages

```
                    ┌──────────────────────── Pipeline.run() ────────────────────────┐
                    │                                                                 │
   PDF ──▶ [1 Parser] ──▶ ParsedDoc ──▶ [2 Analyzer] ──▶ DocAnalysis ──▶ [3 Planner] │
                    │                                                          │      │
                    │                                                          ▼      │
   Deck ◀── [6 Judge] ◀── [5 Coherence] ◀────────── Slide[] ◀── [4 Writer] ◀─ SlidePlan
                    │       (annotates)              (per slide)                       │
                    └─────────────────────────────────────────────────────────────────┘
```

### Stage 1 — PDF Parser (tool, no LLM)

`backend/doomscroll/parser/pdf_extractor.py`

Extracts text with `pdfplumber` while preserving structure (headings, page boundaries), splits the document into **chunks** with stable IDs, and heuristically classifies the document type (`research_paper`, `book_chapter`, `technical_spec`, `unknown`).

Chunk IDs matter: every downstream slide references the chunk IDs it was derived from, which is how we make grounding checkable.

**Output:** `ParsedDoc { doc_type, chunks: [Chunk{id, text, page, heading}], title }`

### Stage 2 — Doc Analyzer (LLM)

`backend/doomscroll/agent/analyzer.py`

The most important step. Given the parsed document, Claude answers:

- What is the core thesis / central idea?
- What are the 3–5 concepts a reader *must* understand?
- What prior knowledge is assumed?
- What is genuinely hard to grasp here?

This is a single structured-output call (`output_config.format` with a JSON schema). The analysis conditions everything downstream — a weak analysis produces a weak deck no matter how good the writer is.

**Output:** `DocAnalysis { thesis, key_concepts[], assumed_knowledge[], hard_parts[] }`

### Stage 3 — Slide Planner (LLM)

`backend/doomscroll/agent/planner.py`

Produces the **story arc** as an outline *before any prose is written* — the title hook plus an ordered list of typed slide stubs (`problem`, `concept`, `insight`, `so_what`, `tldr`, …), each with a one-line `core_idea` and the source chunk IDs it should draw from. The planner adapts the arc to `doc_type`: a research paper gets problem→method→result→implication; a book chapter follows its narrative.

**Output:** `SlidePlan { title, hook, stubs: [SlideStub{type, core_idea, sequence, source_chunks}] }`

### Stage 4 — Slide Writer (LLM, per slide)

`backend/doomscroll/agent/writer.py`

Each stub is written **independently** under a strict contract enforced by both the prompt and the Pydantic schema:

- ≤ 1 headline (≤ 8 words)
- ≤ 3 bullets (≤ 12 words each)
- exactly 1 "aha" line
- optional analogy when the concept is abstract
- `source_chunks` carried through from the stub

Writing slides independently keeps each call small and cheap and makes them trivially parallelizable. The cost is coherence — which the next stage repairs.

**Output:** `Slide` per stub.

### Stage 5 — Coherence pass (LLM)

`backend/doomscroll/agent/coherence.py`

Reads the *entire* deck at once and smooths the seams independent writing leaves behind: duplicate phrasings, repeated openings, missing transitions, a tldr that doesn't match the body. It may lightly rewrite text but must preserve each slide's `type` and `source_chunks`.

### Stage 6 — Accuracy judge (LLM-as-judge)

`backend/doomscroll/evaluator/accuracy_judge.py`

For each slide, the judge is shown the slide **and only the source chunks it claims to be grounded in**, then scores: does this slide misrepresent the source? It returns a verdict (`grounded` / `minor_drift` / `misrepresents`) plus a reason. Verdicts are attached to each slide as `evaluation` metadata so the UI (or a human) can flag low-confidence slides. The judge does not block output in v0 — it annotates.

## The hard problems, and where they're handled

| Problem | Where it's addressed |
|---|---|
| **Accuracy vs. conciseness** — 3 bullets lose nuance | Stage 6 judge scores whether the *acceptable* nuance was lost |
| **Variable doc structure** | Stage 1 detects `doc_type`; Stage 3 planner branches its arc on it |
| **Hallucination on dense content** | Every slide carries `source_chunks`; Stage 6 grounds each slide against only those chunks |
| **Slide coherence** | Stage 5 reads the whole deck and repairs flow |

## Data model

All inter-stage data is Pydantic (`backend/doomscroll/models.py`), so every boundary is validated and every artifact is JSON-serializable. The final `Deck` is the single output of the whole system and the single input to the frontend — that clean contract is the point of the v0 vertical slice.

## LLM integration notes

- All Claude calls go through the official `anthropic` Python SDK, wrapped in `backend/doomscroll/llm.py`.
- Default model is `claude-opus-4-8` (best at following structured-output contracts), configurable via `DOOMSCROLL_MODEL`.
- Structured stages use **structured outputs** (`output_config={"format": {"type": "json_schema", ...}}`) so responses validate against the stage's schema — no prefill, no fragile string parsing.
- `llm.py` is the single seam the test suite mocks, so the entire pipeline is testable without network or API keys.

## What's intentionally out of scope for v0

Persistence, auth, figure extraction, swipe animations, and multi-document feeds are all deferred. v0 proves exactly one thing end to end: **PDF in → grounded, coherent, swipeable JSON deck out.**
