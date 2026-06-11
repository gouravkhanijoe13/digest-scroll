import { useCallback, useEffect, useRef, useState } from "react";
import SlideCard from "./SlideCard.jsx";

// Vertical swipe / keyboard carousel — the "story" surface. No animation library
// in v0; just index state plus touch and keyboard navigation.
export default function SwipeableCarousel({ deck }) {
  const [index, setIndex] = useState(0);
  const touchStart = useRef(null);
  const count = deck.slides.length;

  const go = useCallback(
    (delta) => {
      setIndex((i) => Math.min(Math.max(i + delta, 0), count - 1));
    },
    [count],
  );

  useEffect(() => {
    const onKey = (e) => {
      if (e.key === "ArrowDown" || e.key === "ArrowRight" || e.key === " ") {
        e.preventDefault();
        go(1);
      } else if (e.key === "ArrowUp" || e.key === "ArrowLeft") {
        e.preventDefault();
        go(-1);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [go]);

  const onTouchStart = (e) => {
    touchStart.current = e.touches[0].clientY;
  };
  const onTouchEnd = (e) => {
    if (touchStart.current == null) return;
    const dy = touchStart.current - e.changedTouches[0].clientY;
    if (Math.abs(dy) > 50) go(dy > 0 ? 1 : -1);
    touchStart.current = null;
  };

  return (
    <div className="relative h-full w-full overflow-hidden bg-black">
      <div
        className="h-full w-full transition-transform duration-300 ease-out"
        style={{ transform: `translateY(-${index * 100}%)` }}
        onTouchStart={onTouchStart}
        onTouchEnd={onTouchEnd}
      >
        {deck.slides.map((slide, i) => (
          <div key={i} className="h-full w-full">
            <SlideCard slide={slide} />
          </div>
        ))}
      </div>

      {/* Progress dots */}
      <div className="pointer-events-none absolute right-3 top-1/2 flex -translate-y-1/2 flex-col gap-2">
        {deck.slides.map((_, i) => (
          <span
            key={i}
            className={`h-2 w-2 rounded-full transition-all ${
              i === index ? "scale-125 bg-white" : "bg-white/40"
            }`}
          />
        ))}
      </div>

      {/* Tap zones for desktop clicking */}
      <button
        aria-label="Previous slide"
        onClick={() => go(-1)}
        disabled={index === 0}
        className="absolute left-0 top-0 h-1/2 w-1/4 cursor-pointer disabled:cursor-default"
      />
      <button
        aria-label="Next slide"
        onClick={() => go(1)}
        disabled={index === count - 1}
        className="absolute bottom-0 left-0 h-1/2 w-1/4 cursor-pointer disabled:cursor-default"
      />

      <div className="absolute bottom-3 left-1/2 -translate-x-1/2 text-xs text-white/60">
        {index + 1} / {count} · swipe or use arrow keys
      </div>
    </div>
  );
}
