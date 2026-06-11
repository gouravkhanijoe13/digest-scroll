# doomscroll-learn — backend

The Python pipeline that turns a dense PDF into a swipeable slide deck. See the
[top-level README](../README.md) for the project overview and
[ARCHITECTURE.md](../ARCHITECTURE.md) for how the stages fit together.

## Install

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
export ANTHROPIC_API_KEY=sk-ant-...
```

## Use

```bash
# CLI: PDF in, deck JSON out
python -m doomscroll.cli path/to/paper.pdf -o deck.json

# API server
uvicorn doomscroll.api.main:app --reload   # POST a PDF to /api/decks
```

```python
from doomscroll.agent.pipeline import Pipeline

deck = Pipeline().run("paper.pdf")
print(deck.model_dump_json(indent=2))
```

## Develop

```bash
ruff check .
ruff format --check .
pytest          # no API key needed — the LLM is mocked
```

## Layout

```
doomscroll/
├── parser/pdf_extractor.py   # Stage 1: PDF -> ParsedDoc (no LLM)
├── agent/
│   ├── analyzer.py           # Stage 2: what is this, what's hard?
│   ├── planner.py            # Stage 3: the slide story arc
│   ├── writer.py             # Stage 4: write each slide
│   ├── coherence.py          # Stage 5: smooth the deck
│   ├── prompts.py            # all stage prompts, as named constants
│   └── pipeline.py           # the orchestrator
├── evaluator/accuracy_judge.py  # Stage 6: LLM-as-judge grounding
├── llm.py                    # the single Anthropic SDK seam (mocked in tests)
├── models.py                 # Pydantic contracts between stages
├── config.py                 # env-driven settings
├── cli.py                    # command-line entry point
└── api/main.py               # FastAPI app
```
