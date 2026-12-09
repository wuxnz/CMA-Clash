# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

from __future__ import annotations

import uuid
from typing import Literal

from pydantic import BaseModel, Field

ContextType = Literal[
    "general",
    "certification",
    "topic",
    "quiz",
    "quiz_question",
    "game_question",
    "practice",
    "study_card",
]


class StudyCardInput(BaseModel):
    """A question from a static, client-side study bank (already fully visible to the student).

    Treated as student-provided text, never as an authoritative answer key.
    """

    question: str = Field(max_length=2000)
    choices: list[str] = Field(default_factory=list, max_length=8)
    correct_answer: str | None = Field(default=None, max_length=500)
    explanation: str | None = Field(default=None, max_length=3000)
    source_title: str | None = Field(default=None, max_length=200)
    source_url: str | None = Field(default=None, max_length=500)
    category: str | None = Field(default=None, max_length=200)


class ContextRequest(BaseModel):
    """References only. The server loads and authorizes all content itself."""

    context_type: ContextType = "general"
    certification_slug: str | None = Field(default=None, max_length=64)
    topic_slug: str | None = Field(default=None, max_length=96)
    quiz_id: uuid.UUID | None = None
    question_index: int | None = Field(default=None, ge=0, le=5000)
    game_pin: str | None = Field(default=None, max_length=16)
    practice_id: uuid.UUID | None = None
    # The student's own answer: a choice index or the choice text. Validated against the choices.
    student_answer: int | str | None = None
    study_card: StudyCardInput | None = None
