# devpulse-client

Tiny SDK for sending events to a self-hosted DevPulse instance. No dependencies — uses Node's built-in `fetch` (Node 18+).

## Install (local development)

Since this isn't published to npm, install it as a local file dependency from another project (e.g. TyreHero):

```bash
npm install ../devpulse-client
```

(Adjust the relative path to wherever `devpulse-client` sits relative to the project installing it.)

## Usage

```js
const DevPulseClient = require("devpulse-client");

const devpulse = new DevPulseClient({
  apiKey: process.env.DEVPULSE_API_KEY,
  ingestUrl: process.env.DEVPULSE_INGEST_URL || "http://localhost:8000",
});

devpulse.emit({
  service: "auth",
  eventType: "login_failed",
  severity: "warning",
  message: "Invalid credentials on login attempt",
  metadata: { userId: "user-123" },
});
```

## Design notes

- **`emit()` never throws and never blocks.** If DevPulse is down or the network call fails, it logs a warning and moves on — it will never be the reason your actual application crashes or slows down.
- **Don't `await` it in a request's critical path.** It's designed to be fire-and-forget; call it and keep going.
- **`severity`** defaults to `"info"` if omitted.
- **`metadata`** is a free-form object for anything extra you want searchable later (IDs, distances, latencies, etc).