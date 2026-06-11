# doomscroll-learn

> Hosted in the [`digest-scroll`](https://github.com/gouravkhanijoe13/digest-scroll) repository.

> **TikTok for dense knowledge.** Upload a hard PDF — a research paper, a book chapter, a technical spec — and get back a swipeable story of bite-sized, visually digestible slides that actually teach you the thing.

[![CI](https://github.com/gouravkhanijoe13/digest-scroll/actions/workflows/ci.yml/badge.svg)](https://github.com/gouravkhanijoe13/digest-scroll/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

## Why

Dense documents are written for archival, not for learning. The information you need is in there, but it's buried under formalism, hedging, and structure optimized for peer review — not comprehension.

`doomscroll-learn` is an AI pipeline that performs **pedagogical decomposition**: it understands how a human would *teach* a document's content, then restructures it as a swipeable story — the format your brain is already addicted to.

```
PDF Upload → Understanding → Chunking → Slide Generation → Swipeable UI
```

## How it works

This is a **pipeline agent** (not a ReAct loop — see [ADR-001](docs/decisions/001-why-pipeline-not-loop.md)). Think of it as an assembly line with intelligent workers at each station:

```
┌─────────────┐    ┌──────────────┐    ┌─────────────────┐    ┌──────────────┐
│  PDF Parser │───▶│ Doc Analyzer │───▶│  Slide Planner  │───▶│ Slide Writer │
│  (Tool)     │    │  (LLM Step)  │    │  (LLM Step)     │    │ (LLM Step)   │
└─────────────┘    └──────────────┘    └─────────────────┘    └──────┬───────┘
                         │                      │                    │
                    "What kind of          "What's the        ┌──────▼───────┐
                     doc is this?           story arc?"       │  Coherence   │
                     What's hard?"                            │  + Judge     │
                                                              └──────────────┘
```

1. **PDF Parser** (`backend/doomscroll/parser/`) — extracts text while preserving structure, detects document type. Pure tool, no LLM.
2. **Doc Analyzer** (`backend/doomscroll/agent/analyzer.py`) — the most important step. What's the core thesis? Which 3–5 concepts *must* a reader understand? What's genuinely hard here?
3. **Slide Planner** (`backend/doomscroll/agent/planner.py`) — produces a story arc as a slide outline *before* any content is written.
4. **Slide Writer** (`backend/doomscroll/agent/writer.py`) — writes each slide independently under a strict contract: 1 headline (≤8 words), ≤3 bullets (≤12 words each), 1 "aha" line, every slide grounded in source chunks.
5. **Coherence pass** (`backend/doomscroll/agent/coherence.py`) — reads the whole deck and fixes narrative flow.
6. **Accuracy judge** (`backend/doomscroll/evaluator/`) — LLM-as-judge checking each slide against its source chunks: "Does this slide misrepresent the source?"

### Slide taxonomy

| Slide type | Purpose                 | Example                                        |
|------------|-------------------------|------------------------------------------------|
| `hook`     | Why should I care?      | "This paper changes how databases handle time" |
| `problem`  | What was broken before? | The gap this work fills                        |
| `concept`  | Explain one idea        | Define one term/mechanism                      |
| `insight`  | The surprising finding  | The key result                                 |
| `analogy`  | Make it human           | "Think of it like a Netflix queue but for…"    |
| `so_what`  | Real-world impact       | What changes because of this                   |
| `tldr`     | Final swipe             | 3 bullets, walk away knowing these             |

## Quickstart

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

export ANTHROPIC_API_KEY=sk-ant-...

# Run the pipeline on a PDF from the CLI
python -m doomscroll.cli path/to/paper.pdf -o deck.json

# Or start the API server
uvicorn doomscroll.api.main:app --reload
# POST a PDF to http://localhost:8000/api/decks
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# open http://localhost:5173 — renders the bundled sample deck,
# or talks to the backend at localhost:8000 if it's running
```

### Programmatic use

```python
from doomscroll.agent.pipeline import Pipeline

deck = Pipeline().run("attention_is_all_you_need.pdf")
# deck.slides -> [Slide(type="hook", headline="...", bullets=[...], aha="..."), ...]
print(deck.model_dump_json(indent=2))
```

## Tech stack

| Layer           | Choice               | Why                                          |
|-----------------|----------------------|----------------------------------------------|
| PDF parsing     | `pdfplumber`         | Preserves structure well                     |
| LLM             | Claude (`claude-opus-4-8`) | Best at following structured output contracts |
| Output format   | Structured JSON (Pydantic) | Drives any frontend                    |
| API             | FastAPI              | Clean Python API, async-friendly             |
| Frontend        | React + Vite + Tailwind | Swipeable card UI                         |

## What makes this hard

These are the problems the architecture is designed around (see [ARCHITECTURE.md](ARCHITECTURE.md) for details):

1. **Accuracy vs. conciseness** — a 3-bullet slide loses nuance; the judge step checks which nuance was acceptable to lose.
2. **Variable doc structure** — a research paper isn't a book chapter; the analyzer detects this and the planner adapts.
3. **Hallucination on dense content** — every slide carries `source_chunks` pointers back to the original text.
4. **Slide coherence** — independently written slides don't always flow; the coherence pass fixes the seams.

## Project status & roadmap

This is **v0 — the vertical slice**: upload a PDF → get a JSON array of slide objects → render them as cards in the browser.

- [x] Pipeline: parse → analyze → plan → write → coherence
- [x] Slide grounding (`source_chunks` on every slide)
- [x] LLM-as-judge accuracy evaluator
- [x] FastAPI upload endpoint + CLI
- [x] React card viewer with swipe/keyboard navigation
- [ ] Persistence (SQLite → Postgres)
- [ ] Figure/table extraction onto slides
- [ ] Swipe animations & mobile polish
- [ ] Multi-document collections ("feeds")
- [ ] Spaced-repetition resurfacing of decks

## Contributing

Contributions are very welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for the workflow and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for community standards. Good first issues are labeled [`good first issue`](https://github.com/gouravkhanijoe13/digest-scroll/labels/good%20first%20issue).

## License

[MIT](LICENSE)
