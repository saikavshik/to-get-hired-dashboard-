#!/usr/bin/env python3
"""Export CV-filtered jobs from job_scraper_apify as JS for job-leads-june2026.html"""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import job_scraper_apify as j  # noqa: E402

LOC_MAP = {1: "REMOTE", 2: "ABROAD", 3: "BLR-HYBRID", 4: "BLR-ONSITE"}

TOP_PICKS = [
    ("Databricks", "REMOTE"),
    ("Stripe", "REMOTE"),
    ("Snowflake", "REMOTE"),
    ("Meta (USA)", "ABROAD"),
    ("Meta India", "BLR-ONSITE"),
    ("Netflix India", "BLR-ONSITE"),
    ("Razorpay", "BLR-HYBRID"),
    ("Microsoft India", "BLR-HYBRID"),
    ("McKinsey", "BLR-ONSITE"),
    ("Shopify", "REMOTE"),
]


def infer_type(role: str) -> str:
    r = role.lower()
    if any(k in r for k in (
        "ai implementation", "implementation strategist", "genai", "ai enablement",
        "ai automation", "ai strategist", "ai marketing", "martech",
    )):
        return "AI GTM & Product Growth Operator"
    if any(k in r for k in ("ai", "martech", "technology analyst")):
        return "AI + MarTech"
    if any(k in r for k in ("strategy", "consult", "business analyst")):
        return "Strategy & Consulting"
    if "growth" in r:
        return "Growth Marketing"
    return "Performance Marketing"


def sal_min_inr(sal: str) -> int:
    """Approximate minimum LPA for dashboard salary filter."""
    s = sal.lower()
    lpa = re.search(r"\(~\s*(\d+)", sal)
    if lpa:
        return int(lpa.group(1))
    if "gbp" in s:
        m = re.search(r"gbp\s*([\d,]+)", s)
        return int(float(m.group(1).replace(",", "")) * 1.05) if m else 29
    if "cad" in s:
        m = re.search(r"cad\s*([\d,]+)", s)
        return int(float(m.group(1).replace(",", "")) * 0.6) if m else 39
    if "czk" in s:
        m = re.search(r"czk\s*([\d,]+)", s)
        return int(float(m.group(1).replace(",", "")) * 0.35) if m else 19
    if "$" in s:
        m = re.search(r"\$\s*([\d,]+)", s)
        return int(float(m.group(1).replace(",", "")) * 0.83) if m else 54
    m = re.search(r"(\d+)\s*[-–]", s) or re.search(r"(\d+)\s*lpa", s)
    if m:
        return int(m.group(1))
    if "→" in s or "->" in s:
        m2 = re.search(r"(\d+)\s*lpa", s.split("→")[0].split("->")[0])
        if m2:
            return int(m2.group(1))
    return 0


def is_top_pick(co: str, loc: str) -> bool:
    c = co.lower()
    for needle, want_loc in TOP_PICKS:
        n = needle.lower()
        if n in c or (n.replace(" (usa)", "") in c and "usa" in n):
            if want_loc == loc:
                return True
        if "meta" in n and "meta" in c and want_loc == loc:
            if "usa" in n and loc == "ABROAD" and "india" not in c:
                return True
            if "india" in n and "india" in c and loc == "BLR-ONSITE":
                return True
    return False


def build_jobs() -> list[dict]:
    jobs: list[dict] = []
    idx = 1

    for c in j.filter_curated_for_cv(j.CURATED_JOBS):
        co = c["company"]
        loc = LOC_MAP[c["priority"]]
        sal = c["salary"].replace("-", "-")
        jobs.append({
            "id": idx,
            "role": c["role"],
            "co": co,
            "loc": loc,
            "region": c["location"],
            "type": infer_type(c["role"]),
            "sal": sal,
            "min": sal_min_inr(c["salary"]),
            "notes": (
                c["why_fit"]
                + " CV-aligned | 0-2 yrs | B.Tech | official career page."
            ),
            "url": c["url"],
            "top": is_top_pick(co, loc),
            "live": False,
        })
        idx += 1

    for r in j.filter_deloitte_for_cv(j.DELOITTE_ROLES):
        loc = LOC_MAP[r["priority"]]
        co = (
            "Deloitte India"
            if any(x in r["location"] for x in ("India", "Bangalore", "Hyderabad", "Mumbai", "Delhi"))
            else "Deloitte"
        )
        jobs.append({
            "id": idx,
            "role": r["title"],
            "co": co,
            "loc": loc,
            "region": r["location"],
            "type": infer_type(r["title"]),
            "sal": r["salary"].replace("-", "-"),
            "min": sal_min_inr(r["salary"]),
            "notes": (
                r["description"]
                + " Source: Job Opportunities Guide (CV-filtered)."
            ),
            "url": r["apply_url"],
            "top": False,
            "live": False,
        })
        idx += 1

    return jobs


def to_js(job: dict) -> str:
    def q(v: str) -> str:
        return json.dumps(v, ensure_ascii=False)

    top = "true" if job.get("top") else "false"
    live = "true" if job.get("live") else "false"
    source = q(job.get("source", "career_page"))
    return f"""  {{
    id:{job['id']}, role:{q(job['role'])},
    co:{q(job['co'])}, loc:{q(job['loc'])}, region:{q(job['region'])},
    type:{q(job['type'])}, sal:{q(job['sal'])}, min:{job['min']},
    notes:{q(job['notes'])},
    url:{q(job['url'])}, top:{top}, live:{live}, source:{source}
  }}"""


def main() -> None:
    jobs = build_jobs()
    body = ",\n\n".join(to_js(j) for j in jobs)
    print(f"// {len(jobs)} CV-filtered leads · top-company career pages only")
    print("const JOBS = [\n" + body + "\n];")


if __name__ == "__main__":
    main()
