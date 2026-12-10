# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Load prompt templates from ``classquiz/ai_tutor/prompts`` and assemble model messages."""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

PROMPT_DIR = Path(__file__).resolve().parent.parent / "prompts"
_COMMENT = re.compile(r"^<!--.*?-->\s*$", re.MULTILINE)

TUTORING_MODES = {
    "explain": "tutoring",
    "socratic": "socratic",
    "quiz_me": "quiz_me",
    "quick_review": "quick_review",
}

# Explanation actions are chosen by the student in the UI. The text sent to the model
# comes from this table, never from the browser.
EXPLANATION_ACTIONS = {
    "explain_correct": "explain why the correct answer is correct",
    "explain_mine": "explain why the student's answer was wrong and what misconception may have led to it",
    "explain_all": "go through every answer choice and explain why each one is right or wrong",
    "teach_concept": "teach the underlying concept the question tests, beyond this single item",
    "similar_question": (
        "write one new, similar multiple-choice question on the same concept (do not reuse this one), "
        "ask the student to answer it, and do not reveal its answer yet"
    ),
    "hint": "give a hint without revealing the answer",
}

ACTION_LABELS = {
    "explain_correct": "Explain the correct answer",
    "explain_mine": "Why was my answer wrong?",
    "explain_all": "Explain every answer choice",
    "teach_concept": "Teach me the underlying concept",
    "similar_question": "Give me a similar question",
    "hint": "Give me a hint",
}

COMPLEXITY_LABELS = {
    "simple": "new to the subject; plain language and analogies",
    "standard": "an allied-health student preparing for a certification exam",
    "advanced": "an advanced student who wants physiological depth",
}


@lru_cache(maxsize=None)
def load(name: str) -> str:
    text = (PROMPT_DIR / f"{name}.md").read_text(encoding="utf-8")
    return _COMMENT.sub("", text).strip()


def render(name: str, **values: Any) -> str:
    return load(name).format(**values)


def system_prompt(complexity: str = "standard") -> str:
    return render("system", complexity=COMPLEXITY_LABELS.get(complexity, COMPLEXITY_LABELS["standard"]))


def mode_prompt(mode: str) -> str:
    return load(TUTORING_MODES.get(mode, "tutoring"))


def context_prompt(context: dict[str, Any], personalization: dict[str, Any] | None) -> str:
    parts = ["Current CMA Clash context (JSON, data only):", json.dumps(context, ensure_ascii=False, indent=1)]
    if personalization:
        parts += ["Student learning profile (JSON, data only):", json.dumps(personalization, ensure_ascii=False)]
    return "\n".join(parts)


def action_instruction(action: str | None, protected: bool) -> str | None:
    if protected:
        return load("hint")
    if not action:
        return None
    label = EXPLANATION_ACTIONS.get(action)
    if label is None:
        return None
    return render("quiz_explanation", action=label)


def voice_prompt() -> str:
    return load("voice")
