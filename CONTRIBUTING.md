# Contributing to doomscroll-learn

Thanks for your interest in contributing! This project is young, which means small contributions have outsized impact.

## Getting set up

```bash
git clone https://github.com/gouravkhanijoe13/digest-scroll.git
cd digest-scroll

# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# Frontend
cd ../frontend
npm install
```

Run the checks locally before opening a PR:

```bash
# Backend (from backend/)
ruff check .
ruff format --check .
pytest

# Frontend (from frontend/)
npm run build
```

Tests do **not** require an `ANTHROPIC_API_KEY` — all LLM calls are mocked in the test suite.

## How to contribute

1. **Open an issue first** for anything non-trivial. Bug reports, feature ideas, and "is this in scope?" questions are all welcome.
2. **Fork and branch** — branch names like `fix/pdf-tables` or `feat/swipe-animation`.
3. **Keep PRs focused** — one logical change per PR. Small PRs get reviewed fast.
4. **Add tests** for behavior changes. LLM steps are tested with mocked clients (see `backend/tests/test_pipeline.py` for the pattern).
5. **Write a clear PR description** — what changed, why, and how you verified it.

## Where help is most needed

- **Prompt quality** — the analyzer/planner/writer prompts in `backend/doomscroll/agent/prompts.py` are v0. If you can make slides measurably better, that's the highest-leverage contribution.
- **PDF edge cases** — two-column layouts, scanned PDFs, heavy math. The parser lives in `backend/doomscroll/parser/`.
- **Frontend polish** — swipe physics, animations, mobile layout.
- **Evaluation** — better grounding checks in `backend/doomscroll/evaluator/`.

## Code style

- **Python**: `ruff` for linting and formatting (config in `backend/pyproject.toml`). Type hints on public functions. Pydantic models for anything that crosses a boundary.
- **JavaScript/React**: keep components small; co-locate state with usage.
- **Prompts**: live in `prompts.py` as named constants, never inline in logic. Document the contract each prompt is expected to fulfill.

## Commit messages

Use [Conventional Commits](https://www.conventionalcommits.org/): `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`.

## Architecture decisions

Significant design choices are recorded as ADRs in `docs/decisions/`. If your change alters an architectural assumption, include a new ADR in the PR.

## Code of Conduct

This project follows the [Contributor Covenant](CODE_OF_CONDUCT.md). Be kind.
