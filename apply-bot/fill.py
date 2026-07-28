#!/usr/bin/env python3
"""Fuzzy-match screening question labels to answers."""

from __future__ import annotations

import re
from difflib import SequenceMatcher


def normalize(s: str) -> str:
    return re.sub(r"\s+", " ", s.lower().strip())


def match_answer(question: str, pairs: list[tuple[str, str]], threshold: float = 0.45) -> str | None:
    qn = normalize(question)
    best: tuple[float, str] | None = None
    for q, a in pairs:
        score = SequenceMatcher(None, qn, normalize(q)).ratio()
        if q in question or normalize(q) in qn:
            score = max(score, 0.85)
        if best is None or score > best[0]:
            best = (score, a)
    if best and best[0] >= threshold:
        return best[1]
    return None
