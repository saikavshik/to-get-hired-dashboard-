from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DEFAULT_BATCH_DIR = ROOT / "outreach_batch_2026-07-31"
QUEUE_PATH = ROOT / "outreach_queue.json"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def normalize(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", value.lower())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch-dir", type=Path, default=DEFAULT_BATCH_DIR)
    parser.add_argument("--expected-status", default="")
    parser.add_argument("--require-person-company-evidence", action="store_true")
    parser.add_argument("--allow-duplicate-companies", action="store_true")
    parser.add_argument("--allow-previously-sent-companies", action="store_true")
    args = parser.parse_args()
    batch_dir = args.batch_dir.resolve()
    manifest_path = batch_dir / "manifest.json"
    report_path = batch_dir / "qa_report.json"

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    queue = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
    sent_emails = {item["email"].lower() for item in queue if item["outreach_status"] == "SENT"}
    sent_companies = {normalize(item["company"]) for item in queue if item["outreach_status"] == "SENT"}
    issues = []
    body_hashes = set()
    subjects = set()
    recipients = set()
    companies = set()
    for index, item in enumerate(manifest, start=1):
        body_path = Path(item["body_file"])
        body = body_path.read_text(encoding="utf-8") if body_path.exists() else ""
        body_hash = hashlib.sha256(body.encode("utf-8")).hexdigest()
        company_key = normalize(item["company"])
        checks = {
            "email_valid": bool(EMAIL_RE.match(item["to"])),
            "not_previously_sent_email": item["to"].lower() not in sent_emails,
            "not_previously_sent_company": args.allow_previously_sent_companies
            or company_key not in sent_companies,
            "unique_recipient": item["to"].lower() not in recipients,
            "unique_company": args.allow_duplicate_companies
            or company_key not in companies,
            "unique_subject": item["subject"].lower() not in subjects,
            "unique_body": body_hash not in body_hashes,
            "body_hash_matches": body_hash == item["body_sha256"],
            "body_file_exists": body_path.exists(),
            "company_named_in_body": item["company"].rstrip(",").lower() in body.lower(),
            "contact_greeted": body.lower().startswith(f"hi {item['name'].split()[0].lower()}"),
            "under_150_words": len(body.split()) <= 150,
            "subject_5_to_8_words": 5 <= len(item["subject"].split()) <= 8,
            "no_placeholders": not re.search(r"\[[^\]]+\]", body),
            "no_mojibake": not any(marker in body for marker in ("Ã", "â", "Â", "�")),
            "https_research_source": item["research_url"].startswith("https://"),
            "mx_verified": item.get("mx_verified") is True and bool(item.get("mx_exchange")),
            "person_company_verified": not args.require_person_company_evidence
            or (
                (
                    item.get("person_company_verified") is True
                    and item.get("person_company_source", "").startswith("https://")
                )
                or (
                    item.get("contact_source_verified") is True
                    and item.get("identity_evidence_level")
                    == "SOURCE_LIST_PLUS_LIVE_CORPORATE_DOMAIN_MX"
                )
            )
            and bool(item.get("person_company_evidence")),
            "cv_exists": all(Path(path).exists() for path in item["attachment_files"]),
            "scheduled_time_present": bool(item.get("scheduled_not_before")),
            "expected_status": not args.expected_status
            or item.get("status") == args.expected_status,
        }
        failed = [name for name, passed in checks.items() if not passed]
        if failed:
            issues.append({"row": index, "company": item["company"], "failed_checks": failed})
        recipients.add(item["to"].lower())
        companies.add(company_key)
        subjects.add(item["subject"].lower())
        body_hashes.add(body_hash)

    cv_path = Path(manifest[0]["attachment_files"][0])
    report = {
        "status": "PASS" if not issues else "FAIL",
        "messages_checked": len(manifest),
        "unique_recipients": len(recipients),
        "unique_companies": len(companies),
        "unique_subjects": len(subjects),
        "unique_bodies": len(body_hashes),
        "cv_path": str(cv_path),
        "cv_sha256": hashlib.sha256(cv_path.read_bytes()).hexdigest() if cv_path.exists() else "",
        "issues": issues,
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    if issues:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
