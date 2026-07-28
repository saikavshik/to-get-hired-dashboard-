# To Get Hired — Platform Overview

**Profile:** AI GTM & Product Growth Operator v2  
**Updated:** June 2026  
**Candidate:** V. Sai Kavshik · vsaikavshik2004@gmail.com

---

## 1. What we created

| Asset | Location | Count |
|-------|----------|-------|
| Career-page applications | `Company Careers page applications/` | **57** folders |
| Portal discoveries | `Job portal applications/` | **8** folders |
| Master CV | `Printable Printable Latest VSaiKavshik_ATS_Polished_CV.pdf` | AI GTM & Product Growth Operator tagline |
| Python pipeline | `applications/` | scrape → tailor CV → answers |
| Static dashboard | `job-leads-june2026.html` | **65** jobs, source filters |
| Interactive dashboard | `dashboard/` | Next.js + `db_snapshot.json` |
| Sync layer | `sync/sync_to_supabase.py` | Local snapshot + optional Supabase |
| Apply automation | `apply-bot/runner.py` | Playwright semi-auto apply |
| Database schema | `supabase/migrations/001_initial.sql` | jobs, applications, answers, artifacts, apply_runs |

### Per-job folder (6 artifacts)

Each `{Company}__{Role}/` contains:

1. `job_description.md` — scraped or seeded JD  
2. `job_meta.json` — ATS platform, `profile_version`, scrape status  
3. `keywords.json` — JD keywords + CV coverage score  
4. `VSaiKavshik_ATS_CV__{Company}.pdf` — tailored ATS CV  
5. `application_answers.md` + `.pdf` — screening Q&A  
6. `scrape_log.txt` — scrape audit trail  

---

## 2. How everything functions

```
Curated jobs (job_scraper_apify.py)
        ↓
export_dashboard_jobs / portal_job_inventory
        ↓
jobs_manifest.json + portal_jobs_manifest.json
        ↓
run_all.py (per job)
   scrape_jobs.py  → Firecrawl CLI
   tailor_cv.py    → ReportLab PDF
   generate_answers.py
        ↓
Application folders
        ↓
sync/sync_to_supabase.py → db_snapshot.json (+ Supabase if configured)
        ↓
dashboard/ (Next.js) + apply-bot/runner.py
```

### Commands

```bash
# Regenerate career manifest
python applications/job_inventory.py

# Discover portal jobs (7-day seeds + Firecrawl when available)
python applications/discover_portal_jobs.py
python applications/portal_job_inventory.py

# Process all career jobs (skip re-scrape if JD exists)
python applications/run_all.py --force --skip-scrape --source careers

# Process portal jobs
python applications/run_all.py --force --skip-scrape --source portal

# Sync to backend snapshot
python sync/sync_to_supabase.py

# Rebuild static HTML dashboard
python update_dashboard.py

# Regenerate master CV
python generate_cv.py
```

---

## 3. Dashboards

| Dashboard | URL / path | Backend |
|-----------|------------|---------|
| **Static (offline)** | `job-leads-june2026.html` | Embedded `JOBS` array — open in browser |
| **Interactive** | `dashboard/` → `npm run dev` → http://localhost:3000 | Reads `applications/db_snapshot.json` |
| **Batch report** | `applications/BATCH_STATUS.md` | Pipeline output |

### Interactive dashboard pages

- `/` — KPIs (total jobs, ready, applied, avg CV coverage)  
- `/jobs` — filterable table  
- `/jobs/[id]` — JD, answers, tailored CV path, apply link  
- `/queue` — ready-to-apply list + CLI commands  
- `/activity` — apply run log (when Supabase/sync enabled)  

---

## 4. Database (Supabase)

**Schema:** `supabase/migrations/001_initial.sql`

| Table | Purpose |
|-------|---------|
| `jobs` | One row per posting |
| `applications` | Status: draft → ready → applying → applied |
| `screening_answers` | Q&A for form fill |
| `artifacts` | CV PDF, answers PDF, JD paths |
| `apply_runs` | Playwright automation audit log |

**Setup:**

1. Create Supabase project  
2. Run migration SQL in SQL editor  
3. Copy `.env.example` → `.env` with keys  
4. `python sync/sync_to_supabase.py`  

Without Supabase credentials, the platform uses **`applications/db_snapshot.json`** (fully functional for local dashboard).

---

## 5. How to apply

### Easiest — apply packet (recommended, no bot sign-in)

```bash
python apply-bot/runner.py --job-id 1 --packets
```

The bot finds all matching roles, then opens a **local apply packet page** in your normal browser. Click each **Open apply page** link — you stay logged into HubSpot, Google, etc. in Chrome/Edge. Copy screening answers from the packet; upload CV from the path shown.

### One-time login (for full automation)

```bash
python apply-bot/save_login.py --site hubspot
python apply-bot/runner.py --job-id 1 --use-profile
```

Sign in once; future runs reuse `apply-bot/chrome-profile/`.

### Full bot automation (fills forms for you)

```bash
python apply-bot/runner.py --job-id 1 --use-profile
```

Guest apply is attempted first on Greenhouse/Lever (often no account needed).

**Safety:** No auto-submit unless `--confirm-submit`. Logs: `apply-bot/packets/` and `apply_listings_log.json`.

---

## 6. Profile: AI GTM & Product Growth Operator

**Primary title** on master CV and tailored applications.  
**Similar roles targeted:** AI GTM & Product Growth Operator, GenAI Implementation Specialist, AI Enablement Strategist, Marketing AI Strategist, AI GTM Strategist, plus performance/growth/MarTech analyst tracks.

**Excluded:** Varun/data-analytics proxy roles (USI data analyst, pure tech consulting, APM).

---

## 7. Maintenance

| Task | Command |
|------|---------|
| New portal discovery | `discover_portal_jobs.py` + `portal_job_inventory.py` |
| Retrofit all CVs after profile change | `run_all.py --force --skip-scrape --source all` |
| Update dashboard data | `sync/sync_to_supabase.py` + refresh Next.js |
| Regenerate static HTML | `update_dashboard.py` |

---

*Generated as part of the To Get Hired Full Platform implementation.*
