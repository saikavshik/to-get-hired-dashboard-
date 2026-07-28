#!/usr/bin/env python3
"""Regenerate job-leads-june2026.html (full rebuild) + markdown companion."""

from __future__ import annotations

import json
from pathlib import Path

from export_dashboard_jobs import build_jobs, to_js

ROOT = Path(__file__).resolve().parent
HTML = ROOT / "job-leads-june2026.html"
MD = ROOT / "job-leads-june2026.md"
PORTAL_MANIFEST = ROOT / "applications" / "portal_jobs_manifest.json"


def load_all_jobs() -> list[dict]:
    jobs = build_jobs()
    for j in jobs:
        j.setdefault("source", "career_page")
        j.setdefault("live", False)
    if PORTAL_MANIFEST.exists():
        portal = json.loads(PORTAL_MANIFEST.read_text(encoding="utf-8"))
        for j in portal:
            j.setdefault("source", "portal")
            j.setdefault("live", True)
        jobs.extend(portal)
    return jobs


def write_md(jobs: list[dict]) -> None:
    lines = [
        "# Job Leads Dashboard — June 2026",
        "",
        f"**Total:** {len(jobs)} leads | Profile: **AI GTM & Product Growth Operator v2**",
        f"**Career pages:** {sum(1 for j in jobs if j.get('source')=='career_page')} | "
        f"**Portal discoveries:** {sum(1 for j in jobs if j.get('source')=='portal')}",
        "",
    ]
    for j in jobs:
        src = j.get("source", "career_page")
        lines.append(
            f"- [{src}] **{j['role']}** @ {j['co']} — {j['sal']} — {j['url']}"
        )
    MD.write_text("\n".join(lines), encoding="utf-8")


def build_html(jobs: list[dict]) -> str:
    body = ",\n".join(to_js(j) for j in jobs)
    types = sorted({j["type"] for j in jobs})
    type_opts = "".join(f'<option value="{t}">{t}</option>' for t in types)
    career_n = sum(1 for j in jobs if j.get("source") == "career_page")
    portal_n = sum(1 for j in jobs if j.get("source") == "portal")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Job Leads — AI GTM & Product Growth Operator · V. Sai Kavshik</title>
