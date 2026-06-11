import { useState } from "react";

// Upload control. POSTs a PDF to the backend and hands the resulting deck up.
// Falls back gracefully when the backend isn't running.
export default function UploadPanel({ onDeck, onSample }) {
  const [status, setStatus] = useState("idle");
  const [error, setError] = useState(null);

  async function handleFile(file) {
    if (!file) return;
    setStatus("loading");
    setError(null);
    try {
      const form = new FormData();
      form.append("file", file);
      const res = await fetch("/api/decks", { method: "POST", body: form });
      if (!res.ok) {
        const detail = await res.json().catch(() => ({}));
        throw new Error(detail.detail || `Request failed (${res.status})`);
      }
      onDeck(await res.json());
      setStatus("idle");
    } catch (e) {
      setError(
        `${e.message}. Is the backend running on :8000? You can still explore the sample deck.`,
      );
      setStatus("error");
    }
  }

  return (
    <div className="mx-auto flex max-w-md flex-col items-center gap-6 px-6 text-center">
      <div>
        <h1 className="text-3xl font-bold text-slate-900">doomscroll-learn</h1>
        <p className="mt-2 text-slate-600">
          Upload a dense PDF. Get back a swipeable story that actually teaches it.
        </p>
      </div>

      <label className="w-full cursor-pointer rounded-2xl border-2 border-dashed border-slate-300 bg-white px-6 py-10 transition hover:border-indigo-400 hover:bg-indigo-50">
        <input
          type="file"
          accept="application/pdf"
          className="hidden"
          onChange={(e) => handleFile(e.target.files?.[0])}
        />
        <span className="block text-slate-700">
          {status === "loading" ? "Generating your deck…" : "Drop a PDF or click to choose"}
        </span>
        <span className="mt-1 block text-xs text-slate-400">PDF up to 25 MB</span>
      </label>

      {error && <p className="text-sm text-rose-600">{error}</p>}

      <button onClick={onSample} className="text-sm font-medium text-indigo-600 hover:underline">
        Or explore the sample deck →
      </button>
    </div>
  );
}
