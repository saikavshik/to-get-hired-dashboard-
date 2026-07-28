# Deploy Master Dashboard (Get Hired Command Center)

Host the **Overall Approach and Plan of Action** app on the web. On deploy, the build copies your **To Get Hired** workspace files into `/workspace/` so dashboard links open real files (CV, outreach JSON, markdown, etc.).

---

## Recommended: Vercel (free)

**Why:** Free tier, HTTPS, custom domain later, matches existing `vercel.json` + API routes.

### Step 1 — Build locally (verify first)

```powershell
cd "C:\Users\USER\OneDrive\Desktop\VS Code Files\To Get Hired\Overall Approach and Plan of Action"
npm install
npm run build
```

This runs:
1. Workspace snapshot (`workspace-snapshot.json`)
2. Copy workspace files → `public/workspace/` (~88 MB docs, no `node_modules`)
3. Build cold-email app → `public/cold-email/`
4. Vite production build → `dist/`

Preview locally:

```powershell
npm run preview
```

Open http://localhost:4173 — test **Overview → Linked Dashboards** and open a `.md` file under `/workspace/`.

### Step 2 — Deploy with Vercel CLI (use **prebuilt** — smaller upload)

```powershell
cd "C:\Users\USER\OneDrive\Desktop\VS Code Files\To Get Hired\Overall Approach and Plan of Action"
npm run build
npx vercel deploy --prebuilt --prod
```

**Important:** Use `--prebuilt` so Vercel only uploads `dist/` (~90 MB), not `node_modules` (~180 MB).

If you see `api-upload-free` / “try again in 24 hours”, wait until the limit resets, then run the same two commands again.

First deploy prompts:
- **Set up and deploy?** → Yes
- **Project name** → `get-hired-command-center` (lowercase, no spaces)
- **Link to existing?** → Yes if project already created

### Step 2b — Login (if needed)

```powershell
npx vercel login
```

### Step 3 — Optional: GitHub + auto-deploy

1. Create a **private** GitHub repo (only upload `Overall Approach and Plan of Action/` + parent workspace files needed for build, or whole `To Get Hired` folder).
2. [vercel.com](https://vercel.com) → **Add New Project** → import repo.
3. **Root Directory:** `Overall Approach and Plan of Action`
4. **Build Command:** `npm run build`
5. **Output Directory:** `dist`
6. Deploy — every push redeploys.

### References API on Vercel (optional)

Reference edits sync to server when you set Upstash Redis (Vercel KV):

1. Vercel project → **Storage** → create Redis / KV.
2. Env vars auto-added: `KV_REST_API_URL`, `KV_REST_API_TOKEN`.
3. Redeploy.

Without KV, references still work via **localStorage** on your phone/PC.

---

## Alternative: Hostinger (static upload)

1. Run `npm run build` locally.
2. Hostinger → **Websites** → your site → **File Manager**.
3. Upload **everything inside** `dist/` to `public_html/` (not the `dist` folder itself — its contents).
4. Ensure `index.html` is at `public_html/index.html`.

**Limits:** No serverless API unless Hostinger supports Node. Use localStorage for references. Cold email + workspace files still work as static assets.

---

## What gets hosted

| URL path | Contents |
|----------|----------|
| `/` | Master dashboard (Overview, Career, Portals, LinkedIn, Email, Refs, Learn, Prep, Parks) |
| `/cold-email/` | Meet Method cold email app |
| `/workspace/...` | Copy of To Get Hired files (md, json, csv, pdf, html, apps — no `node_modules`) |
| `/api/references` | Reference overrides (needs Vercel KV for persistence) |
| `/api/activity` | Activity log API |

**Not hosted (run locally):**
- Next.js `dashboard/` on `localhost:3000` — link points to Applications Index in `/workspace/`
- `apply-bot` Python runner — link opens packet HTML in `/workspace/apply-bot/packets/`

---

## After data changes

On your PC, before redeploy:

```powershell
cd "Overall Approach and Plan of Action"
npm run build
npx vercel --prod
```

Or push to GitHub if connected.

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| 404 on `/workspace/My_Profile.md` | Re-run `npm run build` (copy step) |
| Cold email blank | Check `/cold-email/` loads; rebuild includes `build-cold-email.mjs` |
| Build too large for Vercel | Reduce copied files in `scripts/copy-workspace-assets.mjs` |
| References not syncing across devices | Add Vercel KV / use localStorage only |

---

*Last updated: 27 Jul 2026*
