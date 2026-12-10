# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Persistence for the AI tutor (classquiz.ai_tutor).

User-owned rows store a plain ``user_id`` UUID, like the gamification tables,
and are removed by ``classquiz.services.user_deletion``. Ownership is always
enforced in the API layer by filtering on the authenticated user's id.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum

import ormar
from ormar import ReferentialAction

from . import database, metadata


def _now() -> datetime:
    return datetime.now()


class AIContextType(str, Enum):
    GENERAL = "general"
    CERTIFICATION = "certification"
    TOPIC = "topic"
    QUIZ = "quiz"
    QUIZ_QUESTION = "quiz_question"
    GAME_QUESTION = "game_question"
    PRACTICE = "practice"


class AIConversation(ormar.Model):
    id: uuid.UUID = ormar.UUID(primary_key=True, default=uuid.uuid4)
    user_id: uuid.UUID = ormar.UUID(index=True)
    title: str = ormar.String(max_length=200, default="New conversation")
    certification_id: uuid.UUID | None = ormar.UUID(nullable=True, default=None)
    topic_id: uuid.UUID | None = ormar.UUID(nullable=True, default=None)
    context_type: str = ormar.String(max_length=32, default=AIContextType.GENERAL.value)
    # Server-side context reference: quiz id, topic id, game pin, ... (never an answer key).
    context_reference_id: str | None = ormar.String(max_length=128, nullable=True, default=None)
    context_data: dict | None = ormar.JSON(nullable=True, default=None)
    tutoring_mode: str = ormar.String(max_length=32, default="explain")
    summary: str | None = ormar.Text(nullable=True, default=None)
    summarized_message_count: int = ormar.Integer(default=0)
    created_at: datetime = ormar.DateTime(default=_now)
    updated_at: datetime = ormar.DateTime(default=_now, index=True)

    ormar_config = ormar.OrmarConfig(tablename="ai_conversations", metadata=metadata, database=database)


class AIMessage(ormar.Model):
    id: uuid.UUID = ormar.UUID(primary_key=True, default=uuid.uuid4)
    conversation: AIConversation | None = ormar.ForeignKey(
        AIConversation, ondelete=ReferentialAction.CASCADE, related_name="messages"
    )
    role: str = ormar.String(max_length=16)
    content: str = ormar.Text(default="")
    model: str | None = ormar.String(max_length=128, nullable=True, default=None)
    provider: str | None = ormar.String(max_length=32, nullable=True, default=None)
    input_tokens: int = ormar.Integer(default=0)
    output_tokens: int = ormar.Integer(default=0)
    status: str = ormar.String(max_length=16, default="complete")
    # Tool names used, retrieval stats, safety flags. Never hidden prompts or reasoning.
    meta: dict | None = ormar.JSON(nullable=True, default=None)
    created_at: datetime = ormar.DateTime(default=_now)

    ormar_config = ormar.OrmarConfig(tablename="ai_messages", metadata=metadata, database=database)


class AIMessageCitation(ormar.Model):
    id: uuid.UUID = ormar.UUID(primary_key=True, default=uuid.uuid4)
    message: AIMessage | None = ormar.ForeignKey(
        AIMessage, ondelete=ReferentialAction.CASCADE, related_name="citations"
    )
    marker: str = ormar.String(max_length=8)
    source_type: str = ormar.String(max_length=32)
    source_id: str = ormar.String(max_length=200)
    source_title: str = ormar.String(max_length=300)
    section: str | None = ormar.String(max_length=300, nullable=True, default=None)
    page_number: int | None = ormar.Integer(nullable=True, default=None)
    source_url: str | None = ormar.Text(nullable=True, default=None)
    snippet: str | None = ormar.Text(nullable=True, default=None)
    retrieved_at: datetime = ormar.DateTime(default=_now)

    ormar_config = ormar.OrmarConfig(tablename="ai_message_citations", metadata=metadata, database=database)


class AIMessageFeedback(ormar.Model):
    id: uuid.UUID = ormar.UUID(primary_key=True, default=uuid.uuid4)
    user_id: uuid.UUID = ormar.UUID(index=True)
    conversation_id: uuid.UUID = ormar.UUID()
    message_id: uuid.UUID = ormar.UUID()
    rating: int = ormar.SmallInteger()  # 1 = helpful, -1 = not helpful
    reason: str | None = ormar.String(max_length=32, nullable=True, default=None)
    comment: str | None = ormar.Text(nullable=True, default=None)
    reviewed: bool = ormar.Boolean(default=False)
    created_at: datetime = ormar.DateTime(default=_now)

    ormar_config = ormar.OrmarConfig(tablename="ai_message_feedback", metadata=metadata, database=database)


class AIStudentPreference(ormar.Model):
    id: uuid.UUID = ormar.UUID(primary_key=True, default=uuid.uuid4)
    user_id: uuid.UUID = ormar.UUID(unique=True)
    preferred_tutoring_mode: str = ormar.String(max_length=32, default="explain")
    explanation_complexity: str = ormar.String(max_length=32, default="standard")
    personalization_enabled: bool = ormar.Boolean(default=True)
    updated_at: datetime = ormar.DateTime(default=_now)

    ormar_config = ormar.OrmarConfig(tablename="ai_student_preferences", metadata=metadata, database=database)


