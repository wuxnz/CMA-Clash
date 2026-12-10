# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

from __future__ import annotations

import uuid
from typing import Literal

from pydantic import BaseModel, Field

from classquiz.ai_tutor.schemas.context import ContextRequest

TutoringMode = Literal["explain", "socratic", "quiz_me", "quick_review"]
ExplanationAction = Literal[
    "explain_correct", "explain_mine", "explain_all", "teach_concept", "similar_question", "hint"
]


class ConversationCreate(BaseModel):
    title: str | None = Field(default=None, max_length=200)
    context: ContextRequest = Field(default_factory=ContextRequest)
    tutoring_mode: TutoringMode = "explain"


class ConversationUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    tutoring_mode: TutoringMode | None = None


class ConversationOut(BaseModel):
    id: uuid.UUID
    title: str
    context_type: str
    tutoring_mode: str
    certification_id: uuid.UUID | None
    topic_id: uuid.UUID | None
    created_at: str | None
    updated_at: str | None
    context: dict | None = None


class MessageIn(BaseModel):
    content: str = Field(default="", max_length=4000)
    action: ExplanationAction | None = None
    mode: TutoringMode | None = None
    stream: bool = True
    # True when the student is in voice conversation and the reply will be spoken aloud.
    voice: bool = False


class RegenerateIn(BaseModel):
    stream: bool = True
    voice: bool = False


class FeedbackIn(BaseModel):
    message_id: uuid.UUID
    rating: Literal[1, -1]
    reason: Literal["incorrect", "unclear", "unhelpful", "unsafe", "conflicts_with_answer_key", "other"] | None = None
    comment: str | None = Field(default=None, max_length=2000)


class PreferencesIn(BaseModel):
    preferred_tutoring_mode: TutoringMode | None = None
    explanation_complexity: Literal["simple", "standard", "advanced"] | None = None
    personalization_enabled: bool | None = None
