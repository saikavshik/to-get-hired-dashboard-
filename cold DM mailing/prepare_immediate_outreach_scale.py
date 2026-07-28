from __future__ import annotations

import argparse
import base64
import html
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import parse_qs, quote_plus, urlparse

import requests

from prepare_future_outreach_batch import (
    TERM_WEIGHTS,
    extract_meta,
    normalize,
    verify_mx,
)


ROOT = Path(__file__).resolve().parent
QUEUE_PATH = ROOT / "outreach_queue.json"
DEFAULT_OUTPUT_PATH = ROOT / "outreach_batch_immediate_2026-07-25" / "research.json"

PRIORITY_ORGANIZATIONS = (
    "google",
    "alphabet",
    "mckinsey",
    "boston consulting group",
    "bcg",
    "bain",
    "ernst young",
    "ey",
    "deloitte",
    "kpmg",
)

PRIORITY_ORGANIZATION_RE = re.compile(
    r"(?:"
    r"\bgoogle\b|\balphabet\b|\bmckinsey\b|"
    r"\bboston consulting group\b|\bbcg\b|\bbain\b|"
    r"\bernst\s*(?:&|and)\s*young\b|\bey\b|"
    r"\bdeloitte\b|\bkpmg\b"
    r")",
    re.I,
)

GENERIC_LOCAL_PARTS = {
    "admin",
    "career",
    "careers",
    "contact",
    "contactus",
    "enquiries",
    "hello",
    "hr",
    "info",
    "inquiries",
    "jobs",
    "office",
    "people",
    "recruiting",
    "recruitment",
    "support",
    "talent",
    "team",
}

AUTHORITY_TITLE_RE = re.compile(
    r"(?:"
    r"hr business partner|hrbp|people partner|talent partner|"
    r"talent acquisition manager|technical recruiter|lead consulting recruiter|"
    r"head\s+(?:of\s+)?(?:recruitment|recruiting|talent|human resources|hr|people)|"
    r"(?:chief|director|vice president|vp|avp|senior director|associate director)"
    r".{0,35}(?:human resources|talent acquisition|recruitment|recruiting|people)|"
    r"(?:talent acquisition|recruitment|recruiting).{0,30}"
    r"(?:head|lead|manager|director|partner)|"
    r"chief human resources officer|chief people officer|chro"
    r")",
    re.I,
)

EVIDENCE_DOMAINS = {
    "linkedin.com",
    "theorg.com",
    "rocketreach.co",
    "signalhire.com",
    "contactout.com",
    "crunchbase.com",
    "zoominfo.com",
    "people.equilar.com",
}


def company_tokens(company: str) -> list[str]:
    stop = {
        "and",
        "company",
        "consulting",
        "corp",
        "corporation",
        "global",
        "group",
        "inc",
        "india",
        "infotech",
        "llp",
        "limited",
        "ltd",
        "private",
        "services",
        "solutions",
        "software",
        "technologies",
        "technology",
    }
    return [
        token
        for token in re.findall(r"[a-z0-9]+", company.lower())
        if len(token) >= 4 and token not in stop
    ]


def name_tokens(name: str) -> list[str]:
    return [
        token
        for token in re.findall(r"[a-z]+", name.lower())
        if len(token) >= 3 and token not in {"prof", "doctor", "dr"}
    ]


def result_blocks(page_html: str) -> list[tuple[str, str]]:
    page_html = page_html[:500_000]
    blocks = re.findall(r'<li class="b_algo".*?</li>', page_html, re.I | re.S)
    results = []
    for block in blocks[:10]:
        href_match = re.search(r'<h2[^>]*>\s*<a[^>]+href="([^"]+)"', block, re.I | re.S)
        href = html.unescape(href_match.group(1)) if href_match else ""
        text = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", block))).strip()
        results.append((href, text))
    return results


def unwrap_bing_url(href: str) -> str:
    parsed = urlparse(href)
    if parsed.netloc.lower().endswith("bing.com"):
        encoded = parse_qs(parsed.query).get("u", [""])[0]
        if encoded.startswith("a1"):
            try:
                payload = encoded[2:]
                payload += "=" * (-len(payload) % 4)
                return base64.urlsafe_b64decode(payload).decode("utf-8")
            except (ValueError, UnicodeDecodeError):
                pass
    return href


def fetch_candidate_fast(item: dict) -> dict | None:
    original_domain = item["email"].split("@", 1)[-1].lower()
    domain = original_domain[6:] if original_domain.startswith("email.") else original_domain
    for url in (f"https://{domain}", f"https://www.{domain}"):
        try:
            response = requests.get(
                url,
                timeout=7,
                allow_redirects=True,
                headers={"User-Agent": "Mozilla/5.0 (compatible; RecruitmentResearch/3.0)"},
            )
            if (
                response.status_code >= 400
                or "text/html" not in response.headers.get("content-type", "")
            ):
                continue
            title, description = extract_meta(response.text[:250_000])
            fact = description or title
            if len(fact) < 24:
                continue
            final_domain = urlparse(response.url).netloc.lower().removeprefix("www.")
            result = dict(item)
            result.update(
                {
                    "research_url": response.url,
                    "research_domain": final_domain,
                    "original_domain": original_domain,
                    "company_fact": fact[:360],
                    "research_status": "HOMEPAGE_VERIFIED",
                    "domain_redirected": not (
                        final_domain == domain
                        or final_domain.endswith("." + domain)
                        or domain.endswith("." + final_domain)
                    ),
                }
            )
            homepage_text = f"{title} {description}".lower()
            result["homepage_fit_score"] = sum(
                weight for term, weight in TERM_WEIGHTS.items() if term in homepage_text
            )
            return result
        except requests.RequestException:
            continue
    return None


