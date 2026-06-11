# ADR-001: Pipeline agent, not a ReAct loop

- **Status:** Accepted
- **Date:** 2026-06-11

## Context

`doomscroll-learn` turns a dense PDF into a swipeable slide deck. We need an
agent architecture. The two obvious candidates:

1. **ReAct / tool-calling loop** — give one model a set of tools (parse, read
   chunk, write slide, …) and a goal, and let it decide its own trajectory until
   it judges the deck done.
2. **Pipeline** — a fixed sequence of stages (parse → analyze → plan → write →
   coherence → judge), each with a narrow job and a typed contract.

## Decision

We use a **pipeline**.

## Rationale

The [agent-design guidance](https://platform.claude.com/docs) frames the choice
as four questions — complexity, value, viability, and cost of error — and says
to use the simplest tier that fits. Applied here:

- **The task decomposes cleanly.** "Understand the doc → plan a story → write
  slides → check them" is a stable, well-understood sequence. There is no
  open-ended search problem that requires the model to invent its own plan at
  runtime. When the stages are known in advance, encoding them in code is
  simpler and more reliable than asking a model to rediscover them every run.
- **Debuggability.** When a deck is bad, a pipeline lets us point at the stage:
  weak analysis? bad plan? off-contract writing? ungrounded slide? Each stage's
  input and output is a validated Pydantic object we can inspect and snapshot. A
  loop smears that failure across an opaque trajectory.
- **Testability.** Each stage is a pure-ish function `(typed input) -> (typed
  output)` over a mockable LLM seam. We can unit-test the planner without ever
  running the parser, and test the whole pipeline with a mocked client and no
  API key.
- **Cost and latency.** A loop re-reads its growing context on every iteration
  and can wander. The pipeline runs a bounded number of calls, each with a
  small, purpose-built prompt. Per-slide writing is independently parallelizable.
- **Cost of error is low *because* we made it low.** The grounding contract
  (`source_chunks` on every slide) plus the LLM-as-judge stage catches
  misrepresentation without needing the autonomy of a loop.

## Consequences

- **Less flexible by construction.** If a document needs a genuinely novel
  treatment the fixed arc can't express, the pipeline can't improvise. We accept
  this — the planner's `doc_type` branching covers the variation we actually see,
  and "predictable and grounded" beats "clever and unverifiable" for a learning
  tool.
- **Coherence needs an explicit repair stage.** Independent per-slide writing
  doesn't flow on its own, so we add Stage 5 (coherence) rather than getting flow
  "for free" from a single conversational context. This is a deliberate trade:
  small parallel calls + one repair pass, instead of one long stateful loop.
- **We keep a door open for agency.** If a future capability (e.g. interactive
  "explain this slide deeper") genuinely needs open-ended exploration, it can be
  a *separate* agentic surface bolted onto the pipeline's output — not a
  rewrite of the generation path.
