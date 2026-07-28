from __future__ import annotations

import csv
import json
import re
import shutil
from dataclasses import dataclass, asdict
from pathlib import Path

import pdfplumber
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parent
PDF_PATH = ROOT / "HR_Contact_List.pdf"
BACKUP_PATH = ROOT / "HR_Contact_List.pre_enrichment_backup.pdf"
CSV_PATH = ROOT / "HR_Contact_List.enriched.csv"
QUEUE_PATH = ROOT / "outreach_queue.json"
STATE_PATH = ROOT / "outreach_state.json"
BATCH_RESULTS_PATH = ROOT / "sent_batch_results_2026-07-25.json"
BOUNCE_RESULTS_PATH = ROOT / "bounce_results_2026-07-25.json"
SKIPPED_CONTACTS_PATH = ROOT / "skipped_contacts.json"
DASHBOARD_DATA_PATH = ROOT / "Claude Cold email strategy" / "public" / "contacts.json"
MAILBOX_AUDIT_PATH = ROOT / "mailbox_audit_2026-07-25.json"
DASHBOARD_AUDIT_PATH = ROOT / "Claude Cold email strategy" / "public" / "mailbox_audit.json"
DASHBOARD_FUTURE_PATH = ROOT / "Claude Cold email strategy" / "public" / "future_batch_manifest.json"
TMP_PDF_PATH = ROOT / "HR_Contact_List.updated.tmp.pdf"
AUTHENTICATED_ALTERNATIVES_PATH = ROOT / "authenticated_alternative_overrides.json"
REPLY_ROUTING_PATH = (
    ROOT
    / "outreach_batch_immediate_2026-07-25"
    / "reply_routing_queue.json"
)


def research_paths() -> list[Path]:
    paths = [ROOT / "next_batch_research.json"]
    paths.extend(sorted(ROOT.glob("outreach_batch_*/research.json")))
    legacy_future = ROOT / "future_batch_research.json"
    if legacy_future.exists():
        paths.append(legacy_future)
    return paths


def future_manifest_paths() -> list[Path]:
    return sorted(ROOT.glob("outreach_batch_*/manifest.json"))


ENRICHED_CONTACTS = [
    {
        "name": "Careers Team",
        "email": "career@akoi.in",
        "title": "Careers",
        "company": "AKOI Marketing Hub",
        "source": "https://www.akoi.in/",
        "fact": "AKOI runs commerce, performance, SEO, social, creative, and technology work from Bengaluru.",
        "match_reason": "Direct match for performance marketing, GTM, funnel optimization, and agency-side client growth.",
    },
    {
        "name": "People Team",
        "email": "people@sandlogic.com",
        "title": "People / Careers",
        "company": "SandLogic",
        "source": "https://www.sandlogic.com/career/",
        "fact": "SandLogic builds machine-learning, hyperautomation, deep-learning, and NLP solutions from Bengaluru.",
        "match_reason": "Strong overlap with AI workflow design, automation strategy, GTM, and client implementation.",
    },
    {
        "name": "Careers Team",
        "email": "careers@birbal.ai",
        "title": "Careers",
        "company": "Birbal AI",
        "source": "https://birbal.ai/",
        "fact": "Birbal AI develops applied machine-learning products for video and audio data.",
        "match_reason": "AI product-growth fit with hands-on GTM, LLM workflow, and early-stage operating experience.",
    },
    {
        "name": "Talent Team",
        "email": "talent@deepq-ai.com",
        "title": "Talent / Careers",
        "company": "DeepQ AI",
        "source": "https://www.deepq-ai.com/company/",
        "fact": "DeepQ AI delivers agentic AI strategy, solutions, and deployment from Whitefield, Bengaluru.",
        "match_reason": "Excellent match for agentic systems, GTM strategy, AI implementation, and measurable client outcomes.",
    },
    {
        "name": "HR Team",
        "email": "hr@twite.ai",
        "title": "HR / Careers",
        "company": "Twite AI",
        "source": "https://twite.ai/contact-us/",
        "fact": "Twite AI publicly lists a Bengaluru careers and internship channel.",
        "match_reason": "Local AI-company fit for growth, automation, product positioning, and early-career ownership.",
    },
    {
        "name": "Careers Team",
        "email": "iapfsai@iapfsai.com",
        "title": "Careers",
        "company": "IAPFSAI Technologies",
        "source": "https://www.iapfsai.com/careers",
        "fact": "IAPFSAI builds SaaS and AI automation systems and lists Bengaluru marketing openings.",
        "match_reason": "Direct match for AI automation, SaaS GTM, social and performance marketing, and hands-on growth.",
    },
    {
        "name": "Careers Team",
        "email": "contactus@dhishaai.com",
        "title": "Careers",
        "company": "DhishaAI",
        "source": "https://dhishaai.com/careers/",
        "fact": "DhishaAI works across AI solutions, machine learning, training, and generative-AI consulting in Bengaluru.",
        "match_reason": "Relevant to AI consulting, growth systems, client communication, and LLM-assisted workflows.",
    },
    {
        "name": "Founder / Hiring Team",
        "email": "ceo@farmvaidya.ai",
        "title": "Hiring Contact",
        "company": "Farm Vaidya",
        "source": "https://www.farmvaidya.ai/careers",
        "fact": "Farm Vaidya builds generative-AI, voice, and local-language products for Indian agriculture.",
        "match_reason": "Early-stage GTM and product-growth fit, especially customer discovery, funnel building, and AI positioning.",
    },
    {
        "name": "Careers Team",
        "email": "info@langoor.com",
        "title": "Careers / HR Enquiries",
        "company": "Langoor",
        "source": "https://careers.langoor.com/",
        "fact": "Langoor lists Bengaluru openings across digital marketing and agentic-solutions sales.",
        "match_reason": "Direct overlap with digital acquisition, GTM, sales enablement, and agentic AI solutions.",
    },
]


