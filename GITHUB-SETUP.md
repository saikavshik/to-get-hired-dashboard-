# GitHub repository — what to upload & how to maintain

## Short answer

| Folder | Upload this? | What it is |
|--------|--------------|------------|
| **`public/workspace/`** or **`dist/workspace/`** | **No** | Auto-generated copy for the live site. Do not treat as source of truth. |
| **`Overall Approach and Plan of Action/`** alone | **No** | Dashboard app only — links break (parent files missing). |
| **`To Get Hired`** (entire project root) | **Yes** | Correct GitHub repository root. |

There is **no single pre-made “upload this” subfolder** today. The dashboard lives in one folder; the files it links to live in the parent tree. The build copies them into `workspace` for hosting.

---

## What your GitHub repo should look like

```
To Get Hired/                          ← REPOSITORY ROOT (push this whole folder)
├── Overall Approach and Plan of Action/   ← Master dashboard (Vite app)
│   ├── src/                               ← UI tabs (Career, LinkedIn, Email, etc.)
│   ├── public/                            ← snapshot JSON, referral data
│   ├── scripts/                           ← build + copy workspace for deploy
│   ├── api/                               ← references API (Vercel)
│   ├── package.json
│   └── vercel.json
├── My_Profile.md                          ← linked from Learn tab
├── consolidated.md                        ← Tech parks
├── applications/                          ← apply bot data
├── cold DM mailing/                       ← email outreach files
├── outreach-agent/                        ← LinkedIn DM queue
├── Company Careers page applications/
├── Job portal applications/
├── courses and certifications/
├── question bank interview prep/
├── Learnings- to get hired/
├── cold DM mailing/Claude Cold email strategy/  ← cold email app (built into /cold-email/)
├── apply-bot/
├── dashboard/                             ← separate Next.js app (optional, local)
└── GITHUB-SETUP.md                      ← this file
```

**Hosting config (Vercel or similar):**

- **Root directory:** `Overall Approach and Plan of Action`
- **Build command:** `npm run build`
- **Output directory:** `dist`

GitHub Pages alone does not run the `api/` routes; use **Vercel** connected to GitHub (free) for full dashboard + optional reference sync.

---

## First-time GitHub setup

```powershell
cd "C:\Users\USER\OneDrive\Desktop\VS Code Files\To Get Hired"

git init
git add .
git commit -m "Initial commit: Get Hired command center"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin main
```

Then on [vercel.com](https://vercel.com): **Add New Project** → import your GitHub repo → set **Root Directory** to `Overall Approach and Plan of Action` → Deploy.

---

## Future changes (best practice)

**Do not** delete the folder on GitHub and re-upload a new zip each time.

1. Edit files **in place** on your PC (same paths as above).
2. Commit and push:

```powershell
cd "C:\Users\USER\OneDrive\Desktop\VS Code Files\To Get Hired"
git add .
git commit -m "Update LinkedIn DMs / outreach queue"
git push
```

3. Vercel (if connected) rebuilds automatically.

### Where to edit what

| You changed… | Edit here |
|--------------|-----------|
| Dashboard UI, tabs, buttons | `Overall Approach and Plan of Action/src/` |
| KPI numbers, queue data | Run `npm run snapshot` in dashboard folder, or edit source JSON/CSV in parent folders |
| Profile, CV docs | `My_Profile.md`, PDFs at repo root |
| LinkedIn messages | `outreach-agent/Queue_LinkedIn.json` |
| Cold email data | `cold DM mailing/` |
| Job platforms list | `Overall Approach and Plan of Action/data/hiring-resources.json` |
| Learnings log | `Learnings- to get hired/Learning Documentation to Get Hired.md` |

After editing **source data** (not just UI), rebuild snapshot before deploy:

```powershell
cd "Overall Approach and Plan of Action"
npm run snapshot
git add .
git commit -m "Refresh snapshot"
git push
```

---

## What `workspace` is (for clarity)

- **During build:** `scripts/copy-workspace-assets.mjs` copies docs/data from the **whole repo** into `public/workspace/`.
- **After build:** same files appear in `dist/workspace/` for the live site URLs (`/workspace/My_Profile.md`, etc.).
- **You edit** the originals at repo root (`My_Profile.md`, `applications/`, …), **not** `public/workspace/`.

---

## Optional: rename dashboard folder later

If you want a cleaner name (e.g. `command-center/` instead of `Overall Approach and Plan of Action/`), rename the folder and update Vercel **Root Directory**. Paths inside scripts use relative `../` to parent — still works as long as the dashboard folder stays **one level inside** repo root.

---

*Last updated: Jul 2026*
