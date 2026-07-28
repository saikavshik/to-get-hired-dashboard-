"""ATS apply form adapters (semi-automated, headed browser)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fill import match_answer


def fill_generic(page: Any, profile: dict, answers: list[tuple[str, str]], cv_path: Path | None, log: list[str]) -> str:
    """Best-effort fill for unknown ATS."""
    contexts = [page]
    try:
        contexts.extend([frame for frame in page.frames if frame is not page.main_frame])
    except Exception:
        pass

    for label, value in [
        ("first name", "Sai"),
        ("last name", "Kavshik"),
        ("email", profile["email"]),
        ("phone", profile["phone"]),
        ("linkedin", profile["linkedin"]),
    ]:
        for context in contexts:
            try:
                loc = context.get_by_label(label, exact=False).first
                if loc.is_visible(timeout=1000):
                    loc.fill(value, timeout=2000)
                    log.append(f"filled:{label}")
                    break
            except Exception:
                pass

    if cv_path and cv_path.exists():
        uploaded = False
        for context in contexts:
            try:
                context.locator('input[type="file"]').first.set_input_files(str(cv_path))
                log.append("uploaded:cv")
                uploaded = True
                break
            except Exception:
                pass
        if not uploaded:
            log.append("cv_upload:needs_human")

    for q, a in answers[:15]:
        filled = False
        for context in contexts:
            try:
                loc = context.get_by_label(q[:60], exact=False).first
                if loc.is_visible(timeout=800):
                    loc.fill(a[:2000], timeout=1500)
                    log.append(f"answer:{q[:40]}")
                    filled = True
                    break
            except Exception:
                pass
        if not filled:
            matched = match_answer(q, answers)
            if matched:
                log.append(f"answer_matched:{q[:40]}")

    return "needs_human"


def fill_greenhouse(page: Any, profile: dict, answers: list[tuple[str, str]], cv_path: Path | None, log: list[str]) -> str:
    try:
        page.fill("#first_name", "Sai", timeout=3000)
        page.fill("#last_name", "Kavshik", timeout=3000)
        page.fill("#email", profile["email"], timeout=3000)
        page.fill("#phone", profile["phone"], timeout=3000)
        log.append("greenhouse:basics")
    except Exception as exc:
        log.append(f"greenhouse:basics_fail:{exc}")
        return fill_generic(page, profile, answers, cv_path, log)

    if cv_path and cv_path.exists():
        try:
            page.locator('input[type="file"]').first.set_input_files(str(cv_path))
            log.append("greenhouse:cv")
        except Exception:
            log.append("greenhouse:cv_needs_human")

    for q, a in answers:
        try:
            loc = page.locator(f"label:has-text('{q[:40]}')").locator("..").locator("textarea, input").first
            loc.fill(a[:3000], timeout=2000)
            log.append(f"greenhouse:q:{q[:30]}")
        except Exception:
            pass

    return "needs_human"


def fill_lever(page: Any, profile: dict, answers: list[tuple[str, str]], cv_path: Path | None, log: list[str]) -> str:
    """Fill common Lever application forms."""
    fields = [
        ('input[name="name"]', "V. Sai Kavshik", "lever:name"),
        ('input[name="email"]', profile["email"], "lever:email"),
        ('input[name="phone"]', profile["phone"], "lever:phone"),
        ('input[name*="linkedin" i]', profile["linkedin"], "lever:linkedin"),
        ('input[name*="urls" i]', profile["linkedin"], "lever:url"),
    ]
    for selector, value, label in fields:
        try:
            loc = page.locator(selector).first
            if loc.is_visible(timeout=1500):
                loc.fill(value, timeout=2500)
                log.append(label)
        except Exception:
            pass

    for label, value in [
        ("Full name", "V. Sai Kavshik"),
        ("Name", "V. Sai Kavshik"),
        ("Email", profile["email"]),
        ("Phone", profile["phone"]),
        ("LinkedIn", profile["linkedin"]),
    ]:
        try:
            page.get_by_label(label, exact=False).first.fill(value, timeout=1500)
            log.append(f"lever:label:{label}")
        except Exception:
            pass

    if cv_path and cv_path.exists():
        try:
            page.locator('input[type="file"]').first.set_input_files(str(cv_path))
            log.append("lever:cv")
        except Exception:
            log.append("lever:cv_needs_human")

    for q, a in answers[:18]:
        try:
            matched = match_answer(q, answers)
            if matched:
                log.append(f"lever:answer_ready:{q[:40]}")
        except Exception:
            pass

    return "needs_human"


def fill_workday(page: Any, profile: dict, answers: list[tuple[str, str]], cv_path: Path | None, log: list[str]) -> str:
    log.append("workday:multi_step")
    fill_generic(page, profile, answers, cv_path, log)
    return "needs_human"
