from __future__ import annotations

import hashlib
import html
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
RESEARCH_PATH = ROOT / "next_batch_research.json"
OUTPUT_DIR = ROOT / "outreach_batch_2026-07-25"
MANIFEST_PATH = OUTPUT_DIR / "manifest.json"
EXCLUDE = {"cloudThing", "Neewee"}


def clean(value: str) -> str:
    value = html.unescape(value or "")
    for _ in range(2):
        if not any(marker in value for marker in ("Ã", "â", "Â")):
            break
        try:
            value = value.encode("latin-1").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            break
    return re.sub(r"\s+", " ", value).strip()


def short_fact(value: str, company: str) -> str:
    value = clean(value)
    value = re.sub(r"\s*\|\s*[^|]{0,60}$", "", value).strip()
    sentences = [sentence.strip() for sentence in re.split(r"(?<=[.!?])\s+", value) if sentence.strip()]
    if sentences:
        specificity_terms = (
            "ai", "agentic", "automation", "analytics", "cloud", "crm", "data", "digital",
            "ecommerce", "genai", "marketing", "platform", "product", "retail", "salesforce",
            "seo", "ppc", "software", "warehouse", "customer", "cyber", "financial", "health",
        )
        ranked = sorted(
            sentences[:5],
            key=lambda sentence: (
                sum(term in sentence.lower() for term in specificity_terms),
                any(char.isdigit() for char in sentence),
                8 <= len(sentence.split()) <= 30,
                -sentence.endswith("?"),
            ),
            reverse=True,
        )
        selected = ranked[0]
        selected_words = selected.split()
        if 6 <= len(selected_words) <= 32:
            return selected if selected.endswith((".", "!", "?")) else selected + "."
        if len(selected_words) < 6 and len(sentences) > 1:
            second = next((sentence for sentence in sentences if sentence != selected), sentences[0])
            combined = f"{selected} {second}"
            if len(combined.split()) <= 32:
                return combined if combined.endswith((".", "!", "?")) else combined + "."
    words = value.split()
    if len(words) > 27:
        value = " ".join(words[:27]).rstrip(".,;:") + "."
    if not value.endswith((".", "!", "?")):
        value += "."
    return value


def contribution(item: dict) -> str:
    haystack = f"{item['company']} {item['company_fact']}".lower()
    if any(word in haystack for word in ("marketing", "commerce", "retail", "customer engagement", "webinar")):
        return "acquisition experiments, lifecycle journeys, CRM automation, and reporting that connects campaign activity to revenue"
    if any(word in haystack for word in ("health", "clinical", "life sciences")):
        return "buyer research, use-case packaging, adoption experiments, and clear outcome stories for healthcare teams"
    if any(word in haystack for word in ("bank", "lending", "payments", "credit", "financial")):
        return "segment research, enterprise use-case positioning, partner outreach, and measurable adoption experiments"
    if any(word in haystack for word in ("talent", "hr ", "employee")):
        return "customer discovery, AI use-case positioning, content experiments, and pipeline automation for people teams"
    if any(word in haystack for word in ("cyber", "security", "governance", "risk")):
        return "enterprise use-case positioning, GTM research, sales enablement, and outcome-led campaign experiments"
    return "customer research, use-case positioning, GTM experiments, CRM workflows, and implementation storytelling"


def subject_for(item: dict, index: int) -> str:
    company = item["company"].replace(",", "").strip()
    options = [
        f"GTM operator interested in {company}",
        f"Growth systems support for {company}",
        f"Exploring AI growth at {company}",
        f"Could I help {company} grow?",
        f"{company} and measurable AI adoption",
    ]
    subject = options[index % len(options)]
    words = subject.split()
    if len(words) > 8:
        subject = " ".join(words[:8])
    return subject


