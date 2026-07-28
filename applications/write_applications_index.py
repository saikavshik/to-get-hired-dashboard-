#!/usr/bin/env python3
"""Write APPLICATIONS_INDEX.md listing every application folder."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "applications" / "jobs_manifest.json"
PORTAL = ROOT / "applications" / "portal_jobs_manifest.json"
OUT = ROOT / "APPLICATIONS_INDEX.md"


def main() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    portal = json.loads(PORTAL.read_text(encoding="utf-8"))
    lines = [
        "# Application folders index",
        "",
        f"**{len(manifest)}** career-page folders + **{len(portal)}** portal folders "
        f"(**{len(manifest) + len(portal)}** total tailored CVs).",
        "",
        "Open this file if File Explorer shows fewer folders — OneDrive sometimes "
        "lags syncing large directories.",
        "",
        "## Company Careers page applications",
        "",
        "Path: `To Get Hired/Company Careers page applications/`",
        "",
    ]
    for j in sorted(manifest, key=lambda x: x["id"]):
        folder = Path(j["folder_path"])
        pdfs = list(folder.glob("VSaiKavshik_ATS_CV*.pdf"))
        cv = pdfs[0].name if pdfs else "(missing PDF)"
        lines.append(f"- **{j['id']:>2}** | {j['co']} | `{j['folder']}/` | `{cv}`")

    lines += [
        "",
        "## Job portal applications",
        "",
        "Path: `To Get Hired/Job portal applications/`",
        "",
    ]
    for j in sorted(portal, key=lambda x: x["id"]):
        folder = Path(j["folder_path"])
        pdfs = list(folder.glob("VSaiKavshik_ATS_CV*.pdf"))
        cv = pdfs[0].name if pdfs else "(missing PDF)"
        lines.append(f"- **{j['id']}** | {j['co']} | `{j['folder']}/` | `{cv}`")

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
