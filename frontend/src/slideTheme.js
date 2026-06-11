// Visual identity per slide type. Keeping this in one map means the card
// component stays dumb and the taxonomy stays the single source of truth.

export const SLIDE_THEME = {
  hook: { label: "Hook", gradient: "from-fuchsia-600 to-rose-500", emoji: "✨" },
  problem: { label: "The Problem", gradient: "from-rose-600 to-orange-500", emoji: "🧩" },
  concept: { label: "Concept", gradient: "from-sky-600 to-indigo-500", emoji: "💡" },
  insight: { label: "Insight", gradient: "from-violet-600 to-purple-500", emoji: "🔍" },
  analogy: { label: "Analogy", gradient: "from-teal-500 to-emerald-500", emoji: "🪢" },
  so_what: { label: "So What", gradient: "from-amber-500 to-yellow-500", emoji: "🌍" },
  tldr: { label: "TL;DR", gradient: "from-slate-700 to-slate-900", emoji: "🎯" },
};

export const VERDICT_BADGE = {
  grounded: { label: "Grounded", className: "bg-emerald-500/20 text-emerald-100" },
  minor_drift: { label: "Minor drift", className: "bg-amber-500/20 text-amber-100" },
  misrepresents: { label: "Check source", className: "bg-rose-500/20 text-rose-100" },
};

export function themeFor(type) {
  return SLIDE_THEME[type] ?? SLIDE_THEME.concept;
}