HIGH_MATCH_TERMS = {
    "ai": 12,
    "analytics": 10,
    "marketing": 12,
    "growth": 12,
    "crm": 10,
    "automation": 11,
    "saas": 9,
    "cloud": 6,
    "data": 5,
    "digital": 8,
    "product": 7,
    "martech": 12,
    "adtech": 12,
    "commerce": 7,
}


@dataclass
class Contact:
    sno: int
    name: str
    email: str
    title: str
    company: str
    source: str = "Original HR contact list"
    fact: str = ""
    match_reason: str = ""
    match_score: int = 0
    outreach_status: str = "QUEUED"
    follow_up_date: str = ""
    gmail_message_id: str = ""


def clean(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def chars_to_text(chars: list[dict]) -> str:
    chars = sorted(chars, key=lambda char: char["x0"])
    output: list[str] = []
    previous_x1: float | None = None
    for char in chars:
        if previous_x1 is not None and char["x0"] - previous_x1 > 0.8:
            output.append(" ")
        output.append(char["text"])
        previous_x1 = char["x1"]
    return clean("".join(output))


def extract_original_contacts() -> list[Contact]:
    contacts: list[Contact] = []
    source_pdf = BACKUP_PATH if BACKUP_PATH.exists() else PDF_PATH
    with pdfplumber.open(source_pdf) as pdf:
        for page in pdf.pages:
            rows: dict[float, list[dict]] = {}
            for char in page.chars:
                if 55 <= char["top"] <= 755:
                    rows.setdefault(round(char["top"], 2), []).append(char)
            for row_chars in rows.values():
                first_cell = chars_to_text([char for char in row_chars if char["x0"] < 172.8])
                email = chars_to_text([char for char in row_chars if 172.8 <= char["x0"] < 298.4]).lower()
                title = chars_to_text([char for char in row_chars if 298.4 <= char["x0"] < 444.8])
                company = chars_to_text([char for char in row_chars if char["x0"] >= 444.8])
                match = re.match(r"^(\d+)\s*(.*)$", first_cell)
                if "@" not in email or not match:
                    continue
                contacts.append(
                    Contact(
                        sno=int(match.group(1)),
                        name=clean(match.group(2)),
                        email=email,
                        title=title,
                        company=company,
                    )
                )
    contacts.sort(key=lambda item: item.sno)
    return contacts


def score_contact(contact: Contact) -> int:
    haystack = f"{contact.company} {contact.title} {contact.email}".lower()
    score = 22
    for term, weight in HIGH_MATCH_TERMS.items():
        if term in haystack:
            score += weight
    if any(token in contact.title.lower() for token in ("talent", "recruit", "people", "human resources", "hr")):
        score += 8
    if contact.source.startswith("http"):
        score += 50
    return min(score, 99)


def enrich(contacts: list[Contact]) -> list[Contact]:
    seen = {contact.email.lower() for contact in contacts}
    next_sno = max(contact.sno for contact in contacts) + 1
    authenticated_items = []
    if AUTHENTICATED_ALTERNATIVES_PATH.exists():
        authenticated_items.extend(
            {
                "name": item["name"],
                "email": item["email"],
                "title": item["title"],
                "company": item["company"],
                "source": item["source"],
                "fact": item["authenticity_evidence"],
                "match_reason": (
                    "Authenticated same-company hiring replacement with "
                    "public person-email evidence and live domain MX."
                ),
            }
            for item in json.loads(
                AUTHENTICATED_ALTERNATIVES_PATH.read_text(encoding="utf-8")
            )
            if item.get("domain_mx_verified")
        )
    if REPLY_ROUTING_PATH.exists():
        authenticated_items.extend(
            {
                "name": item["replacement_name"],
                "email": item["replacement_email"],
                "title": item["replacement_title"],
                "company": item["replacement_company"],
                "source": item["replacement_source"],
                "fact": item["evidence_type"],
                "match_reason": (
                    "Direct recruiter referral from the original recipient; "
                    "current company role and live domain MX verified."
                ),
            }
            for item in json.loads(
                REPLY_ROUTING_PATH.read_text(encoding="utf-8")
            )
            if item.get("mx_verified")
        )
    for item in authenticated_items:
        email = item["email"].lower()
        if email in seen:
            continue
        contacts.append(
            Contact(
                sno=next_sno,
                name=item["name"],
                email=email,
                title=item["title"],
                company=item["company"],
                source=item["source"],
                fact=item["fact"],
                match_reason=item["match_reason"],
            )
        )
        seen.add(email)
        next_sno += 1
    for item in ENRICHED_CONTACTS:
        local_part = item["email"].split("@", 1)[0].lower()
        if (
            "team" in item["name"].lower()
            or local_part
            in {
                "admin",
                "career",
                "careers",
                "contact",
                "contactus",
                "hello",
                "hr",
                "info",
                "jobs",
                "people",
                "recruiting",
                "recruitment",
                "support",
                "talent",
                "team",
            }
        ):
            continue
        if item["email"].lower() in seen:
            continue
        contacts.append(
            Contact(
                sno=next_sno,
                name=item["name"],
                email=item["email"].lower(),
                title=item["title"],
                company=item["company"],
                source=item["source"],
                fact=item["fact"],
                match_reason=item["match_reason"],
            )
        )
        seen.add(item["email"].lower())
        next_sno += 1
    research = {}
    for research_path in research_paths():
        if research_path.exists():
            research.update(
                {
                    item["email"].lower(): item
                    for item in json.loads(research_path.read_text(encoding="utf-8"))
                }
            )
    if research:
        for contact in contacts:
            item = research.get(contact.email.lower())
            if not item:
                continue
            contact.source = item.get("research_url", contact.source)
            contact.fact = item.get("company_fact", contact.fact)
            contact.match_reason = (
                f"Official homepage verified; strong fit for AI GTM, product growth, automation, "
                f"customer acquisition, or CRM execution at {contact.company.rstrip(',')}."
            )
    for contact in contacts:
        contact.match_score = score_contact(contact)
        if not contact.match_reason:
            contact.match_reason = (
                "Relevant technology employer; validate the current team, opening, and recipient before outreach."
            )
    if STATE_PATH.exists():
        state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        for contact in contacts:
            saved = state.get(contact.email.lower(), {})
            contact.outreach_status = saved.get("outreach_status", contact.outreach_status)
            contact.follow_up_date = saved.get("follow_up_date", contact.follow_up_date)
            contact.gmail_message_id = saved.get("gmail_message_id", contact.gmail_message_id)
    return contacts


def fit_text(value: str, max_width: float, font_name: str = "Helvetica", font_size: float = 5.5) -> str:
    value = clean(value)
    if stringWidth(value, font_name, font_size) <= max_width:
        return value
    suffix = "..."
    while value and stringWidth(value + suffix, font_name, font_size) > max_width:
        value = value[:-1]
    return value.rstrip() + suffix


def build_pdf(contacts: list[Contact]) -> None:
    page_width, page_height = letter
    pdf = canvas.Canvas(str(TMP_PDF_PATH), pagesize=letter, pageCompression=1)
    pdf.setTitle("HR Contact List")
    columns = [
        ("SNo", 52.9, 24.5),
        ("Name", 84.6, 84.0),
        ("Email", 173.1, 121.0),
        ("Title", 298.7, 142.0),
        ("Company", 445.2, 162.0),
    ]
    row_height = 8.7634
    rows_per_page = 77
    for page_index, start in enumerate(range(0, len(contacts), rows_per_page)):
        if page_index:
            pdf.showPage()
        pdf.setFont("Helvetica", 5.5)
        if page_index == 0:
            for label, x, _ in columns:
                pdf.drawString(x, page_height - 62.0, label)
        first_y = page_height - 70.75 if page_index == 0 else page_height - 61.99
        for offset, contact in enumerate(contacts[start : start + rows_per_page]):
            y = first_y - offset * row_height
            pdf.drawRightString(78.2, y, str(contact.sno))
            pdf.drawString(78.7, y, fit_text(contact.name, 90.5))
            pdf.drawString(173.1, y, fit_text(contact.email, 121.0))
            pdf.drawString(298.7, y, fit_text(contact.title, 142.0))
            pdf.drawString(445.2, y, fit_text(contact.company, 162.0))
    pdf.save()
    shutil.move(str(TMP_PDF_PATH), str(PDF_PATH))


def write_data(contacts: list[Contact]) -> None:
    CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    with CSV_PATH.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(asdict(contacts[0]).keys()))
        writer.writeheader()
        writer.writerows(asdict(contact) for contact in contacts)

    queue = sorted(
        (asdict(contact) for contact in contacts),
        key=lambda item: (-item["match_score"], item["sno"]),
    )
    QUEUE_PATH.write_text(json.dumps(queue, indent=2, ensure_ascii=False), encoding="utf-8")
    DASHBOARD_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    DASHBOARD_DATA_PATH.write_text(json.dumps(queue, ensure_ascii=False), encoding="utf-8")
    if MAILBOX_AUDIT_PATH.exists():
        shutil.copy2(MAILBOX_AUDIT_PATH, DASHBOARD_AUDIT_PATH)
    future_items = []
    for manifest_path in future_manifest_paths():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        future_items.extend(
            item
            for item in manifest
            if item.get("status") == "READY_FOR_NEXT_WEEK" and item.get("scheduled_not_before")
        )
    DASHBOARD_FUTURE_PATH.write_text(
        json.dumps(future_items, ensure_ascii=False),
        encoding="utf-8",
    )


