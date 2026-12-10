# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0
"""Questions for the CMA and EKG study decks built from the class binder.

Each deck lives in classquiz/seed/flashcards/<slug>.json. One file drives the study guide
(its ``guide`` sections plus a question review), the battle and match quiz, the flashcards,
and the randomized practice test. Every card cites the official source it was checked against.
"""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path

from classquiz.seed.banks._builder import fact

_DECK_DIR = Path(__file__).resolve().parent.parent / "flashcards"

# Topic slugs, in catalog order within each certification.
EKG_DECK_SLUGS: tuple[str, ...] = (
    "ekg-heart-conduction-study",
    "ekg-leads-placement-study",
    "ekg-paper-intervals-study",
    "ekg-rhythm-recognition-study",
    "ekg-prep-artifacts-study",
)
CCMA_DECK_SLUGS: tuple[str, ...] = (
    "ccma-patient-rights-hipaa-study",
    "ccma-legal-concepts-consent-study",
    "ccma-infection-mental-health-study",
    "ccma-body-systems-care-study",
)
DECK_SLUGS: tuple[str, ...] = EKG_DECK_SLUGS + CCMA_DECK_SLUGS

_DIFFICULTY_CYCLE = ("beginner",) * 3 + ("intermediate",) * 4 + ("advanced",) * 3


@cache
def load_deck(slug: str) -> dict:
    """Return the parsed deck: title, categories, guide sections, and cards."""
    return json.loads((_DECK_DIR / f"{slug}.json").read_text(encoding="utf-8"))


def _facts() -> list[dict]:
    out: list[dict] = []
    for slug in DECK_SLUGS:
        for i, card in enumerate(load_deck(slug)["cards"]):
            out.append(
                fact(
                    slug,
                    card["t"],
                    card["qd"],
                    card["qw"],
                    card["e"],
                    [card["u"]],
                    _DIFFICULTY_CYCLE[i % len(_DIFFICULTY_CYCLE)],
                )
            )
    return out


FACTS: list[dict] = _facts()
