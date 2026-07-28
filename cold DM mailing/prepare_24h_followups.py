from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent
BATCH = ROOT / "outreach_batch_immediate_2026-07-25"
SEND_LOG = BATCH / "send_results.jsonl"
MANIFEST = BATCH / "manifest.json"
BOUNCE_LOG = BATCH / "bounce_audit.jsonl"
DELIVERY_DELAY_LOG = BATCH / "delivery_delay_audit.jsonl"
REPLY_SUPPRESSIONS = BATCH / "reply_suppressions.json"
FOLLOWUP_STATE = BATCH / "followup_state.json"
OUTPUT = BATCH / "followup_24h_queue.json"
BODY_DIR = BATCH / "followup_bodies"
CV = ROOT.parent / "Printable Latest VSaiKavshik_ATS_Polished_CV.pdf"
DASHBOARD_OPS = ROOT / "Claude Cold email strategy" / "public" / "delivery_ops.json"


def read_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def read_jsonl(path: Path) -> list[dict]:
    try:
        return [
            json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
    except FileNotFoundError:
        return []


def parse_time(value: str) -> datetime:
    value = value.replace("Z", "+00:00")
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def followup_body(item: dict) -> str:
    first = item["name"].split()[0]
    company = item["company"].rstrip(",")
    fact = item["company_fact"].strip().rstrip(".")
    return (
        f"Hi {first},\n\n"
        f"I kept thinking about {company}'s work: {fact}.\n\n"
        "The reason I’m following up is specific: I’ve already used paid acquisition, "
        "CRM automation, and LLM-assisted workflows to cut CPL by 54% and help influence "
        "₹2.75Cr+ in pipeline in 14 days. I see a practical way to apply that operating "
        f"style inside {company}, not as a generic marketing layer.\n\n"
        "If this is relevant to a role you are hiring for, would a 10-minute conversation "
        "this week be worth testing?\n\n"
        "Best,\nV. Sai Kavshik\n+91 78928 48358\nlinkedin.com/in/v-s-kavshik"
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--as-of", default="")
    args = parser.parse_args()
    now = parse_time(args.as_of) if args.as_of else datetime.now().astimezone()
    cutoff = now - timedelta(hours=24)

    sends = read_jsonl(SEND_LOG)
    bounced_emails = {
        item["recipient"].lower()
        for item in read_jsonl(BOUNCE_LOG)
    }
    delayed_emails = {
        item["recipient"].lower()
        for item in read_jsonl(DELIVERY_DELAY_LOG)
        if item.get("classification") == "DELIVERY_DELAY_PENDING"
    }
    manifest = read_json(MANIFEST, [])
    manifest_by_email = {item["to"].lower(): item for item in manifest}
    suppressions = {}
    for item in read_json(REPLY_SUPPRESSIONS, []):
        permanent = item.get("permanent", False)
        suppress_until = item.get("suppress_until", "")
        time_bound_active = bool(
            suppress_until and parse_time(suppress_until) > now
        )
        if permanent or time_bound_active or not suppress_until:
            suppressions[item["email"].lower()] = item
    followup_state = {
        item["email"].lower(): item
        for item in read_json(FOLLOWUP_STATE, [])
    }
    BODY_DIR.mkdir(parents=True, exist_ok=True)
    output = []
    status_counts: dict[str, int] = {}
    for send in sends:
        email = send["to"].lower()
        status = send["status"]
        reason = ""
        if status == "BOUNCED" or email in bounced_emails:
            eligibility = "SUPPRESSED_BOUNCE"
            if email in bounced_emails:
                reason = "Recipient appears in authoritative bounce audit."
        elif email in delayed_emails:
            eligibility = "SUPPRESSED_DELIVERY_DELAY"
            reason = "Gmail is still retrying delivery; wait for the authoritative final status."
        elif status != "SENT":
            eligibility = "SUPPRESSED_NOT_SENT"
        elif send.get("duplicate_sent_count", 0):
            eligibility = "SUPPRESSED_DUPLICATE_SEND"
        elif email in suppressions:
            eligibility = "SUPPRESSED_REPLY"
            reason = suppressions[email].get("reason", "reply detected")
        elif followup_state.get(email, {}).get("status") == "FOLLOWUP_SENT":
            eligibility = "SUPPRESSED_FOLLOWUP_ALREADY_SENT"
        elif parse_time(send["attempted_at"]) > cutoff:
            eligibility = "WAITING_24H"
        else:
            eligibility = "ELIGIBLE"
        status_counts[eligibility] = status_counts.get(eligibility, 0) + 1
        record = {
            "email": email,
            "company": send.get("company", ""),
            "original_message_id": send.get("message_id", ""),
            "eligibility": eligibility,
            "reason": reason,
            "eligible_after": (
                parse_time(send["attempted_at"]) + timedelta(hours=24)
            ).isoformat(),
        }
        if eligibility == "ELIGIBLE":
            item = manifest_by_email[email]
            body = followup_body(item)
            body_path = BODY_DIR / f"{send['index']:04d}_{email.replace('@', '_at_')}.txt"
            body_path.write_text(body, encoding="utf-8")
            record.update(
                {
                    "name": item["name"],
                    "title": item["title"],
                    "reply_message_id": send["message_id"],
                    "subject": f"One practical growth idea for {item['company']}",
                    "body_file": str(body_path.resolve()),
                    "attachment_files": [str(CV.resolve())],
                    "body_sha256": hashlib.sha256(
                        body.encode("utf-8")
                    ).hexdigest(),
                    "word_count": len(body.split()),
                    "hook_basis": item["company_fact"],
                }
            )
        output.append(record)

    OUTPUT.write_text(
        json.dumps(output, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    summary = {
        "generated_at": now.isoformat(),
        "minimum_wait_hours": 24,
        "status_counts": status_counts,
        "eligible": status_counts.get("ELIGIBLE", 0),
        "queue": str(OUTPUT),
        "rule": "Original Gmail send + no hard bounce or pending delivery delay + no human reply + 24 hours elapsed + no prior follow-up + no duplicate-send incident.",
        "copy_rule": "Company-specific factual hook and measurable operating proof; no deceptive urgency or invented claims.",
    }
    (BATCH / "followup_24h_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    recovery = read_json(BATCH / "delivery_recovery_summary.json", {})
    delivered_no_bounce = sum(
        status_counts.get(key, 0)
        for key in (
            "WAITING_24H",
            "SUPPRESSED_REPLY",
            "SUPPRESSED_DUPLICATE_SEND",
            "SUPPRESSED_FOLLOWUP_ALREADY_SENT",
            "ELIGIBLE",
        )
    )
    dashboard_ops = {
        "generated_at": now.isoformat(),
        "immediate": {
            "attempted": len(sends),
            "delivered_no_bounce": delivered_no_bounce,
            "bounced": status_counts.get("SUPPRESSED_BOUNCE", 0),
            "delivery_delayed": status_counts.get("SUPPRESSED_DELIVERY_DELAY", 0),
            "not_sent": status_counts.get("SUPPRESSED_NOT_SENT", 0),
        },
        "recovery": recovery,
        "followup24h": summary,
        "safety": {
            "attachment_required": str(CV.resolve()),
            "reply_suppression": True,
            "bounce_suppression": True,
            "delivery_delay_suppression": True,
            "duplicate_suppression": True,
            "truthful_hook_required": True,
        },
    }
    DASHBOARD_OPS.parent.mkdir(parents=True, exist_ok=True)
    DASHBOARD_OPS.write_text(
        json.dumps(dashboard_ops, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
