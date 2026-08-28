/**
 * DevPulse client SDK.
 *
 * Design principle: DevPulse being down, slow, or misconfigured must
 * NEVER crash or block the host application. emit() is fire-and-forget —
 * it never throws, and it never awaits inside the caller's request path.
 */
class DevPulseClient {
  constructor({ apiKey, ingestUrl } = {}) {
    if (!apiKey) {
      throw new Error("DevPulse: apiKey is required to construct a client");
    }
    this.apiKey = apiKey;
    this.ingestUrl = (ingestUrl || "http://localhost:8000").replace(/\/$/, "");
  }

  /**
   * Send one event. Safe to call and forget — do not await this in a hot path.
   * @param {{service: string, eventType: string, severity?: string, message: string, metadata?: object}} event
   */
  emit(event) {
    if (!event || !event.service || !event.eventType || !event.message) {
      console.warn("[devpulse-client] emit() requires service, eventType, and message — skipping");
      return;
    }

    const payload = {
      service: event.service,
      event_type: event.eventType,
      severity: event.severity || "info",
      message: event.message,
      metadata: event.metadata || {},
    };

    fetch(`${this.ingestUrl}/api/ingest`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-API-Key": this.apiKey,
      },
      body: JSON.stringify(payload),
    }).catch((err) => {
      // Swallow errors deliberately — an observability tool must never
      // become the reason your actual app breaks.
      console.warn("[devpulse-client] failed to emit event:", err.message);
    });
  }
}

module.exports = DevPulseClient;