def body_for(item: dict, index: int) -> str:
    first_name = (
        clean(item.get("salutation_name", ""))
        or (clean(item["name"]).split()[0] if clean(item["name"]) else "there")
    )
    company = clean(item["company"]).rstrip(",")
    fact = short_fact(item["company_fact"], company)
    value = contribution(item)
    variants = [
        (
            f"Hi {first_name},\n\n"
            f"I spent time looking at {company} and noticed this: {fact}\n\n"
            "I’m Sai Kavshik, founder of QD & Co. LLP and an AI GTM and product-growth operator in Bengaluru. "
            "I’ve managed ₹6L+ monthly ad spend, built CRM and LLM-assisted workflows, and helped influence "
            "₹2.75Cr+ in pipeline during a 14-day growth sprint.\n\n"
            f"I could help {company} with {value}.\n\n"
            "Would a 10-minute conversation next week be useful?\n\n"
        ),
        (
            f"Hi {first_name},\n\n"
            f"{fact} That made {company} stand out while I was mapping teams where AI work is tied to a real operating problem.\n\n"
            "I’m Sai Kavshik, founder of QD & Co. LLP. My background spans AI GTM, paid acquisition, CRM automation, and hands-on business building. "
            "One recent sprint reduced CPL by 54% and influenced ₹2.75Cr+ in pipeline in 14 days.\n\n"
            f"I’d be keen to contribute through {value}.\n\n"
            "Could we test the fit in a short call?\n\n"
        ),
        (
            f"Hi {first_name},\n\n"
            f"I came across {company} while researching applied-AI teams. {fact}\n\n"
            "I’m Sai Kavshik, a CSE-AIML graduate and founder of QD & Co. LLP who works on the commercial side of technology: finding the buyer, "
            "building the funnel, automating follow-up, and measuring what moved. I’ve managed ₹6L+ monthly ad spend "
            "and helped create ₹2.75Cr+ in pipeline in 14 days.\n\n"
            f"For {company}, I could support {value}.\n\n"
            "Open to a 10-minute conversation?\n\n"
        ),
        (
            f"Hi {first_name},\n\n"
            f"What caught my eye about {company}: {fact}\n\n"
            "I’m Sai Kavshik, founder of QD & Co. LLP and an early-career AI GTM operator. I’ve built acquisition and CRM systems across SaaS, "
            "education, real estate, and commerce; served 500+ clients through my own venture; and used LLM workflows "
            "to reduce manual follow-up.\n\n"
            f"I see a practical way to help: {value}.\n\n"
            "Would you be open to a brief call about a suitable role?\n\n"
        ),
        (
            f"Hi {first_name},\n\n"
            f"{company} is working on a problem I’d like to be close to. {fact}\n\n"
            "I’m Sai Kavshik, founder of QD & Co. LLP and an AI GTM and growth operator in Bengaluru. My strongest work combines customer research, "
            "performance marketing, CRM systems, and LLM-assisted execution. A recent client sprint cut CPL by 54% "
            "and influenced ₹2.75Cr+ in pipeline.\n\n"
            f"I could bring that operating style to {value}.\n\n"
            "Is a 10-minute introduction worth trying?\n\n"
        ),
    ]
    closing = (
        "Best,\n"
        "V. Sai Kavshik\n"
        "+91 78928 48358\n"
        "linkedin.com/in/v-s-kavshik"
    )
    return variants[index % len(variants)] + closing


def main() -> None:
    research = json.loads(RESEARCH_PATH.read_text(encoding="utf-8"))
    selected = [item for item in research if item["company"] not in EXCLUDE][:41]
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = []
    for index, item in enumerate(selected):
        body = body_for(item, index)
        words = len(body.split())
        if words > 150:
            raise RuntimeError(f"Body exceeds 150 words for {item['company']}: {words}")
        filename = f"{index + 1:02d}_{re.sub(r'[^A-Za-z0-9]+', '_', item['company']).strip('_')}.txt"
        path = OUTPUT_DIR / filename
        path.write_text(body, encoding="utf-8")
        manifest.append(
            {
                "to": item["email"],
                "name": item["name"],
                "company": item["company"],
                "subject": subject_for(item, index),
                "body_file": str(path.resolve()),
                "word_count": words,
                "research_url": item["research_url"],
                "body_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
            }
        )
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"messages": len(manifest), "min_words": min(x["word_count"] for x in manifest), "max_words": max(x["word_count"] for x in manifest), "manifest": str(MANIFEST_PATH)}, indent=2))
    for item in manifest:
        print(f"{item['company']} | {item['to']} | {item['subject']} | {item['word_count']} words")


if __name__ == "__main__":
    main()
