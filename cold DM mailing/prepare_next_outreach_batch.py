from __future__ import annotations

import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urlparse

import requests


ROOT = Path(__file__).resolve().parent
QUEUE_PATH = ROOT / "outreach_queue.json"
OUTPUT_PATH = ROOT / "next_batch_research.json"

PRIORITY_COMPANIES = [
    "Tata Digital",
    "CommerceIQ",
    "cloudThing",
    "InfraCloud Technologies",
    "Pyxis One",
    "QBrainX Inc",
    "SCIKEY",
    "RateGain",
    "Suki",
    "Trellissoft,",
    "Wobot.ai",
    "SISA",
    "Aissel Technologies",
    "Lumiq",
    "Element5",
    "Symphony RetailAI",
    "Observe.AI",
    "PandoCorp",
    "5ireChain",
    "Lentra",
    "Neewee",
    "eGain Corporation",
    "Airmeet",
    "Haptik",
    "Salesken",
    "Eightfold",
    "Symphony SummitAI",
    "AIEnterprise Inc",
    "Quartic.ai",
    "KritiKal Solutions",
    "Blackstraw.ai",
    "ElectrifAi",
    "Easy Eat AI",
    "Pelican.ai",
    "bluCognition",
    "Secomind.AI",
    "Leena AI",
    "Kore.ai",
    "BUDDI AI",
    "ContractPodAi",
    "Kiya.ai",
    "Fractal Analytics",
    "Yellow.ai",
    "MoEngage",
    "Netcore Cloud",
    "Uniphore",
    "ThoughtSpot",
    "CoreStack",
    "Vymo",
    "Dukaan",
    "Increff",
    "Hubilo",
]


def clean(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def fetch_company_fact(contact: dict) -> dict | None:
    domain = contact["email"].split("@", 1)[-1].lower()
    if domain.startswith("email."):
        domain = domain[6:]
    attempted = []
    for prefix in ("https://", "https://www."):
        url = prefix + domain
        attempted.append(url)
        try:
            response = requests.get(
                url,
                timeout=9,
                allow_redirects=True,
                headers={"User-Agent": "Mozilla/5.0 (compatible; RecruitmentResearch/1.0)"},
            )
            if response.status_code >= 400 or "text/html" not in response.headers.get("content-type", ""):
                continue
            html = response.text[:800_000]
            title_match = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
            title = clean(re.sub(r"<[^>]+>", " ", title_match.group(1))) if title_match else ""
            meta_match = re.search(
                r"<meta[^>]+(?:name=[\"']description[\"'][^>]+content=[\"']([^\"']+)|content=[\"']([^\"']+)[\"'][^>]+name=[\"']description[\"'])[^>]*>",
                html,
                re.I | re.S,
            )
            description = clean(next((group for group in meta_match.groups() if group), "")) if meta_match else ""
            fact = description or title
            if len(fact) < 18:
                continue
            fact = re.sub(r"[\r\n]+", " ", fact)
            if len(fact) > 260:
                fact = fact[:257].rsplit(" ", 1)[0] + "..."
            result = dict(contact)
            result.update(
                {
                    "research_url": response.url,
                    "research_domain": urlparse(response.url).netloc,
                    "company_fact": fact,
                    "research_status": "HOMEPAGE_VERIFIED",
                }
            )
            return result
        except requests.RequestException:
            continue
    return None


def main() -> None:
    queue = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
    by_company = {}
    for item in queue:
        if item["outreach_status"] == "QUEUED":
            by_company.setdefault(item["company"].lower(), item)
    candidates = [
        by_company[name.lower()]
        for name in PRIORITY_COMPANIES
        if name.lower() in by_company
    ]
    results = []
    with ThreadPoolExecutor(max_workers=10) as pool:
        futures = {pool.submit(fetch_company_fact, item): item for item in candidates}
        for future in as_completed(futures):
            result = future.result()
            if result:
                results.append(result)
    order = {name.lower(): index for index, name in enumerate(PRIORITY_COMPANIES)}
    results.sort(key=lambda item: order.get(item["company"].lower(), 9999))
    OUTPUT_PATH.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"candidates": len(candidates), "homepage_verified": len(results), "output": str(OUTPUT_PATH)}, indent=2))
    for item in results:
        print(f"{item['company']} | {item['email']} | {item['research_url']} | {item['company_fact'][:100]}")


if __name__ == "__main__":
    main()
