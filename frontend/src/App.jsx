import { useState } from "react";
import SwipeableCarousel from "./components/SwipeableCarousel.jsx";
import UploadPanel from "./components/UploadPanel.jsx";
import { SAMPLE_DECK } from "./sampleDeck.js";

export default function App() {
  const [deck, setDeck] = useState(null);

  if (!deck) {
    return (
      <div className="flex h-full w-full items-center justify-center bg-slate-100">
        <UploadPanel onDeck={setDeck} onSample={() => setDeck(SAMPLE_DECK)} />
      </div>
    );
  }

  return (
    <div className="flex h-full w-full flex-col bg-slate-100">
      <header className="flex items-center justify-between border-b border-slate-200 bg-white px-4 py-3">
        <div className="min-w-0">
          <h1 className="truncate text-sm font-semibold text-slate-900">{deck.title}</h1>
          <p className="truncate text-xs text-slate-500">{deck.hook}</p>
        </div>
        <button
          onClick={() => setDeck(null)}
          className="shrink-0 rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-medium text-white hover:bg-slate-700"
        >
          New deck
        </button>
      </header>

      <main className="flex flex-1 items-center justify-center p-4">
        {/* Phone-shaped story frame */}
        <div className="aspect-[9/16] h-full max-h-[720px] w-full max-w-[405px] overflow-hidden rounded-3xl shadow-2xl">
          <SwipeableCarousel deck={deck} />
        </div>
      </main>
    </div>
  );
}
