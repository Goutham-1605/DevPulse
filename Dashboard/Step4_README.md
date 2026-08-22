# Step 4 — Dashboard

## Folder structure
```
dashboard/
├── package.json
├── tailwind.config.js
├── postcss.config.js
├── tsconfig.json
├── .env.local.example
├── app/
│   ├── layout.tsx
│   ├── page.tsx
│   └── globals.css
├── components/
│   ├── QueryTerminal.tsx
│   └── EventFeed.tsx
└── lib/
    └── api.ts
```

## 1. Install dependencies
```bash
cd dashboard
npm install
```

## 2. Set your env vars
```bash
copy .env.local.example .env.local
```
(This points the dashboard at your local API and gives it the seed project's API key — same one you've been testing with.)

## 3. Make sure the backend is running
You need **both** of these running in their own terminals (from Steps 1-3):
- Docker containers: `docker compose up -d` (from the root folder)
- The RAG API: `uvicorn main:app --reload --port 8000` (from `rag-api`, venv activated)

## 4. Start the dashboard
```bash
npm run dev
```
Open `http://localhost:3000` in your browser.

## 5. What you should see
- A dark terminal-style query bar at the top — type a question and hit Enter or click "ask"
- The answer streams into a readout below, with clickable citation chips showing exactly which events it used
- A live event feed on the right, polling for new events every 5 seconds

Try the same question you tested via `/docs`: *"Was a mechanic matched for any bookings?"*

## If something doesn't load
Open your browser's DevTools console (F12) — a CORS error or a failed fetch will show up there clearly, and it'll usually mean one of the two backend pieces (Docker or the API) isn't actually running.