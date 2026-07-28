from __future__ import annotations

import argparse
import base64
import json
from collections import Counter
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DEFAULT_LOG = ROOT / "outreach_batch_immediate_2026-07-25" / "send_results.jsonl"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--payload-base64", required=True)
    parser.add_argument("--log", type=Path, default=DEFAULT_LOG)
    args = parser.parse_args()

    records = json.loads(base64.b64decode(args.payload_base64).decode("utf-8"))
    log_path = args.log.resolve()
    log_path.parent.mkdir(parents=True, exist_ok=True)
    existing = []
    if log_path.exists():
        existing = [
            json.loads(line)
            for line in log_path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
    by_recipient = {item["to"].lower(): item for item in existing}
    order = [item["to"].lower() for item in existing]
    for record in records:
        key = record["to"].lower()
        if key not in by_recipient:
            order.append(key)
        by_recipient[key] = record
    all_records = [by_recipient[key] for key in order]
    log_path.write_text(
        "".join(
            json.dumps(record, ensure_ascii=False) + "\n"
            for record in all_records
        ),
        encoding="utf-8",
    )
    counts = Counter(item["status"] for item in all_records)
    progress = {
        "updated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "attempted": len(all_records),
        "sent": counts["SENT"],
        "failed": counts["FAILED"],
        "status_counts": dict(counts),
        "last_index": max((item["index"] for item in all_records), default=0),
        "log": str(log_path),
    }
    progress_path = log_path.with_name("send_progress.json")
    progress_path.write_text(
        json.dumps(progress, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(json.dumps(progress, ensure_ascii=False))


if __name__ == "__main__":
    main()
