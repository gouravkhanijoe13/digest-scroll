// A bundled sample deck so the UI renders something meaningful with no backend
// running. Shape matches the backend `Deck` model exactly.

export const SAMPLE_DECK = {
  title: "Attention Is All You Need",
  hook: "The paper that replaced recurrence with attention.",
  doc_type: "research_paper",
  slides: [
    {
      type: "hook",
      headline: "One idea reshaped modern AI",
      bullets: [
        "No recurrence, no convolution",
        "Pure attention, end to end",
        "The backbone of today's LLMs",
      ],
      aha: "Almost every model you've heard of starts here.",
      analogy: null,
      source_chunks: ["c0"],
      evaluation: { verdict: "grounded", reason: "Matches the abstract's framing." },
    },
    {
      type: "problem",
      headline: "Recurrence was a bottleneck",
      bullets: [
        "RNNs process tokens one by one",
        "Long sequences forget early context",
        "Hard to parallelize on GPUs",
      ],
      aha: "Sequential models can't see far and can't go fast.",
      analogy: null,
      source_chunks: ["c1"],
      evaluation: { verdict: "grounded", reason: "Consistent with the motivation section." },
    },
    {
      type: "concept",
      headline: "Self-attention weighs every token",
      bullets: [
        "Each token looks at all others",
        "Relevance scores decide the mix",
        "Distance no longer matters",
      ],
      aha: "Context becomes a lookup, not a relay race.",
      analogy: "Like a group chat where everyone hears everyone at once.",
      source_chunks: ["c2"],
      evaluation: { verdict: "grounded", reason: "Faithful to the attention definition." },
    },
    {
      type: "insight",
      headline: "Many heads see many patterns",
      bullets: [
        "Heads attend to different relations",
        "Syntax, meaning, position — in parallel",
        "Then they're combined",
      ],
      aha: "One layer learns several kinds of relationships at once.",
      analogy: null,
      source_chunks: ["c3"],
      evaluation: { verdict: "minor_drift", reason: "Slightly simplifies multi-head detail." },
    },
    {
      type: "so_what",
      headline: "It scaled, and scaling won",
      bullets: [
        "Trains far faster in parallel",
        "Handles long context better",
        "Unlocked GPT, BERT, and beyond",
      ],
      aha: "The architecture that could scale became the one that did.",
      analogy: null,
      source_chunks: ["c4"],
      evaluation: { verdict: "grounded", reason: "Supported by the results discussion." },
    },
    {
      type: "tldr",
      headline: "Walk away knowing this",
      bullets: [
        "Attention replaced recurrence",
        "Every token attends to every token",
        "This is the Transformer's core",
      ],
      aha: "If you remember one thing: attention is the mechanism.",
      analogy: null,
      source_chunks: ["c0", "c2"],
      evaluation: { verdict: "grounded", reason: "Accurately recaps the deck." },
    },
  ],
};