def verify_person_company(item: dict, session: requests.Session) -> dict | None:
    person_tokens = name_tokens(item["name"])
    organization_tokens = company_tokens(item["company"])
    if not person_tokens or not organization_tokens:
        return None
    query = f'"{item["name"]}" "{item["company"].rstrip(",")}"'
    try:
        response = session.get(
            f"https://www.bing.com/search?q={quote_plus(query)}",
            timeout=12,
            headers={"User-Agent": "Mozilla/5.0 (compatible; RecruitmentResearch/3.0)"},
        )
    except requests.RequestException:
        return None
    if response.status_code != 200:
        return None
    email_domain = item["email"].split("@", 1)[-1].lower()
    company_domain = email_domain.removeprefix("www.")
    for href, text in result_blocks(response.text):
        href = unwrap_bing_url(href)
        lowered = text.lower()
        person_match = (
            sum(token in lowered for token in person_tokens) >= min(2, len(person_tokens))
        )
        company_match = any(token in lowered for token in organization_tokens)
        result_domain = urlparse(href).netloc.lower().removeprefix("www.")
        credible_domain = (
            result_domain == company_domain
            or result_domain.endswith("." + company_domain)
            or any(
                result_domain == allowed or result_domain.endswith("." + allowed)
                for allowed in EVIDENCE_DOMAINS
            )
        )
        if person_match and company_match and credible_domain:
            enriched = dict(item)
            enriched["person_company_verified"] = True
            enriched["person_company_source"] = href
            enriched["person_company_evidence"] = text[:500]
            return enriched
    return None


def authority_candidate(item: dict) -> bool:
    if item.get("outreach_status") in {
        "BOUNCED",
        "REPLIED",
        "SENT",
        "SKIPPED_STALE_DOMAIN",
    }:
        return False
    local_part = item["email"].split("@", 1)[0].lower()
    if local_part in GENERIC_LOCAL_PARTS:
        return False
    return bool(AUTHORITY_TITLE_RE.search(item.get("title", "")))


def priority_score(item: dict) -> tuple[int, int, int]:
    company = item["company"].lower()
    priority = int(bool(PRIORITY_ORGANIZATION_RE.search(company)))
    title = item.get("title", "").lower()
    direct = int(
        any(
            phrase in title
            for phrase in (
                "technical recruiter",
                "talent acquisition manager",
                "head of recruitment",
                "lead consulting recruiter",
                "hr business partner",
            )
        )
    )
    return priority, direct, int(item.get("match_score", 0))


def validate_candidate(item: dict) -> dict | None:
    homepage = fetch_candidate_fast(item)
    if not homepage or homepage.get("domain_redirected"):
        return None
    email_domain = item["email"].split("@", 1)[-1].lower()
    mx_verified, mx_exchange = verify_mx(email_domain)
    if not mx_verified:
        return None
    homepage["mx_verified"] = True
    homepage["mx_exchange"] = mx_exchange
    if PRIORITY_ORGANIZATION_RE.search(item["company"]):
        with requests.Session() as session:
            public_result = verify_person_company(homepage, session)
        if public_result:
            public_result["identity_evidence_level"] = "PUBLIC_PERSON_COMPANY"
            public_result["contact_source_verified"] = True
            return public_result
    if item.get("source") == "Original HR contact list" or item.get(
        "outreach_status"
    ) == "READY_FOR_NEXT_WEEK":
        homepage["identity_evidence_level"] = (
            "SOURCE_LIST_PLUS_LIVE_CORPORATE_DOMAIN_MX"
        )
        homepage["contact_source_verified"] = True
        homepage["person_company_verified"] = False
        homepage["person_company_source"] = ""
        homepage["person_company_evidence"] = (
            f"{item['name']} | {item.get('title', '')} | {item['company']} | "
            f"{item['email']} | source={item.get('source', '')}"
        )
        return homepage
    return None


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH)
    parser.add_argument("--target", type=int, default=1000)
    parser.add_argument("--candidate-cap", type=int, default=1600)
    parser.add_argument("--workers", type=int, default=10)
    args = parser.parse_args()

    queue = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
    candidates = [item for item in queue if authority_candidate(item)]
    candidates.sort(key=priority_score, reverse=True)
    candidates = candidates[: args.candidate_cap]

    verified = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(validate_candidate, item): item for item in candidates}
        for index, future in enumerate(as_completed(futures), start=1):
            result = future.result()
            if result:
                verified.append(result)
            if index % 100 == 0:
                print(
                    json.dumps(
                        {
                            "processed": index,
                            "verified": len(verified),
                            "candidate_total": len(candidates),
                        }
                    ),
                    flush=True,
                )
            if len(verified) >= args.target:
                break

    verified.sort(key=priority_score, reverse=True)
    selected = verified[: args.target]
    output_path = args.output.resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(selected, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                "requested": args.target,
                "authority_candidates": len(candidates),
                "verified": len(selected),
                "priority_organization_verified": sum(
                    bool(PRIORITY_ORGANIZATION_RE.search(item["company"]))
                    for item in selected
                ),
                "output": str(output_path),
                "completed_at_epoch": time.time(),
            },
            indent=2,
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