class AIGeneratedPractice(ormar.Model):
    """A private, AI-generated practice session. Never part of shared quizzes or live games."""

    id: uuid.UUID = ormar.UUID(primary_key=True, default=uuid.uuid4)
    user_id: uuid.UUID = ormar.UUID(index=True)
    certification_id: uuid.UUID | None = ormar.UUID(nullable=True, default=None)
    topic_id: uuid.UUID | None = ormar.UUID(nullable=True, default=None)
    difficulty: str = ormar.String(max_length=32, default="intermediate")
    question_format: str = ormar.String(max_length=32, default="multiple_choice")
    question_data: list = ormar.JSON(default=list)
    validation_status: str = ormar.String(max_length=32, default="pending")
    validation_report: dict | None = ormar.JSON(nullable=True, default=None)
    submitted_answers: list | None = ormar.JSON(nullable=True, default=None)
    score_correct: int | None = ormar.Integer(nullable=True, default=None)
    score_total: int | None = ormar.Integer(nullable=True, default=None)
    xp_awarded: int = ormar.Integer(default=0)
    submitted_at: datetime | None = ormar.DateTime(nullable=True, default=None)
    created_at: datetime = ormar.DateTime(default=_now)

    ormar_config = ormar.OrmarConfig(tablename="ai_generated_practice", metadata=metadata, database=database)


class AIUsage(ormar.Model):
    id: uuid.UUID = ormar.UUID(primary_key=True, default=uuid.uuid4)
    user_id: uuid.UUID | None = ormar.UUID(nullable=True, default=None, index=True)
    conversation_id: uuid.UUID | None = ormar.UUID(nullable=True, default=None)
    purpose: str = ormar.String(max_length=32, default="chat")
    provider: str = ormar.String(max_length=32)
    model: str = ormar.String(max_length=128)
    input_tokens: int = ormar.Integer(default=0)
    output_tokens: int = ormar.Integer(default=0)
    cached_tokens: int = ormar.Integer(default=0)
    estimated_cost: float = ormar.Float(default=0.0)
    latency_ms: int = ormar.Integer(default=0)
    first_token_ms: int | None = ormar.Integer(nullable=True, default=None)
    status: str = ormar.String(max_length=16, default="ok")
    error: str | None = ormar.Text(nullable=True, default=None)
    created_at: datetime = ormar.DateTime(default=_now, index=True)

    ormar_config = ormar.OrmarConfig(tablename="ai_usage", metadata=metadata, database=database)


class AIDiscrepancyFlag(ormar.Model):
    """A possible conflict between a question's answer key/explanation and the tutor or a reference."""

    id: uuid.UUID = ormar.UUID(primary_key=True, default=uuid.uuid4)
    quiz_id: uuid.UUID | None = ormar.UUID(nullable=True, default=None)
    question_index: int | None = ormar.Integer(nullable=True, default=None)
    reported_by: uuid.UUID | None = ormar.UUID(nullable=True, default=None)
    source: str = ormar.String(max_length=16, default="model")  # model | student
    message_id: uuid.UUID | None = ormar.UUID(nullable=True, default=None)
    details: str = ormar.Text()
    status: str = ormar.String(max_length=16, default="open")  # open | resolved | dismissed
    resolution_note: str | None = ormar.Text(nullable=True, default=None)
    created_at: datetime = ormar.DateTime(default=_now)

    ormar_config = ormar.OrmarConfig(tablename="ai_discrepancy_flags", metadata=metadata, database=database)


class KnowledgeDocument(ormar.Model):
    id: uuid.UUID = ormar.UUID(primary_key=True, default=uuid.uuid4)
    title: str = ormar.String(max_length=300)
    source: str = ormar.String(max_length=200)
    source_url: str | None = ormar.Text(nullable=True, default=None)
    license: str | None = ormar.String(max_length=200, nullable=True, default=None)
    version: str | None = ormar.String(max_length=64, nullable=True, default=None)
    certification_id: uuid.UUID | None = ormar.UUID(nullable=True, default=None)
    topic_id: uuid.UUID | None = ormar.UUID(nullable=True, default=None)
    # Only "approved" documents are retrievable by the tutor.
    verification_status: str = ormar.String(max_length=16, default="pending")
    updated_at: datetime = ormar.DateTime(default=_now)

    ormar_config = ormar.OrmarConfig(tablename="knowledge_documents", metadata=metadata, database=database)


class KnowledgeChunk(ormar.Model):
    id: uuid.UUID = ormar.UUID(primary_key=True, default=uuid.uuid4)
    document: KnowledgeDocument | None = ormar.ForeignKey(
        KnowledgeDocument, ondelete=ReferentialAction.CASCADE, related_name="chunks"
    )
    position: int = ormar.Integer(default=0)
    content: str = ormar.Text()
    # Optional embedding (list of floats). Lexical search is used unless embeddings are configured.
    embedding: list | None = ormar.JSON(nullable=True, default=None)
    section: str | None = ormar.String(max_length=300, nullable=True, default=None)
    page_number: int | None = ormar.Integer(nullable=True, default=None)
    meta: dict | None = ormar.JSON(nullable=True, default=None)

    ormar_config = ormar.OrmarConfig(tablename="knowledge_chunks", metadata=metadata, database=database)
