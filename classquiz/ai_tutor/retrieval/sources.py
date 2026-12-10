# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""A retrieved, citable source record. Citations shown to students come only from these."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone


def utcnow_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


@dataclass
class Source:
    source_type: str  # question_explanation | question_reference | quiz_question | study_guide | knowledge | external
    source_id: str
    title: str
    snippet: str = ""
    url: str | None = None
    section: str | None = None
    page_number: int | None = None
    publisher: str | None = None
    score: float = 0.0
    retrieved_at: str = field(default_factory=utcnow_iso)
    marker: str = ""
    # Internal fields (never shown to the model as instructions).
    untrusted: bool = False

    def key(self) -> tuple[str, str]:
        return (self.source_type, self.source_id)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Source":
        allowed = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in data.items() if k in allowed})

    def public(self) -> dict:
        return {
            "marker": self.marker,
            "source_type": self.source_type,
            "source_id": self.source_id,
            "title": self.title,
            "url": self.url,
            "section": self.section,
            "page_number": self.page_number,
            "publisher": self.publisher,
            "snippet": self.snippet[:400],
            "retrieved_at": self.retrieved_at,
        }
