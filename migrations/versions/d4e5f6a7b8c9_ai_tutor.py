# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""AI tutor: conversations, messages, citations, feedback, practice, usage, knowledge base

Revision ID: d4e5f6a7b8c9
Revises: c3d4e5f6a7b8
Create Date: 2026-12-09 12:00:00.000000

"""

from alembic import op
import sqlalchemy as sa
import ormar

revision = "d4e5f6a7b8c9"
down_revision = "c3d4e5f6a7b8"
branch_labels = None
depends_on = None


def _uuid():
    return ormar.fields.sqlalchemy_uuid.CHAR(32)


def upgrade() -> None:
    op.create_table(
        "ai_conversations",
        sa.Column("id", _uuid(), nullable=False),
        sa.Column("user_id", _uuid(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=True),
        sa.Column("certification_id", _uuid(), nullable=True),
        sa.Column("topic_id", _uuid(), nullable=True),
        sa.Column("context_type", sa.String(length=32), nullable=True),
        sa.Column("context_reference_id", sa.String(length=128), nullable=True),
        sa.Column("context_data", sa.JSON(), nullable=True),
        sa.Column("tutoring_mode", sa.String(length=32), nullable=True),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("summarized_message_count", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_ai_conversations_user_id", "ai_conversations", ["user_id"])
    op.create_index("ix_ai_conversations_updated_at", "ai_conversations", ["updated_at"])
    op.create_index("ix_ai_conversations_topic_id", "ai_conversations", ["topic_id"])

    op.create_table(
        "ai_messages",
        sa.Column("id", _uuid(), nullable=False),
        sa.Column("conversation", _uuid(), nullable=True),
        sa.Column("role", sa.String(length=16), nullable=False),
        sa.Column("content", sa.Text(), nullable=True),
        sa.Column("model", sa.String(length=128), nullable=True),
        sa.Column("provider", sa.String(length=32), nullable=True),
        sa.Column("input_tokens", sa.Integer(), nullable=True),
        sa.Column("output_tokens", sa.Integer(), nullable=True),
        sa.Column("status", sa.String(length=16), nullable=True),
        sa.Column("meta", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["conversation"], ["ai_conversations.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_ai_messages_conversation", "ai_messages", ["conversation", "created_at"])

    op.create_table(
        "ai_message_citations",
        sa.Column("id", _uuid(), nullable=False),
        sa.Column("message", _uuid(), nullable=True),
        sa.Column("marker", sa.String(length=8), nullable=False),
        sa.Column("source_type", sa.String(length=32), nullable=False),
        sa.Column("source_id", sa.String(length=200), nullable=False),
        sa.Column("source_title", sa.String(length=300), nullable=False),
        sa.Column("section", sa.String(length=300), nullable=True),
        sa.Column("page_number", sa.Integer(), nullable=True),
        sa.Column("source_url", sa.Text(), nullable=True),
        sa.Column("snippet", sa.Text(), nullable=True),
        sa.Column("retrieved_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["message"], ["ai_messages.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_ai_message_citations_message", "ai_message_citations", ["message"])

    op.create_table(
        "ai_message_feedback",
        sa.Column("id", _uuid(), nullable=False),
        sa.Column("user_id", _uuid(), nullable=False),
        sa.Column("conversation_id", _uuid(), nullable=False),
        sa.Column("message_id", _uuid(), nullable=False),
        sa.Column("rating", sa.SmallInteger(), nullable=False),
        sa.Column("reason", sa.String(length=32), nullable=True),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("reviewed", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_ai_message_feedback_user_id", "ai_message_feedback", ["user_id"])

    op.create_table(
        "ai_student_preferences",
        sa.Column("id", _uuid(), nullable=False),
        sa.Column("user_id", _uuid(), nullable=False),
        sa.Column("preferred_tutoring_mode", sa.String(length=32), nullable=True),
        sa.Column("explanation_complexity", sa.String(length=32), nullable=True),
        sa.Column("personalization_enabled", sa.Boolean(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )

    op.create_table(
        "ai_generated_practice",
        sa.Column("id", _uuid(), nullable=False),
        sa.Column("user_id", _uuid(), nullable=False),
        sa.Column("certification_id", _uuid(), nullable=True),
        sa.Column("topic_id", _uuid(), nullable=True),
        sa.Column("difficulty", sa.String(length=32), nullable=True),
        sa.Column("question_format", sa.String(length=32), nullable=True),
        sa.Column("question_data", sa.JSON(), nullable=True),
        sa.Column("validation_status", sa.String(length=32), nullable=True),
        sa.Column("validation_report", sa.JSON(), nullable=True),
        sa.Column("submitted_answers", sa.JSON(), nullable=True),
        sa.Column("score_correct", sa.Integer(), nullable=True),
        sa.Column("score_total", sa.Integer(), nullable=True),
        sa.Column("xp_awarded", sa.Integer(), nullable=True),
        sa.Column("submitted_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_ai_generated_practice_user_id", "ai_generated_practice", ["user_id", "created_at"])
    op.create_index("ix_ai_generated_practice_topic_id", "ai_generated_practice", ["topic_id"])

    op.create_table(
        "ai_usage",
        sa.Column("id", _uuid(), nullable=False),
        sa.Column("user_id", _uuid(), nullable=True),
        sa.Column("conversation_id", _uuid(), nullable=True),
        sa.Column("purpose", sa.String(length=32), nullable=True),
        sa.Column("provider", sa.String(length=32), nullable=False),
        sa.Column("model", sa.String(length=128), nullable=False),
        sa.Column("input_tokens", sa.Integer(), nullable=True),
        sa.Column("output_tokens", sa.Integer(), nullable=True),
        sa.Column("cached_tokens", sa.Integer(), nullable=True),
        sa.Column("estimated_cost", sa.Float(), nullable=True),
        sa.Column("latency_ms", sa.Integer(), nullable=True),
        sa.Column("first_token_ms", sa.Integer(), nullable=True),
        sa.Column("status", sa.String(length=16), nullable=True),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_ai_usage_user_id_created_at", "ai_usage", ["user_id", "created_at"])
    op.create_index("ix_ai_usage_created_at", "ai_usage", ["created_at"])

    op.create_table(
        "ai_discrepancy_flags",
        sa.Column("id", _uuid(), nullable=False),
        sa.Column("quiz_id", _uuid(), nullable=True),
        sa.Column("question_index", sa.Integer(), nullable=True),
        sa.Column("reported_by", _uuid(), nullable=True),
        sa.Column("source", sa.String(length=16), nullable=True),
        sa.Column("message_id", _uuid(), nullable=True),
        sa.Column("details", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=True),
        sa.Column("resolution_note", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_ai_discrepancy_flags_status", "ai_discrepancy_flags", ["status"])

    op.create_table(
        "knowledge_documents",
        sa.Column("id", _uuid(), nullable=False),
        sa.Column("title", sa.String(length=300), nullable=False),
        sa.Column("source", sa.String(length=200), nullable=False),
        sa.Column("source_url", sa.Text(), nullable=True),
        sa.Column("license", sa.String(length=200), nullable=True),
        sa.Column("version", sa.String(length=64), nullable=True),
        sa.Column("certification_id", _uuid(), nullable=True),
        sa.Column("topic_id", _uuid(), nullable=True),
        sa.Column("verification_status", sa.String(length=16), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "knowledge_chunks",
        sa.Column("id", _uuid(), nullable=False),
        sa.Column("document", _uuid(), nullable=True),
        sa.Column("position", sa.Integer(), nullable=True),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("embedding", sa.JSON(), nullable=True),
        sa.Column("section", sa.String(length=300), nullable=True),
        sa.Column("page_number", sa.Integer(), nullable=True),
        sa.Column("meta", sa.JSON(), nullable=True),
        sa.ForeignKeyConstraint(["document"], ["knowledge_documents.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_knowledge_chunks_document", "knowledge_chunks", ["document"])


def downgrade() -> None:
    op.drop_index("ix_knowledge_chunks_document", table_name="knowledge_chunks")
    op.drop_table("knowledge_chunks")
    op.drop_table("knowledge_documents")
    op.drop_index("ix_ai_discrepancy_flags_status", table_name="ai_discrepancy_flags")
    op.drop_table("ai_discrepancy_flags")
    op.drop_index("ix_ai_usage_created_at", table_name="ai_usage")
    op.drop_index("ix_ai_usage_user_id_created_at", table_name="ai_usage")
    op.drop_table("ai_usage")
    op.drop_index("ix_ai_generated_practice_topic_id", table_name="ai_generated_practice")
    op.drop_index("ix_ai_generated_practice_user_id", table_name="ai_generated_practice")
    op.drop_table("ai_generated_practice")
    op.drop_table("ai_student_preferences")
    op.drop_index("ix_ai_message_feedback_user_id", table_name="ai_message_feedback")
    op.drop_table("ai_message_feedback")
    op.drop_index("ix_ai_message_citations_message", table_name="ai_message_citations")
    op.drop_table("ai_message_citations")
    op.drop_index("ix_ai_messages_conversation", table_name="ai_messages")
    op.drop_table("ai_messages")
    op.drop_index("ix_ai_conversations_topic_id", table_name="ai_conversations")
    op.drop_index("ix_ai_conversations_updated_at", table_name="ai_conversations")
    op.drop_index("ix_ai_conversations_user_id", table_name="ai_conversations")
    op.drop_table("ai_conversations")
