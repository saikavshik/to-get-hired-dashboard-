#!/usr/bin/env python3
"""Regenerate BATCH_STATUS.md from scrape_progress.json."""
import json
from datetime import datetime, timezone
from pathlib import Path

APP = Path(__file__).resolve().parent
prog = json.loads((APP / "scrape_progress.json").read_text(encoding="utf-8"))
results = sorted(prog.get("completed", {}).values(), key=lambda x: x["id"])
now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
ok = sum(1 for r in results if r.get("status") == "ok")
fail_n = sum(1 for r in results if r.get("status") != "ok")
lines = [
    f"# Batch Status — {now}",
    "",
    f"**Total processed:** {len(results)} | **OK:** {ok} | **Failed:** {fail_n}",
    "",
    "## Results",
    "",
    "| ID | Company | Role | Scrape | CV Coverage | Folder |",
    "|----|---------|------|--------|-------------|--------|",
]
for r in results:
    lines.append(
        f"| {r['id']} | {r.get('company', '')} | {r.get('role', '')[:40]} | "
        f"{r.get('scrape_status', '')} | {r.get('coverage', '')} | `{r.get('folder', '')}` |"
    )
(APP / "BATCH_STATUS.md").write_text("\n".join(lines), encoding="utf-8")
print(f"Updated BATCH_STATUS.md ({len(results)} jobs)")
