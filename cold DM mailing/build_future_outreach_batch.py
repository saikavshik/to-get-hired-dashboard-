from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import re
from pathlib import Path

from build_outreach_batch import body_for, clean, subject_for
from prepare_future_outreach_batch import verify_mx


ROOT = Path(__file__).resolve().parent
DEFAULT_RESEARCH_PATH = ROOT / "future_batch_research.json"
DEFAULT_OUTPUT_DIR = ROOT / "outreach_batch_2026-07-31"
CV_PATH = ROOT.parent / "Printable Latest VSaiKavshik_ATS_Polished_CV.pdf"
BRAND_OVERRIDES_PATH = ROOT / "brand_overrides.json"
FACT_OVERRIDES_PATH = ROOT / "fact_overrides.json"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--research", type=Path, default=DEFAULT_RESEARCH_PATH)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--scheduled-not-before", default="2026-07-31T09:30:00+05:30")
    parser.add_argument("--expected-count", type=int, default=50)
    parser.add_argument("--status", default="READY_FOR_NEXT_WEEK")
    parser.add_argument("--allow-duplicate-companies", action="store_true")
    args = parser.parse_args()
    research_path = args.research.resolve()
    output_dir = args.output_dir.resolve()
    manifest_path = output_dir / "manifest.json"

    research = json.loads(research_path.read_text(encoding="utf-8"))
    brand_overrides = (
        json.loads(BRAND_OVERRIDES_PATH.read_text(encoding="utf-8"))
        if BRAND_OVERRIDES_PATH.exists()
        else {}
    )
    fact_overrides = (
        json.loads(FACT_OVERRIDES_PATH.read_text(encoding="utf-8"))
        if FACT_OVERRIDES_PATH.exists()
        else {}
    )
    for item in research:
        override = brand_overrides.get(item["email"].lower())
        if override:
            item["legacy_company"] = item["company"]
            item["company"] = override["current_company"]
            item["brand_override_reason"] = override["reason"]
        fact_override = fact_overrides.get(item["email"].lower())
        if fact_override:
            item["company_fact"] = fact_override["company_fact"]
            item["research_url"] = fact_override["source"]
            item["fact_override_reason"] = fact_override["reason"]
    if len(research) < args.expected_count:
        raise RuntimeError(
            f"Expected at least {args.expected_count} researched contacts, found {len(research)}"
        )
    research = research[: args.expected_count]
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest = []
    companies = set()
    recipients = set()
    body_hashes = set()
    salutation_keys = Counter(
        (
            re.sub(r"[^a-z0-9]+", "", clean(item["company"]).lower()),
            clean(item["name"]).split()[0].lower(),
        )
        for item in research
        if clean(item.get("name", ""))
    )
    for index, item in enumerate(research):
        company_key = re.sub(r"[^a-z0-9]+", "", clean(item["company"]).lower())
        recipient = item["email"].lower()
        if company_key in companies and not args.allow_duplicate_companies:
            raise RuntimeError(f"Duplicate company in batch: {item['company']}")
        if recipient in recipients:
            raise RuntimeError(f"Duplicate recipient in batch: {recipient}")
        if item.get("domain_redirected"):
            raise RuntimeError(f"Redirected domain in accepted batch: {item['company']}")
        email_domain = recipient.split("@", 1)[-1]
        mx_verified = item.get("mx_verified", False)
        mx_exchange = item.get("mx_exchange", "")
        if not mx_verified:
            mx_verified, mx_exchange = verify_mx(email_domain)
        if not mx_verified:
            raise RuntimeError(f"No MX record for recipient domain: {recipient}")

        salutation_key = (company_key, clean(item["name"]).split()[0].lower())
        body_item = dict(item)
        if salutation_keys[salutation_key] > 1:
            body_item["salutation_name"] = clean(item["name"])
        body = body_for(body_item, index)
        subject = subject_for(item, index)
        if subject.lower() in {entry["subject"].lower() for entry in manifest}:
            contact_name = clean(item["name"])
            subject = f"{contact_name}, exploring growth at {clean(item['company'])}"
            subject = " ".join(subject.split()[:8])
        word_count = len(body.split())
        subject_words = len(subject.split())
        body_hash = hashlib.sha256(body.encode("utf-8")).hexdigest()
        if word_count > 150:
            raise RuntimeError(f"Body exceeds 150 words for {item['company']}: {word_count}")
        if not 5 <= subject_words <= 8:
            raise RuntimeError(f"Subject is not 5-8 words for {item['company']}: {subject}")
        if body_hash in body_hashes:
            raise RuntimeError(f"Duplicate body for {item['company']}")

        filename = f"{index + 1:04d}_{re.sub(r'[^A-Za-z0-9]+', '_', item['company']).strip('_')}.txt"
        body_path = output_dir / filename
        body_path.write_text(body, encoding="utf-8")
        manifest.append(
            {
                "status": args.status,
                "scheduled_not_before": args.scheduled_not_before,
                "to": recipient,
                "name": item["name"],
                "title": item.get("title", ""),
                "company": item["company"],
                "subject": subject,
                "body_file": str(body_path.resolve()),
                "attachment_files": [str(CV_PATH.resolve())],
                "word_count": word_count,
                "subject_word_count": subject_words,
                "research_url": item["research_url"],
                "company_fact": item["company_fact"],
                "mx_verified": True,
                "mx_exchange": mx_exchange,
                "person_company_verified": item.get("person_company_verified", False),
                "person_company_source": item.get("person_company_source", ""),
                "person_company_evidence": item.get("person_company_evidence", ""),
                "contact_source_verified": item.get("contact_source_verified", False),
                "identity_evidence_level": item.get("identity_evidence_level", ""),
                "body_sha256": body_hash,
            }
        )
        companies.add(company_key)
        recipients.add(recipient)
        body_hashes.add(body_hash)

    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        json.dumps(
            {
                "messages": len(manifest),
                "unique_companies": len(companies),
                "unique_recipients": len(recipients),
                "unique_bodies": len(body_hashes),
                "min_words": min(item["word_count"] for item in manifest),
                "max_words": max(item["word_count"] for item in manifest),
                "cv_exists": CV_PATH.exists(),
                "manifest": str(manifest_path),
            },
            indent=2,
        )
    )
    for item in manifest:
        print(
            f"{item['company']} | {item['to']} | {item['subject']} | "
            f"{item['word_count']} words | CV={item['attachment_files'][0]}"
        )


if __name__ == "__main__":
    main()
