const DevPulseClient = require("../index");

beforeEach(() => {
  global.fetch = jest.fn(() => Promise.resolve({ ok: true }));
  jest.spyOn(console, "warn").mockImplementation(() => {});
});

afterEach(() => {
  jest.restoreAllMocks();
});

test("constructor requires an apiKey", () => {
  expect(() => new DevPulseClient({})).toThrow("apiKey is required");
});

test("emit() sends a correctly-shaped request for valid input", () => {
  const client = new DevPulseClient({ apiKey: "test-key", ingestUrl: "http://localhost:8000" });

  client.emit({
    service: "auth",
    eventType: "login_failed",
    severity: "warning",
    message: "Invalid credentials",
    metadata: { userId: "123" },
  });

  expect(global.fetch).toHaveBeenCalledWith(
    "http://localhost:8000/api/ingest",
    expect.objectContaining({
      method: "POST",
      headers: expect.objectContaining({ "X-API-Key": "test-key" }),
    })
  );

  const body = JSON.parse(global.fetch.mock.calls[0][1].body);
  expect(body.event_type).toBe("login_failed"); // eventType -> event_type
  expect(body.severity).toBe("warning");
});

test("emit() defaults severity to 'info' when omitted", () => {
  const client = new DevPulseClient({ apiKey: "test-key" });
  client.emit({ service: "auth", eventType: "login_ok", message: "fine" });

  const body = JSON.parse(global.fetch.mock.calls[0][1].body);
  expect(body.severity).toBe("info");
});

test("emit() never throws on missing required fields — it warns and returns", () => {
  const client = new DevPulseClient({ apiKey: "test-key" });
  expect(() => client.emit({ service: "auth" })).not.toThrow();
  expect(global.fetch).not.toHaveBeenCalled();
  expect(console.warn).toHaveBeenCalled();
});

test("emit() never throws even if the network call itself fails", async () => {
  global.fetch = jest.fn(() => Promise.reject(new Error("network down")));
  const client = new DevPulseClient({ apiKey: "test-key" });

  expect(() => client.emit({ service: "auth", eventType: "x", message: "x" })).not.toThrow();


  await new Promise((resolve) => setImmediate(resolve));
  expect(console.warn).toHaveBeenCalledWith(
    expect.stringContaining("failed to emit event"),
    expect.any(String)
  );
});