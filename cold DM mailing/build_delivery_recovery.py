from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parent
BATCH = ROOT / "outreach_batch_immediate_2026-07-25"
QUEUE_PATH = ROOT / "outreach_queue.json"
STATE_PATH = ROOT / "outreach_state.json"
MANIFEST_PATH = BATCH / "manifest.json"
SEND_LOG_PATH = BATCH / "send_results.jsonl"
BOUNCE_LOG_PATH = BATCH / "bounce_audit.jsonl"
RECOVERY_JSON = BATCH / "bounce_recovery_queue.json"
RECOVERY_CSV = BATCH / "bounce_recovery_queue.csv"
RECOVERY_MD = BATCH / "undelivered_and_alternative_recovery.md"
SUMMARY_PATH = BATCH / "delivery_recovery_summary.json"
OVERRIDES_PATH = ROOT / "authenticated_alternative_overrides.json"

AUTHORITY_RE = re.compile(
    r"hr business partner|hrbp|people partner|talent partner|"
    r"talent acquisition|technical recruiter|lead consulting recruiter|"
    r"\brecruiter\b|co[- ]?founder|chief (business|executive) officer|"
    r"general manager|hiring manager|executive.{0,20}human resources?|"
    r"hiring contact|"
    r"head.{0,20}(recruit|talent|human resources|hr|people)|"
    r"(chief|director|vice president|vp|avp|lead|manager).{0,35}"
    r"(human resources|talent|recruit|people)|chro|chief people officer",
    re.I,
)

NON_HIRING_LOCAL_RE = re.compile(
    r"^(qa|info|support|sales|hello|contact|admin|office)$",
    re.I,
)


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


def normalize(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (value or "").lower())


