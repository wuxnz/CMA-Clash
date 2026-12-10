# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Validate generated practice questions before a student ever sees them.

Two layers:
1. Deterministic structure checks (format, a single correct answer, distinct
   choices, explanations for distractors, references to real retrieved sources).
2. An independent model pass that answers each question without the key; a
   mismatch, ambiguity or lack of source support rejects the item.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from classquiz.ai_tutor.retrieval.citation_manager import SourceSet
from classquiz.ai_tutor.schemas.practice import GeneratedQuestion, VerifierVerdict

LETTERS = "ABCDEF"
BANNED_CHOICES = re.compile(r"\b(all|none|both) of the (above|following)\b", re.IGNORECASE)
HIGH_RISK = re.compile(
    r"\b(dose|dosage|mg|mcg|units?|ml|milligram|medication|drug|insulin|epinephrine|nitroglycerin|"
    r"compressions?|defibrillat\w*|cpr|bls|aed|ventilation|anaphyla\w*|overdose|toxicity)\b",
    re.IGNORECASE,
)
_NORMALIZE = re.compile(r"[^a-z0-9]+")


def normalize(text: str) -> str:
    return _NORMALIZE.sub(" ", (text or "").lower()).strip()


@dataclass
class ItemReport:
    index: int
    ok: bool
    issues: list[str] = field(default_factory=list)
    high_risk: bool = False


def is_high_risk(q: GeneratedQuestion, topic_name: str = "") -> bool:
    return bool(HIGH_RISK.search(f"{q.question} {q.correct_answer} {topic_name}"))


def structural_issues(q: GeneratedQuestion, question_format: str, source_set: SourceSet, strict: bool) -> list[str]:
    issues: list[str] = []
    choices = [c.strip() for c in q.choices]
    if question_format == "multiple_choice":
        if len(choices) != 4:
            issues.append("multiple choice needs exactly 4 choices")
    elif question_format == "true_false":
        if sorted(normalize(c) for c in choices) != ["false", "true"]:
            issues.append("true/false choices must be True and False")
    elif question_format == "short_answer":
        if choices:
            issues.append("short answer must not have choices")
        if len(q.correct_answer.split()) > 12:
            issues.append("short answer key is too long to grade reliably")
    if choices:
        normalized = [normalize(c) for c in choices]
        if len(set(normalized)) != len(normalized):
            issues.append("duplicate choices")
        matches = [c for c in choices if normalize(c) == normalize(q.correct_answer)]
        if len(matches) != 1:
            issues.append("correct answer must match exactly one choice")
        if any(BANNED_CHOICES.search(c) for c in choices):
            issues.append("uses all/none of the above")
        if any(not c for c in choices):
            issues.append("empty choice")
        if question_format == "multiple_choice" and len(matches) == 1:
            wrong_letters = {LETTERS[i] for i, c in enumerate(choices) if c != matches[0]}
            given = {k.strip().upper()[:1] for k in q.incorrect_explanations}
            if not wrong_letters.issubset(given):
                issues.append("missing explanation for a wrong choice")
    known = source_set.by_marker()
    refs = [r.strip().strip("[]") for r in q.references]
    unknown = [r for r in refs if r not in known]
    if unknown:
        issues.append("cites sources that were not retrieved")
    if strict and not [r for r in refs if r in known]:
        issues.append("high-risk item without a supporting source")
    return issues


def verdict_issues(q: GeneratedQuestion, verdict: VerifierVerdict | None, question_format: str) -> list[str]:
    if verdict is None:
        return ["independent check unavailable"]
    issues = []
    if question_format != "short_answer" and normalize(verdict.answer) != normalize(q.correct_answer):
        issues.append("independent check picked a different answer")
    if verdict.ambiguous:
        issues.append("independent check found it ambiguous")
    if not verdict.supported_by_sources:
        issues.append("not supported by the reference sources")
    return issues


def resolve_references(q: GeneratedQuestion, source_set: SourceSet) -> list[dict]:
    known = source_set.by_marker()
    out = []
    for ref in q.references:
        src = known.get(ref.strip().strip("[]"))
        if src is not None:
            out.append(
                {
                    "marker": src.marker,
                    "title": src.title,
                    "url": src.url,
                    "source_type": src.source_type,
                    "source_id": src.source_id,
                    "publisher": src.publisher,
                    "retrieved_at": src.retrieved_at,
                }
            )
    return out
