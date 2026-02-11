from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class SlopScore:
    score: int
    reasons: list[str]


_AI_PHRASES = [
    r"as an ai language model",
    r"i(?:\s+am|'m)\s+an\s+ai",
    r"i cannot (?:browse|access) the internet",
    r"here(?:'s| is) a (?:comprehensive|detailed) (?:analysis|report)",
]

_GENERIC_ASSURANCE = [
    r"i hope this helps",
    r"let me know if you have (?:any|more) questions",
    r"feel free to ask",
]

_VULN_REPORT_SHAPE = [
    r"cvss",
    r"cwe-\d+",
    r"proof of concept",
    r"poc",
    r"impact:",
    r"steps to reproduce:",
]


def score_text(text: str) -> SlopScore:
    """Heuristic scoring for low-quality AI-generated 'slop'.

    This is intentionally conservative: it flags patterns typical of spammy reports
    (overly generic, missing concrete details, AI self-references), but does NOT
    claim certainty.
    """

    t = (text or "").strip().lower()
    reasons: list[str] = []
    score = 0

    if not t:
        return SlopScore(score=0, reasons=["empty text"])

    # AI self-reference patterns
    if any(re.search(p, t) for p in _AI_PHRASES):
        score += 3
        reasons.append("contains AI self-reference phrasing")

    # Generic closings
    if any(re.search(p, t) for p in _GENERIC_ASSURANCE):
        score += 1
        reasons.append("generic assistant-style closing")

    # Very long but low-specificity: lots of words, few code-ish tokens
    words = re.findall(r"\b\w+\b", t)
    code_tokens = re.findall(r"`[^`]+`|\b0x[0-9a-f]+\b|/\w+|\w+\.\w+|\bline\s+\d+\b", t)
    if len(words) > 250 and len(code_tokens) < 5:
        score += 2
        reasons.append("long narrative with few concrete technical anchors")

    # Claims vulnerability but lacks essential fields
    mentions_vuln = bool(re.search(r"\bvulnerab|\bsecurity|\bexploit", t))
    has_vuln_shape = sum(1 for p in _VULN_REPORT_SHAPE if re.search(p, t))
    if mentions_vuln and has_vuln_shape <= 1:
        score += 2
        reasons.append("security/vuln claim without structured details (PoC/steps/CVSS/etc)")

    # Overconfident language without evidence
    if re.search(r"\bcritical\b|\bsevere\b|\bguaranteed\b", t) and not re.search(
        r"\blog\b|\bscreenshot\b|\btrace\b|\brepro\b|\bcommit\b|\bversion\b", t
    ):
        score += 1
        reasons.append("strong claims without evidence markers (logs/versions/repro)")

    return SlopScore(score=score, reasons=reasons or ["no obvious slop indicators"])


def label_for_score(score: int) -> str:
    if score >= 5:
        return "HIGH"
    if score >= 3:
        return "MEDIUM"
    return "LOW"