def main() -> None:
    queue = read_json(QUEUE_PATH, [])
    manifest = read_json(MANIFEST_PATH, [])
    sends = read_jsonl(SEND_LOG_PATH)
    bounces = read_jsonl(BOUNCE_LOG_PATH)
    overrides = read_json(OVERRIDES_PATH, [])
    bounced = {item["recipient"].lower(): item for item in bounces}
    send_by_email = {item["to"].lower(): item for item in sends}
    manifest_by_email = {item["to"].lower(): item for item in manifest}
    queue_by_email = {item["email"].lower(): item for item in queue}

    for row in queue:
        email = row["email"].lower()
        if email in bounced:
            row["outreach_status"] = "BOUNCED"
            row["bounce_reason"] = bounced[email]["reason"]
            row["bounce_message_id"] = bounced[email]["bounce_message_id"]
        elif email in send_by_email:
            status = send_by_email[email]["status"]
            if status == "SENT":
                row["outreach_status"] = "SENT"
                row["gmail_message_id"] = send_by_email[email]["message_id"]
            elif status == "FAILED" and "file uploads" in send_by_email[email].get(
                "error", ""
            ):
                row["outreach_status"] = "RETRY_AFTER_FILE_UPLOAD_THROTTLE"
    QUEUE_PATH.write_text(
        json.dumps(queue, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    state = read_json(STATE_PATH, {})
    for row in queue:
        email = row["email"].lower()
        current = state.get(email, {})
        state[email] = {
            **current,
            "outreach_status": row["outreach_status"],
            "follow_up_date": row.get("follow_up_date", ""),
            "gmail_message_id": row.get("gmail_message_id", ""),
        }
        if email in bounced:
            state[email].update(
                {
                    "bounce_date": bounced[email]["bounce_time"],
                    "bounce_message_id": bounced[email]["bounce_message_id"],
                    "bounce_reason": bounced[email]["reason"],
                    "follow_up_date": "",
                }
            )
    STATE_PATH.write_text(
        json.dumps(state, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    company_contacts: dict[str, list[dict]] = defaultdict(list)
    for row in queue:
        company_contacts[normalize(row.get("company", ""))].append(row)

    recovery = []
    for email, bounce in sorted(bounced.items()):
        source = manifest_by_email.get(email) or queue_by_email.get(email) or {}
        company = source.get("company", "")
        company_key = normalize(company)
        alternatives = []
        for candidate in company_contacts.get(company_key, []):
            candidate_email = candidate["email"].lower()
            candidate_local = candidate_email.split("@", 1)[0]
            if (
                candidate_email == email
                or candidate_email in bounced
                or NON_HIRING_LOCAL_RE.fullmatch(candidate_local)
                or not AUTHORITY_RE.search(candidate.get("title", ""))
            ):
                continue
            sent_result = send_by_email.get(candidate_email, {})
            evidence = ""
            if sent_result.get("status") == "SENT":
                evidence = "GMAIL_ACCEPTED_NO_BOUNCE"
            manifest_result = manifest_by_email.get(candidate_email, {})
            if manifest_result.get("person_company_verified"):
                evidence = "PUBLIC_PERSON_COMPANY"
            if not evidence:
                continue
            alternatives.append(
                {
                    "name": candidate.get("name", ""),
                    "title": candidate.get("title", ""),
                    "email": candidate_email,
                    "company": candidate.get("company", company),
                    "authenticity_evidence": evidence,
                    "source": candidate.get("source", ""),
                }
            )
        for override in overrides:
            applies_to_email = (
                override.get("failed_email", "").lower() == email
            )
            applies_to_company = (
                override.get("apply_to_company_failures") is True
                and normalize(override.get("failed_company", ""))
                == normalize(company)
            )
            if not (applies_to_email or applies_to_company):
                continue
            candidate_email = override.get("email", "").lower()
            if (
                not candidate_email
                or candidate_email == email
                or candidate_email in bounced
                or not AUTHORITY_RE.search(override.get("title", ""))
                or not override.get("domain_mx_verified")
                or not override.get("source")
            ):
                continue
            alternatives.append(
                {
                    "name": override.get("name", ""),
                    "title": override.get("title", ""),
                    "email": candidate_email,
                    "company": override.get("company", company),
                    "authenticity_evidence": override.get(
                        "authenticity_evidence",
                        "PUBLIC_HIRING_POST_WITH_EMAIL",
                    ),
                    "source": override.get("source", ""),
                    "secondary_source": override.get("secondary_source", ""),
                    "evidence_checked_at": override.get(
                        "evidence_checked_at", ""
                    ),
                    "domain_mx_verified": True,
                    "mailbox_status": override.get("mailbox_status", ""),
                }
            )
        alternatives = list(
            {item["email"]: item for item in alternatives}.values()
        )
        alternatives = alternatives[:5]
        recovery.append(
            {
                "failed_email": email,
                "failed_name": source.get("name", ""),
                "failed_title": source.get("title", ""),
                "company": company,
                "bounce_message_id": bounce["bounce_message_id"],
                "bounce_reason": bounce["reason"],
                "alternatives_required": 5,
                "authenticated_alternatives": alternatives,
                "authenticated_count": len(alternatives),
                "remaining_gap": 5 - len(alternatives),
                "status": "READY" if len(alternatives) >= 5 else "RESEARCH_REQUIRED",
                "research_queries": [
                    f'site:linkedin.com/in "{company}" ("Talent Acquisition" OR Recruiter OR "HR Business Partner")',
                    f'"{company}" recruiter email hiring',
                    f'site:{email.split("@")[-1]} (recruiter OR "talent acquisition" OR careers)',
                ],
            }
        )

    RECOVERY_JSON.write_text(
        json.dumps(recovery, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    with RECOVERY_CSV.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "failed_email",
                "company",
                "failed_title",
                "bounce_reason",
                "authenticated_count",
                "remaining_gap",
                "status",
            ]
        )
        for item in recovery:
            writer.writerow(
                [
                    item["failed_email"],
                    item["company"],
                    item["failed_title"],
                    item["bounce_reason"],
                    item["authenticated_count"],
                    item["remaining_gap"],
                    item["status"],
                ]
            )

    lines = [
        "# Undelivered Emails and Alternative-Hiring Recovery",
        "",
        f"Generated: {datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"Unique hard-bounce recipients: {len(recovery)}",
        "Rule: a replacement is shortlisted only with public person-company evidence or a Gmail-accepted, no-bounce result.",
        "",
    ]
    for item in recovery:
        lines.extend(
            [
                f"## {item['company'] or 'Unknown company'}",
                "",
                f"- Failed: `{item['failed_email']}` ({item['failed_title'] or 'title unavailable'})",
                f"- Reason: {item['bounce_reason']}",
                f"- Authenticated alternatives: {item['authenticated_count']}/5",
                f"- Status: {item['status']}",
            ]
        )
        for alt in item["authenticated_alternatives"]:
            lines.append(
                f"  - `{alt['email']}` — {alt['name']}, {alt['title']} "
                f"({alt['authenticity_evidence']})"
            )
        lines.append("")
    RECOVERY_MD.write_text("\n".join(lines), encoding="utf-8")

    authenticated_total = sum(
        item["authenticated_count"] for item in recovery
    )
    gaps = sum(item["remaining_gap"] for item in recovery)
    summary = {
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "unique_bounces": len(recovery),
        "companies_affected": len(
            {normalize(item["company"]) for item in recovery if item["company"]}
        ),
        "authenticated_alternatives_shortlisted": authenticated_total,
        "alternatives_required_total": len(recovery) * 5,
        "remaining_authentication_gap": gaps,
        "recovery_status_counts": dict(
            Counter(item["status"] for item in recovery)
        ),
        "recovery_json": str(RECOVERY_JSON),
        "recovery_csv": str(RECOVERY_CSV),
        "recovery_report": str(RECOVERY_MD),
    }
    SUMMARY_PATH.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
