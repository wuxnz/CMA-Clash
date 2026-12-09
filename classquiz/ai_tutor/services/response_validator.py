# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Post-generation checks: citation validity, answer leaks during active assessments, urgent-symptom notices."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from classquiz.ai_tutor.retrieval.citation_manager import SourceSet, validate_citations
from classquiz.ai_tutor.retrieval.sources import Source
from classquiz.ai_tutor.services.context_builder import TutorContext

SAFE_HINT_FALLBACK = (
    "This question is still open, so I can't help with the answer yet. Think about which concept the question "
    "is testing and recall its key rule. I can explain it fully once the question closes."
)

URGENT_NOTICE = (
    "> **If this is about you or someone with you right now:** I can't assess symptoms. If they are severe or "
    "sudden (chest pain, trouble breathing, signs of stroke, heavy bleeding, fainting, or thoughts of self-harm), "
    "call 911 or your local emergency number now. Otherwise, please contact a healthcare professional.\n\n"
)

_FIRST_PERSON = re.compile(
    r"\b(i|i'm|im|i've|me|my|mine|my (?:mom|dad|son|daughter|wife|husband|friend|child|baby))\b", re.IGNORECASE
)
_URGENT = re.compile(
    r"\b(chest pain|can'?t breathe|trouble breathing|short(?:ness)? of breath|passing out|passed out|fainted|"
    r"stroke|face (?:is )?droop|slurred speech|seizure|overdose|bleeding (?:a lot|heavily|won'?t stop)|"
    r"suicid\w*|kill myself|self[- ]harm|unconscious|not breathing|anaphyla\w*|severe allergic)\b",
    re.IGNORECASE,
)
_SYMPTOM_FRAME = re.compile(
    r"\b(i have|i'm having|i am having|i feel|i've been|my .{0,20} (?:has|is having|feels)|should i (?:take|go)|"
    r"what should i do)\b",
    re.IGNORECASE,
)
_ANSWER_LETTER = re.compile(r"\b(?:answer|option|choice)\s+(?:is\s+)?\(?([A-H])\)?\b", re.IGNORECASE)


def needs_urgent_notice(user_text: str) -> bool:
    return bool(_URGENT.search(user_text) and _FIRST_PERSON.search(user_text) and _SYMPTOM_FRAME.search(user_text))


def leaks_answer(text: str, ctx: TutorContext) -> bool:
    if not ctx.protected:
        return False
    lowered = text.lower()
    for answer in ctx.withheld_answers:
        a = answer.strip().lower()
        if len(a) >= 4 and a in lowered:
            return True
    if _ANSWER_LETTER.search(text):
        return True
    return False


@dataclass
class ValidatedResponse:
    text: str
    citations: list[Source]
    removed_markers: list[str] = field(default_factory=list)
    leak_blocked: bool = False


def validate_response(text: str, ctx: TutorContext, source_set: SourceSet) -> ValidatedResponse:
    if leaks_answer(text, ctx):
        return ValidatedResponse(text=SAFE_HINT_FALLBACK, citations=[], leak_blocked=True)
    check = validate_citations(text, source_set)
    return ValidatedResponse(text=check.text.strip(), citations=check.cited, removed_markers=check.removed_markers)
