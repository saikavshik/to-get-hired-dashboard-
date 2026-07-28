from __future__ import annotations

import argparse
import base64
import json
from collections import Counter
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parent
BATCH = ROOT / "outreach_batch_immediate_2026-07-25"
DEFAULT_LOG = BATCH / "bounce_audit.jsonl"
SEND_LOG = BATCH / "send_results.jsonl"


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def write_jsonl(path: Path, records: list[dict]) -> None:
    path.write_text(
        "".join(json.dumps(item, ensure_ascii=False) + "\n" for item in records),
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--payload-base64", required=True)
    parser.add_argument("--log", type=Path, default=DEFAULT_LOG)
    args = parser.parse_args()
    incoming = json.loads(base64.b64decode(args.payload_base64).decode("utf-8"))

    bounce_log = args.log.resolve()
    bounce_log.parent.mkdir(parents=True, exist_ok=True)
    by_recipient = {
        item["recipient"].lower(): item for item in read_jsonl(bounce_log)
    }
    for item in incoming:
        by_recipient[item["recipient"].lower()] = item
    bounces = sorted(by_recipient.values(), key=lambda item: item["recipient"].lower())
    write_jsonl(bounce_log, bounces)

    sends = read_jsonl(SEND_LOG)
    bounce_by_recipient = {
        item["recipient"].lower(): item for item in bounces
    }
    for item in sends:
        bounce = bounce_by_recipient.get(item["to"].lower())
        if not bounce:
            continue
        item["delivery_status"] = "BOUNCED"
        item["bounce_message_id"] = bounce["bounce_message_id"]
        item["bounce_reason"] = bounce["reason"]
        if item["status"] == "SENT":
            item["status"] = "BOUNCED"
    write_jsonl(SEND_LOG, sends)

    counts = Counter(item["status"] for item in sends)
    progress = {
        "updated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "attempted": len(sends),
        "sent_unbounced": counts["SENT"],
        "bounced": counts["BOUNCED"],
        "failed": counts["FAILED"],
        "unknown": counts["UNKNOWN"],
        "status_counts": dict(counts),
        "last_index": max((item["index"] for item in sends), default=0),
        "send_log": str(SEND_LOG),
        "bounce_log": str(bounce_log),
        "total_unique_bounces": len(bounces),
    }
    (BATCH / "send_progress.json").write_text(
        json.dumps(progress, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(json.dumps(progress, ensure_ascii=False))


if __name__ == "__main__":
    main()
