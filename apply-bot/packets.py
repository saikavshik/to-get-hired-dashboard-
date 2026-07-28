#!/usr/bin/env python3
"""Apply packets — open roles in YOUR browser with CV + answers ready (no bot sign-in)."""

from __future__ import annotations

import html
import json
import webbrowser
from datetime import datetime, timezone
from pathlib import Path

PACKETS_ROOT = Path(__file__).resolve().parent / "packets"


def _esc(text: str) -> str:
    return html.escape(text or "")


def build_packet_page(
    job_id: int,
    company: str,
    parent_role: str,
    cv_path: Path | None,
    answers: list[tuple[str, str]],
    postings: list[dict],
    cover_letter_path: Path | None = None,
) -> Path:
    """Write apply-bot/packets/job_{id}/index.html and return its path."""
    out_dir = PACKETS_ROOT / f"job_{job_id}"
    out_dir.mkdir(parents=True, exist_ok=True)
    index_path = out_dir / "index.html"

    cv_display = str(cv_path) if cv_path and cv_path.exists() else "Not found — run tailor_cv first"
    cover_display = (
        str(cover_letter_path)
        if cover_letter_path and cover_letter_path.exists()
        else "Not found - regenerate cover letters"
    )
    answers_html = ""
    for q, a in answers[:12]:
        answers_html += f"""
        <details class="answer-block">
          <summary>{_esc(q[:120])}</summary>
          <p>{_esc(a)}</p>
          <button type="button" onclick="copyText(this)" data-copy="{_esc(a)}">Copy answer</button>
        </details>"""

    rows = ""
    for i, post in enumerate(postings, 1):
        title = _esc(post.get("title", f"Role {i}"))
        url = _esc(post.get("url", ""))
        score = post.get("score", "")
        rows += f"""
        <tr>
          <td>{i}</td>
          <td><strong>{title}</strong><br><span class="muted">score {score}</span></td>
          <td><a class="btn" href="{url}" target="_blank" rel="noopener">Open apply page</a></td>
          <td><button type="button" class="btn secondary" onclick="markDone(this)">Done</button></td>
        </tr>"""

    profile_path = Path(__file__).resolve().parent / "profile.json"
    profile = json.loads(profile_path.read_text(encoding="utf-8")) if profile_path.exists() else {}

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Apply packet — {_esc(company)}</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 960px; margin: 24px auto; padding: 0 16px; color: #0f172a; }}
    h1 {{ font-size: 1.5rem; }}
    .muted {{ color: #64748b; font-size: 0.9rem; }}
    .card {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 16px; margin: 16px 0; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 12px; }}
    th, td {{ text-align: left; padding: 10px 8px; border-bottom: 1px solid #e2e8f0; vertical-align: top; }}
    .btn {{ display: inline-block; padding: 8px 14px; background: #0f172a; color: #fff; border-radius: 6px;
            text-decoration: none; border: none; cursor: pointer; font-size: 14px; }}
    .btn.secondary {{ background: #475569; }}
    tr.done td {{ opacity: 0.5; text-decoration: line-through; }}
    .answer-block {{ margin: 8px 0; }}
    code {{ font-size: 12px; word-break: break-all; }}
  </style>
</head>
<body>
  <h1>{_esc(company)} — apply packet</h1>
  <p class="muted">Job #{job_id} · {_esc(parent_role)} · generated {datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}</p>

  <div class="card">
    <strong>Easier workflow (no bot sign-in)</strong>
    <ol>
      <li>Click <strong>Open apply page</strong> — opens in <em>your</em> normal browser (stay logged in there).</li>
      <li>Upload CV from path below; copy screening answers from this page.</li>
      <li>Click <strong>Done</strong> when submitted.</li>
    </ol>
  </div>

  <div class="card">
    <strong>Your details</strong>
    <p>{_esc(profile.get("name", ""))} · {_esc(profile.get("email", ""))} · {_esc(profile.get("phone", ""))}</p>
    <p><strong>CV file:</strong><br><code>{_esc(cv_display)}</code></p>
    <p><strong>Cover letter:</strong><br><code>{_esc(cover_display)}</code></p>
    <button type="button" class="btn secondary" onclick="copyText(this)" data-copy="{_esc(profile.get("email", ""))}">Copy email</button>
  </div>

  <h2>Roles to apply ({len(postings)})</h2>
  <table>
    <thead><tr><th>#</th><th>Role</th><th>Link</th><th>Status</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>

  <h2>Screening answers</h2>
  {answers_html or "<p class='muted'>No answers file yet.</p>"}

  <script>
    function copyText(btn) {{
      const t = btn.getAttribute("data-copy") || "";
      navigator.clipboard.writeText(t).then(() => {{
        const old = btn.textContent;
        btn.textContent = "Copied!";
        setTimeout(() => btn.textContent = old, 1200);
      }});
    }}
    function markDone(btn) {{
      btn.closest("tr").classList.add("done");
      btn.textContent = "✓";
    }}
  </script>
</body>
</html>"""

    index_path.write_text(page, encoding="utf-8")
    manifest = {
        "job_id": job_id,
        "company": company,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "posting_count": len(postings),
        "postings": postings,
        "index_html": str(index_path),
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return index_path


def open_packet_in_browser(index_path: Path) -> None:
    webbrowser.open(index_path.resolve().as_uri())


def build_master_index(entries: list[dict]) -> Path:
    """Dashboard-wide packet index linking all job packets."""
    out_dir = PACKETS_ROOT
    out_dir.mkdir(parents=True, exist_ok=True)
    index_path = out_dir / "index.html"
    rows = ""
    for e in entries:
        rel = Path(e["index_html"]).relative_to(out_dir).as_posix()
        rows += f"""
        <tr>
          <td>{e['job_id']}</td>
          <td><strong>{_esc(e['company'])}</strong></td>
          <td>{e['posting_count']} roles</td>
          <td><a class="btn" href="{_esc(rel)}">Open packet</a></td>
        </tr>"""
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Apply packets</title>
<style>
  body {{ font-family: system-ui,sans-serif; max-width: 900px; margin: 24px auto; padding: 0 16px; }}
  table {{ width: 100%; border-collapse: collapse; }}
  th, td {{ text-align: left; padding: 10px; border-bottom: 1px solid #e2e8f0; }}
  .btn {{ padding: 8px 14px; background: #0f172a; color: #fff; border-radius: 6px; text-decoration: none; }}
</style></head><body>
<h1>Apply packets — all companies</h1>
<p>Open each packet in your logged-in browser. No bot sign-in required.</p>
<table><thead><tr><th>ID</th><th>Company</th><th>Roles</th><th></th></tr></thead>
<tbody>{rows}</tbody></table>
</body></html>"""
    index_path.write_text(page, encoding="utf-8")
    return index_path
