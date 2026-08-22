import QueryTerminal from "@/components/QueryTerminal";
import EventFeed from "@/components/EventFeed";

export default function Dashboard() {
  return (
    <main className="min-h-screen p-6 md:p-10">
      <header className="flex items-center gap-3 mb-8">
        <span className="w-2 h-2 rounded-full bg-amber" />
        <h1 className="font-mono text-lg text-ink tracking-tight">DevPulse</h1>
        <span className="text-muted text-sm">— ask what broke, in plain English</span>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <QueryTerminal />
        </div>
        <div className="lg:col-span-1 h-[420px]">
          <EventFeed />
        </div>
      </div>
    </main>
  );
}