def sync_sent_results() -> None:
    if not BATCH_RESULTS_PATH.exists():
        return
    state = json.loads(STATE_PATH.read_text(encoding="utf-8")) if STATE_PATH.exists() else {}
    sent_results = json.loads(BATCH_RESULTS_PATH.read_text(encoding="utf-8"))
    for email, message_id in sent_results.items():
        state[email.lower()] = {
            "outreach_status": "SENT",
            "sent_date": "2026-07-25",
            "follow_up_date": "2026-07-31",
            "gmail_message_id": message_id,
        }
    if BOUNCE_RESULTS_PATH.exists():
        bounce_results = json.loads(BOUNCE_RESULTS_PATH.read_text(encoding="utf-8"))
        for email, bounce in bounce_results.items():
            current = state.get(email.lower(), {})
            state[email.lower()] = {
                **current,
                "outreach_status": "BOUNCED",
                "bounce_date": bounce["bounce_date"],
                "bounce_message_id": bounce["bounce_message_id"],
                "bounce_reason": bounce["bounce_reason"],
                "follow_up_date": "",
            }
    STATE_PATH.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")


def sync_future_state() -> None:
    state = json.loads(STATE_PATH.read_text(encoding="utf-8")) if STATE_PATH.exists() else {}
    if SKIPPED_CONTACTS_PATH.exists():
        for email, skipped in json.loads(SKIPPED_CONTACTS_PATH.read_text(encoding="utf-8")).items():
            current = state.get(email.lower(), {})
            if current.get("outreach_status") in {None, "", "QUEUED", "READY_FOR_NEXT_WEEK"}:
                state[email.lower()] = {
                    "outreach_status": skipped["outreach_status"],
                    "reason": skipped["reason"],
                    "follow_up_date": "",
                    "gmail_message_id": "",
                }
    for manifest_path in future_manifest_paths():
        for item in json.loads(manifest_path.read_text(encoding="utf-8")):
            if item.get("status") != "READY_FOR_NEXT_WEEK" or not item.get("scheduled_not_before"):
                continue
            current = state.get(item["to"].lower(), {})
            if current.get("outreach_status") != "SENT":
                state[item["to"].lower()] = {
                    "outreach_status": "READY_FOR_NEXT_WEEK",
                    "scheduled_not_before": item["scheduled_not_before"],
                    "follow_up_date": "",
                    "gmail_message_id": "",
                }
    STATE_PATH.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    sync_sent_results()
    sync_future_state()
    if not BACKUP_PATH.exists():
        shutil.copy2(PDF_PATH, BACKUP_PATH)
    contacts = enrich(extract_original_contacts())
    write_data(contacts)
    build_pdf(contacts)
    print(
        json.dumps(
            {
                "total_contacts": len(contacts),
                "enriched_contacts": sum(1 for contact in contacts if contact.source.startswith("http")),
                "high_probability_contacts": sum(1 for contact in contacts if contact.match_score >= 60),
                "pdf": str(PDF_PATH),
                "csv": str(CSV_PATH),
                "queue": str(QUEUE_PATH),
                "dashboard_data": str(DASHBOARD_DATA_PATH),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
