# Overall Approach & Plan of Action — Command Center

Interactive hub for scheduling HR interviews across career pages, portals, LinkedIn DMs, cold email, references, and learning — with **PWA install**, **Activity feed**, and **editable References**.

## Quick start

```bash
cd "Overall Approach and Plan of Action"
npm install
npm run snapshot
npm run dev          # http://localhost:5175
```

With local API (references + activity persistence):

```bash
npm run dev:full     # Vite + API on :3001
```

## Mobile install (PWA)

1. Deploy to Vercel (`vercel` or connect GitHub repo)
2. Open the live URL on your phone
3. **Add to Home Screen** (Chrome → Install app / Safari → Share → Add to Home Screen)
4. **Reload data** in footer or restart app after each deploy to pull latest snapshot

## Activity feed

```bash
npm run log:activity -- --agent cursor --channel references --message "Updated contact list"
```

Sources: `outreach_events.jsonl`, apply-bot runs, snapshot builds, KV/local store.

## References

- **Quick Add** form at top of References tab
- Inline edit, WhatsApp (`wa.me`), copy-to-clipboard
- Primary ↔ Secondary one-click per row
- **Link to Windows**: enable Phone Link clipboard sync to paste numbers on phone

## Deploy (Vercel)

1. Push to GitHub
2. Import project in Vercel — root: `Overall Approach and Plan of Action`
3. Add **Vercel KV** storage and link env vars (`KV_REST_API_URL`, `KV_REST_API_TOKEN`)
4. Build runs `npm run build` (snapshot + Vite + PWA)

## Ports

| App | Port |
|-----|------|
| This hub | 5175 |
| Local API | 3001 |
| Cold Email | 5174 |
| Next.js dashboard | 3000 |
