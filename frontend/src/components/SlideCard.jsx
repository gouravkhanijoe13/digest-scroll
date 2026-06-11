import { themeFor, VERDICT_BADGE } from "../slideTheme.js";

// A single full-bleed slide. Dumb by design — all variation comes from the
// slide's `type` via the theme map.
export default function SlideCard({ slide }) {
  const theme = themeFor(slide.type);
  const badge = slide.evaluation ? VERDICT_BADGE[slide.evaluation.verdict] : null;

  return (
    <div
      className={`flex h-full w-full flex-col justify-between bg-gradient-to-br ${theme.gradient} p-8 text-white`}
    >
      <div className="flex items-center justify-between">
        <span className="rounded-full bg-white/20 px-3 py-1 text-xs font-semibold uppercase tracking-wide">
          {theme.emoji} {theme.label}
        </span>
        {badge && (
          <span
            className={`rounded-full px-3 py-1 text-xs font-medium ${badge.className}`}
            title={slide.evaluation.reason}
          >
            {badge.label}
          </span>
        )}
      </div>

      <div className="flex flex-1 flex-col justify-center gap-6 py-6">
        <h2 className="text-3xl font-bold leading-tight sm:text-4xl">{slide.headline}</h2>

        {slide.bullets?.length > 0 && (
          <ul className="space-y-3">
            {slide.bullets.map((b, i) => (
              <li key={i} className="flex items-start gap-3 text-lg">
                <span className="mt-1 h-2 w-2 shrink-0 rounded-full bg-white/80" />
                <span>{b}</span>
              </li>
            ))}
          </ul>
        )}

        {slide.analogy && (
          <p className="rounded-2xl bg-black/15 p-4 text-base italic">{slide.analogy}</p>
        )}
      </div>

      <p className="border-t border-white/25 pt-4 text-lg font-medium">{slide.aha}</p>
    </div>
  );
}
