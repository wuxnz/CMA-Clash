# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Lexical relevance scoring and medical query expansion.

This is deliberately small: Meilisearch does the heavy lexical lifting for the
question bank, and this module ranks merged candidates from several sources on a
common scale. Embedding-based retrieval can replace ``score`` later without
changing callers.
"""

from __future__ import annotations

import math
import re

_TOKEN = re.compile(r"[a-z0-9]+(?:[-'][a-z0-9]+)*")

STOPWORDS = frozenset(
    """a an and are as at be by can could do does for from had has have how i if in into is it its me my
    of on or our should so than that the their them then there these they this to was we were what when
    where which while who why will with would you your about explain tell please help understand question
    answer correct wrong mean means""".split()
)

# Common allied-health abbreviations and synonyms (both directions are added).
SYNONYMS: dict[str, list[str]] = {
    "ekg": ["ecg", "electrocardiogram"],
    "ecg": ["ekg", "electrocardiogram"],
    "bp": ["blood pressure"],
    "hr": ["heart rate", "pulse"],
    "mi": ["myocardial infarction", "heart attack"],
    "afib": ["atrial fibrillation"],
    "vfib": ["ventricular fibrillation"],
    "vtach": ["ventricular tachycardia"],
    "cpr": ["cardiopulmonary resuscitation"],
    "bls": ["basic life support"],
    "aed": ["automated external defibrillator"],
    "ppe": ["personal protective equipment"],
    "hipaa": ["privacy", "protected health information"],
    "phi": ["protected health information"],
    "osha": ["occupational safety"],
    "cdc": ["centers for disease control"],
    "ccma": ["certified clinical medical assistant"],
    "venipuncture": ["blood draw", "phlebotomy"],
    "phlebotomy": ["venipuncture", "blood draw"],
    "order": ["sequence"],
    "draw": ["collection"],
    "edta": ["lavender", "purple top"],
    "lavender": ["edta"],
    "sst": ["serum separator", "gold top"],
    "heparin": ["green top"],
    "citrate": ["light blue", "sodium citrate"],
    "hypertension": ["high blood pressure"],
    "hypotension": ["low blood pressure"],
    "tachycardia": ["fast heart rate"],
    "bradycardia": ["slow heart rate"],
    "pvc": ["premature ventricular contraction"],
    "copd": ["chronic obstructive pulmonary disease"],
    "dm": ["diabetes mellitus"],
    "a1c": ["hemoglobin a1c", "glycated hemoglobin"],
    "bmi": ["body mass index"],
    "iv": ["intravenous"],
    "im": ["intramuscular"],
    "subq": ["subcutaneous"],
    "sc": ["subcutaneous"],
    "prn": ["as needed"],
    "npo": ["nothing by mouth"],
}


def tokenize(text: str) -> list[str]:
    return [t for t in _TOKEN.findall((text or "").lower()) if t not in STOPWORDS and len(t) > 1]


def expand_query(query: str) -> list[str]:
    """Query terms plus synonym expansions (lightweight semantic query expansion)."""
    terms = tokenize(query)
    expanded = list(dict.fromkeys(terms))
    for term in terms:
        for syn in SYNONYMS.get(term, []):
            for t in tokenize(syn):
                if t not in expanded:
                    expanded.append(t)
    return expanded


def lexical_score(query_terms: list[str], text: str, title: str = "") -> float:
    """Saturating term-frequency score with a title boost. 0 = no overlap."""
    if not query_terms:
        return 0.0
    body = tokenize(text)
    if not body and not title:
        return 0.0
    counts: dict[str, int] = {}
    for tok in body:
        counts[tok] = counts.get(tok, 0) + 1
    title_terms = set(tokenize(title))
    length_norm = 1.0 / (1.0 + math.log1p(max(1, len(body)) / 80.0))
    score = 0.0
    matched = 0
    for i, term in enumerate(query_terms):
        weight = 1.0 if i < 12 else 0.5  # expansion terms (appended later) weigh less
        tf = counts.get(term, 0)
        if tf or term in title_terms:
            matched += 1
        score += weight * (tf / (tf + 1.2)) * length_norm
        if term in title_terms:
            score += weight * 0.8
    coverage = matched / len(query_terms)
    return round(score * (0.5 + coverage), 4)


def rerank(query: str, items: list, text_of, title_of=lambda _x: "") -> list:
    terms = expand_query(query)
    scored = [(lexical_score(terms, text_of(item), title_of(item)), idx, item) for idx, item in enumerate(items)]
    scored.sort(key=lambda row: (-row[0], row[1]))
    return [(score, item) for score, _idx, item in scored]
