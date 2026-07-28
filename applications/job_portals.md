# Job Portals Catalog

Profile: **AI GTM & Product Growth Operator v2** | Recency window: **7 days**

## P1 — Primary

| Portal | Method | Notes |
|--------|--------|-------|
| LinkedIn Jobs | Apify `vaclavrut/linkedin-jobs-scraper` | Filter 0-2 yrs, AI strategist titles |
| Naukri.com | Firecrawl search | Strict ATS keywords |
| Indeed India | Firecrawl `site:in.indeed.com` | Resolve `viewjob` URLs |
| Glassdoor India | Firecrawl `site:glassdoor.co.in` | 13+ LPA filter |

## P2 — Secondary

foundit, Instahyre, IIM Jobs, Apna

## P3 — Tertiary

Internshala, Cutshort, Wellfound, Hirect, Shine, TimesJobs

## Excluded

BeBee/spam aggregators; pure SQL/BI data-analyst roles (Varun proxy).

Machine-readable: [`job_portals_catalog.json`](job_portals_catalog.json)
