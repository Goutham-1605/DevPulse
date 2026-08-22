"use client";

import { useEffect, useState } from "react";
import { fetchEvents, EventItem } from "@/lib/api";

const severityColor: Record<string, string> = {
  info: "border-info",
  warning: "border-warning",
  error: "border-error",
};

export default function EventFeed() {
  const [events, setEvents] = useState<EventItem[]>([]);
  const [error, setError] = useState(false);

  async function load() {
    try {
      const data = await fetchEvents();
      setEvents(data);
      setError(false);
    } catch {
      setError(true);
    }
  }

  useEffect(() => {
    load();
    const interval = setInterval(load, 5000); // poll every 5s — good enough for an MVP feed
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="bg-surface border border-border rounded-lg overflow-hidden flex flex-col h-full">
      <div className="px-4 py-3 border-b border-border flex items-center justify-between">
        <span className="font-mono text-xs text-muted uppercase tracking-wider">Live events</span>
        <span className="w-2 h-2 rounded-full bg-amber" />
      </div>
      <div className="overflow-y-auto flex-1 divide-y divide-border">
        {error && <div className="p-4 text-xs text-error font-mono">Couldn't reach DevPulse.</div>}
        {!error && events.length === 0 && (
          <div className="p-4 text-xs text-muted font-mono">No events yet.</div>
        )}
        {events.map((e) => (
          <div key={e.event_id} className={`px-4 py-2.5 border-l-2 ${severityColor[e.severity]}`}>
            <div className="flex items-center justify-between">
              <span className="font-mono text-xs text-ink">
                {e.service}/{e.event_type}
              </span>
              <span className="font-mono text-[10px] text-muted">
                {new Date(e.occurred_at).toLocaleTimeString()}
              </span>
            </div>
            <p className="text-xs text-muted mt-0.5 truncate">{e.message}</p>
          </div>
        ))}
      </div>
    </div>
  );
}