<style>
:root{{--navy:#0f172a;--bg:#f1f5f9;--card:#fff;--border:#e2e8f0;--muted:#64748b;--text:#1e293b}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:system-ui,sans-serif;background:var(--bg);color:var(--text);line-height:1.5}}
.hdr{{background:linear-gradient(135deg,#0f172a,#1e293b);color:#fff;padding:28px 20px}}
.hdr h1{{font-size:1.8rem;font-weight:800}}
.badge-pill{{display:inline-block;margin-top:8px;padding:4px 10px;border-radius:999px;
  background:#10b98133;border:1px solid #10b981;color:#a7f3d0;font-size:.8rem}}
.main{{max-width:1200px;margin:0 auto;padding:20px}}
.filt{{background:var(--card);border:1px solid var(--border);border-radius:10px;padding:14px;margin-bottom:16px;display:flex;flex-wrap:wrap;gap:10px}}
.filt input,.filt select{{padding:8px 12px;border:1px solid var(--border);border-radius:6px;font:inherit}}
.filt input{{flex:1;min-width:180px}}
.stats{{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:16px}}
.chip{{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:8px 14px;font-size:.85rem}}
.card{{background:var(--card);border:1px solid var(--border);border-radius:10px;padding:16px;margin-bottom:10px;display:flex;gap:12px;justify-content:space-between}}
.card .role{{font-weight:700;font-size:1rem}}
.card .co{{color:var(--muted);font-size:.9rem}}
.card .notes{{font-size:.85rem;margin-top:6px;color:#334155}}
.badges span{{display:inline-block;font-size:.72rem;padding:2px 8px;border-radius:4px;margin-right:4px;background:#e2e8f0}}
.badges .live{{background:#fee2e2;color:#991b1b}}
.badges .portal{{background:#dbeafe;color:#1e40af}}
.apply{{align-self:center;padding:8px 14px;background:#0f172a;color:#fff;text-decoration:none;border-radius:6px;font-size:.85rem;white-space:nowrap}}
.empty{{text-align:center;padding:40px;color:var(--muted)}}
.footer{{text-align:center;padding:20px;font-size:.8rem;color:var(--muted)}}
.footer a{{color:#2563eb}}
</style>
</head>
<body>
<header class="hdr">
  <h1>Job Leads — V. Sai Kavshik</h1>
  <p>AI GTM & Product Growth Operator · 0-2 yrs · B.Tech CS (AI/ML) · Target 13+ LPA</p>
  <span class="badge-pill">Profile v2 · {len(jobs)} leads ({career_n} career + {portal_n} portal)</span>
</header>
<main class="main">
  <div class="stats" id="statsBar"></div>
  <div class="filt">
    <input type="search" id="q" placeholder="Search role, company, notes…" oninput="render()">
    <select id="locF" onchange="render()"><option value="">All locations</option>
      <option>REMOTE</option><option>ABROAD</option><option>BLR-HYBRID</option><option>BLR-ONSITE</option></select>
    <select id="catF" onchange="render()"><option value="">All types</option>{type_opts}</select>
    <select id="srcF" onchange="render()"><option value="">All sources</option>
      <option value="career_page">Career page</option><option value="portal">Job portal</option></select>
    <select id="salF" onchange="render()"><option value="0">Any salary</option>
      <option value="10">10+ LPA</option><option value="13">13+ LPA</option><option value="15">15+ LPA</option></select>
    <button type="button" onclick="clearAll()">Clear</button>
  </div>
  <p id="cline" style="margin-bottom:12px;font-size:.9rem"></p>
  <div id="cards"></div>
</main>
<p class="footer">Interactive backend: <a href="../dashboard/README.md">dashboard/</a> (Next.js + Supabase) · <a href="applications/BATCH_STATUS.md">Batch status</a></p>
<script>
const JOBS = [
{body}
];
function render() {{
  const q=document.getElementById('q').value.trim().toLowerCase();
  const loc=document.getElementById('locF').value;
  const cat=document.getElementById('catF').value;
  const src=document.getElementById('srcF').value;
  const sal=parseInt(document.getElementById('salF').value,10)||0;
  const filtered=JOBS.filter(j=>{{
    if(loc&&j.loc!==loc)return false;
    if(cat&&j.type!==cat)return false;
    if(src&&(j.source||'career_page')!==src)return false;
    if(sal&&sal>j.min)return false;
    if(q){{const h=(j.role+' '+j.co+' '+j.region+' '+j.notes+' '+j.type).toLowerCase();if(!h.includes(q))return false;}}
    return true;
  }});
  document.getElementById('cline').innerHTML='<b>'+filtered.length+'</b> of <b>'+JOBS.length+'</b> shown';
  const el=document.getElementById('cards');
  if(!filtered.length){{el.innerHTML='<div class="empty">No matches</div>';return;}}
  el.innerHTML=filtered.map(j=>`
    <article class="card">
      <div>
        <div class="role">${{j.role}}</div>
        <div class="co">${{j.co}} · ${{j.region}}</div>
        <div class="badges">
          <span>${{j.loc}}</span>
          <span>${{j.type}}</span>
          ${{(j.source||'career_page')==='portal'?'<span class="portal">Portal</span>':''}}
          ${{j.live?'<span class="live">7-day</span>':''}}
        </div>
        <p class="notes">${{j.sal}} — ${{j.notes.substring(0,200)}}…</p>
      </div>
      <a class="apply" href="${{j.url}}" target="_blank" rel="noopener">Apply →</a>
    </article>`).join('');
}}
function clearAll(){{['q','locF','catF','srcF','salF'].forEach((id,i)=>{{const el=document.getElementById(id);el.value=i===4?'0':'';}});render();}}
function renderStats() {{
  const n={{total:JOBS.length,rem:0,abr:0,hyb:0,ons:0,portal:0}};
  JOBS.forEach(j=>{{if(j.loc==='REMOTE')n.rem++;else if(j.loc==='ABROAD')n.abr++;else if(j.loc==='BLR-HYBRID')n.hyb++;else n.ons++;if((j.source||'')==='portal')n.portal++;}});
  document.getElementById('statsBar').innerHTML=
    `<span class="chip">Total: <b>${{n.total}}</b></span>
     <span class="chip">Remote: <b>${{n.rem}}</b></span>
     <span class="chip">Abroad: <b>${{n.abr}}</b></span>
     <span class="chip">Portal: <b>${{n.portal}}</b></span>`;
}}
renderStats();render();
</script>
</body>
</html>"""


def main() -> None:
    jobs = load_all_jobs()
    HTML.write_text(build_html(jobs), encoding="utf-8")
    write_md(jobs)
    print(f"Rebuilt dashboard with {len(jobs)} jobs")


if __name__ == "__main__":
    main()
