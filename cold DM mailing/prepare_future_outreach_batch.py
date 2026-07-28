from __future__ import annotations

import argparse
import html
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urlparse

import requests


ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parent
QUEUE_PATH = ROOT / "outreach_queue.json"
DEFAULT_OUTPUT_PATH = ROOT / "future_batch_research.json"

GENERIC_DOMAINS = {
    "gmail.com",
    "yahoo.com",
    "outlook.com",
    "hotmail.com",
    "rediffmail.com",
}

TERM_WEIGHTS = {
    "artificial intelligence": 18,
    "generative ai": 18,
    "agentic": 16,
    "machine learning": 15,
    "analytics": 14,
    "marketing": 14,
    "martech": 16,
    "adtech": 16,
    "growth": 14,
    "automation": 13,
    "crm": 13,
    "commerce": 10,
    "retail": 8,
    "customer engagement": 11,
    "sales": 7,
    "cloud": 8,
    "data": 7,
    "digital": 7,
    "product": 6,
    "saas": 9,
}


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


def normalize(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", value.lower())


def application_company_tokens() -> set[str]:
    tokens = set()
    for folder_name in ("Company Careers page applications", "Job portal applications"):
        folder = WORKSPACE / folder_name
        if not folder.exists():
            continue
        for path in folder.iterdir():
            if not path.is_dir():
                continue
            company = path.name.split("__", 1)[0].replace("_", " ")
            normalized = normalize(company)
            if len(normalized) >= 4:
                tokens.add(normalized)
    return tokens


def initial_score(item: dict, applied_companies: set[str]) -> int:
    company = clean(item["company"])
    domain = item["email"].split("@", 1)[-1].lower()
    text = f"{company} {domain}".lower()
    score = 0
    for term, weight in TERM_WEIGHTS.items():
        if term in text:
            score += weight
    if re.search(r"(?:^|[^a-z])(ai|ml)(?:[^a-z]|$)", text) or domain.endswith(".ai"):
        score += 20
    normalized_company = normalize(company)
    if any(
        normalized_company in applied or applied in normalized_company
        for applied in applied_companies
        if min(len(normalized_company), len(applied)) >= 5
    ):
        score += 22
    title = item.get("title", "").lower()
    if any(term in title for term in ("talent", "recruit", "people", "human resources", "hr")):
        score += 6
    return score


def extract_meta(page_html: str) -> tuple[str, str]:
    title_match = re.search(r"<title[^>]*>(.*?)</title>", page_html, re.I | re.S)
    title = clean(re.sub(r"<[^>]+>", " ", title_match.group(1))) if title_match else ""
    meta_match = re.search(
        r"<meta[^>]+(?:name=[\"']description[\"'][^>]+content=[\"']([^\"']+)|content=[\"']([^\"']+)[\"'][^>]+name=[\"']description[\"'])[^>]*>",
        page_html,
        re.I | re.S,
    )
    description = clean(next((group for group in meta_match.groups() if group), "")) if meta_match else ""
    return title, description


def fetch_candidate(item: dict) -> dict | None:
    original_domain = item["email"].split("@", 1)[-1].lower()
    domain = original_domain[6:] if original_domain.startswith("email.") else original_domain
    for url in (f"https://{domain}", f"https://www.{domain}"):
        try:
            response = requests.get(
                url,
                timeout=9,
                allow_redirects=True,
                headers={"User-Agent": "Mozilla/5.0 (compatible; RecruitmentResearch/2.0)"},
            )
            if response.status_code >= 400 or "text/html" not in response.headers.get("content-type", ""):
                continue
            title, description = extract_meta(response.text[:900_000])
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
            ) + (20 if re.search(r"(?:^|[^a-z])(ai|ml)(?:[^a-z]|$)", homepage_text) else 0)
            result["final_score"] = result["selection_score"] + result["homepage_fit_score"]
            return result
        except requests.RequestException:
            continue
    return None


def verify_mx(domain: str) -> tuple[bool, str]:
    try:
        result = subprocess.run(
            ["nslookup", "-type=mx", domain],
            capture_output=True,
            text=True,
            timeout=8,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return False, ""
    output = f"{result.stdout}\n{result.stderr}"
    match = re.search(r"mail exchanger\s*=\s*([^\s]+)", output, re.I)
    if result.returncode != 0 or not match:
        return False, ""
    return True, match.group(1).rstrip(".")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH)
    parser.add_argument("--limit", type=int, default=50)
    parser.add_argument("--candidate-cap", type=int, default=350)
    args = parser.parse_args()
    output_path = args.output.resolve()

    queue = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
    applied_companies = application_company_tokens()
    reserved_company_keys = {
        normalize(item["company"])
        for item in queue
        if item["outreach_status"] != "QUEUED"
    }
    manually_excluded = {"cloudthing", "neewee"}
    seen_companies = set()
    candidates = []
    for item in queue:
        if item["outreach_status"] != "QUEUED":
            continue
        domain = item["email"].split("@", 1)[-1].lower()
        company_key = normalize(item["company"])
        if (
            domain in GENERIC_DOMAINS
            or not company_key
            or company_key in seen_companies
            or company_key in reserved_company_keys
            or company_key in manually_excluded
        ):
            continue
        score = initial_score(item, applied_companies)
        if score < 6:
            continue
        candidate = dict(item)
        candidate["selection_score"] = score
        candidates.append(candidate)
        seen_companies.add(company_key)
    candidates.sort(key=lambda item: (-item["selection_score"], item["sno"]))
    candidates = candidates[: args.candidate_cap]

    verified = []
    with ThreadPoolExecutor(max_workers=14) as pool:
        futures = {pool.submit(fetch_candidate, item): item for item in candidates}
        for future in as_completed(futures):
            result = future.result()
            if result:
                verified.append(result)
    verified.sort(
        key=lambda item: (
            item["domain_redirected"],
            -item["final_score"],
            item["sno"],
        )
    )
    selected = []
    for item in verified:
        if item["domain_redirected"]:
            continue
        email_domain = item["email"].split("@", 1)[-1].lower()
        mx_verified, mx_exchange = verify_mx(email_domain)
        if not mx_verified:
            continue
        item["mx_verified"] = True
        item["mx_exchange"] = mx_exchange
        selected.append(item)
        if len(selected) == args.limit:
            break
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(selected, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        json.dumps(
            {
                "queued_scored": len(candidates),
                "homepage_verified": len(verified),
                "selected": len(selected),
                "mx_verified_in_selected": sum(item.get("mx_verified", False) for item in selected),
                "redirected_in_selected": sum(item["domain_redirected"] for item in selected),
                "output": str(output_path),
            },
            indent=2,
        )
    )
    for item in selected:
        print(
            f"{item['final_score']:>3} | {item['company']} | {item['email']} | "
            f"{item['research_url']} | redirected={item['domain_redirected']}"
        )


if __name__ == "__main__":
    main()
