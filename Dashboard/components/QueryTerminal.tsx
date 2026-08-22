"use client";

import { useState } from "react";
import { askQuestion, QueryResponse } from "@/lib/api";

export default function QueryTerminal() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState<QueryResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [openSource, setOpenSource] = useState<string | null>(null);

  async function handleAsk() {
    if (!question.trim()) return;
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const res = await askQuestion(question);
      setResult(res);
    } catch (err) {
      setError("Couldn't reach DevPulse. Is the API running?");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="bg-surface border border-border rounded-lg overflow-hidden">
      {/* Prompt bar */}
      <div className="flex items-center gap-3 px-4 py-3 border-b border-border">
        <span className="text-amber font-mono text-sm">{">"}</span>
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleAsk()}
          placeholder="Ask what happened — e.g. was a mechanic matched for any bookings?"
          className="flex-1 bg-transparent font-mono text-sm text-ink placeholder-muted outline-none"
        />
        <button
          onClick={handleAsk}
          disabled={loading}
          className="text-xs font-mono px-3 py-1.5 rounded border border-amber text-amber hover:bg-amber hover:text-bg transition-colors disabled:opacity-40"
        >
          {loading ? "thinking..." : "ask"}
        </button>
      </div>

      {/* Terminal readout */}
      <div className="px-4 py-4 min-h-[140px] font-mono text-sm leading-relaxed">
        {!result && !loading && !error && (
          <span className="text-muted">Ask a question about your system's events above.</span>
        )}
        {loading && (
          <span className="text-muted">
            retrieving evidence and reasoning<span className="cursor-blink">_</span>
          </span>
        )}
        {error && <span className="text-error">{error}</span>}
        {result && (
          <div>
            <p className="text-ink">
              {result.answer}
              <span className="text-amber cursor-blink">▍</span>
            </p>
            {result.sources.length > 0 && (
              <div className="mt-4 flex flex-wrap gap-2">
                {result.sources.map((s) => (
                  <div key={s.event_id} className="relative">
                    <button
                      onClick={() => setOpenSource(openSource === s.event_id ? null : s.event_id)}
                      className="text-xs px-2 py-1 rounded border border-border text-muted hover:border-amber hover:text-amber transition-colors"
                    >
                      {s.service}/{s.event_type}
                    </button>
                    {openSource === s.event_id && (
                      <div className="absolute z-10 mt-1 w-64 p-2 bg-bg border border-border rounded text-xs text-ink shadow-lg">
                        {s.message}
                        <div className="text-muted mt-1">{new Date(s.occurred_at).toLocaleString()}</div>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}