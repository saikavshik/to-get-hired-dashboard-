#!/usr/bin/env python3
"""Run no-submit application automation for selected dashboard job IDs."""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

BOT = Path(__file__).resolve().parent
ROOT = BOT.parent
sys.path.insert(0, str(BOT))

from runner import run_job_listings  # noqa: E402

REPORT = BOT / "no_submit_batch_report.json"


def main() -> None:
    parser = argparse.ArgumentParser(description="No-submit apply automation batch")
    parser.add_argument("--ids", required=True, help="Comma-separated dashboard job ids")
    parser.add_argument("--max-listings", type=int, default=1)
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--delay", type=float, default=2.0)
    args = parser.parse_args()

    ids = [int(x.strip()) for x in args.ids.split(",") if x.strip()]
    results: list[dict] = []
    for jid in ids:
        started = datetime.now(timezone.utc).isoformat()
        print(f"\n=== NO-SUBMIT APPLY JOB {jid} ===")
        try:
            run_job_listings(
                jid,
                headless=args.headless,
                confirm_submit=False,
                skip_pause=True,
                max_listings=args.max_listings,
                threshold=0,
                use_profile=False,
            )
            results.append({"job_id": jid, "status": "ran", "started_at": started})
        except Exception as exc:
            print(f"FAILED job {jid}: {exc}")
            results.append({"job_id": jid, "status": "failed", "started_at": started, "error": str(exc)})
        time.sleep(args.delay)

    payload = {
        "ran_at": datetime.now(timezone.utc).isoformat(),
        "mode": "no_submit",
        "ids": ids,
        "results": results,
    }
    REPORT.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nBatch report: {REPORT}")


if __name__ == "__main__":
    main()
