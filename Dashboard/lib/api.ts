const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const API_KEY = process.env.NEXT_PUBLIC_API_KEY || "";

export type Source = {
  event_id: string;
  service: string;
  event_type: string;
  message: string;
  occurred_at: string;
};

export type QueryResponse = {
  answer: string;
  sources: Source[];
};

export type EventItem = {
  event_id: string;
  service: string;
  event_type: string;
  severity: "info" | "warning" | "error";
  message: string;
  occurred_at: string;
};

export async function askQuestion(question: string): Promise<QueryResponse> {
  const res = await fetch(`${API_URL}/api/query`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-API-Key": API_KEY,
    },
    body: JSON.stringify({ question }),
  });
  if (!res.ok) throw new Error(`Query failed: ${res.status}`);
  return res.json();
}

export async function fetchEvents(): Promise<EventItem[]> {
  const res = await fetch(`${API_URL}/api/events`, {
    headers: { "X-API-Key": API_KEY },
  });
  if (!res.ok) throw new Error(`Fetching events failed: ${res.status}`);
  return res.json();
}