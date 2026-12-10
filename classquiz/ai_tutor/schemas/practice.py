# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Difficulty = Literal["beginner", "intermediate", "advanced"]
QuestionFormat = Literal["multiple_choice", "true_false", "short_answer"]


class GeneratedQuestion(BaseModel):
    """Strict shape for one model-generated question (validated before anything is stored)."""

    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)

    question: str = Field(min_length=10, max_length=1200)
    choices: list[str] = Field(default_factory=list, max_length=6)
    correct_answer: str = Field(min_length=1, max_length=500)
    explanation: str = Field(min_length=20, max_length=3000)
    incorrect_explanations: dict[str, str] = Field(default_factory=dict)
    difficulty: Difficulty = "intermediate"
    references: list[str] = Field(default_factory=list, max_length=6)


class GeneratedBatch(BaseModel):
    model_config = ConfigDict(extra="ignore")
    questions: list[GeneratedQuestion] = Field(min_length=1, max_length=15)


class VerifierVerdict(BaseModel):
    model_config = ConfigDict(extra="ignore")
    answer: str = ""
    ambiguous: bool = False
    supported_by_sources: bool = True
    issues: list[str] = Field(default_factory=list)


class VerifierBatch(BaseModel):
    model_config = ConfigDict(extra="ignore")
    verdicts: list[VerifierVerdict]


class PracticeGenerateIn(BaseModel):
    certification_slug: str | None = Field(default=None, max_length=64)
    topic_slug: str | None = Field(default=None, max_length=96)
    difficulty: Difficulty = "intermediate"
    count: int = Field(default=5, ge=1, le=10)
    question_format: QuestionFormat = "multiple_choice"
    focus: str | None = Field(default=None, max_length=200, description="Optional concept to focus on")


class PracticeSubmitIn(BaseModel):
    answers: list[str | None] = Field(max_length=15)


GENERATION_JSON_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["questions"],
    "properties": {
        "questions": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": [
                    "question",
                    "choices",
                    "correct_answer",
                    "explanation",
                    "incorrect_explanations",
                    "difficulty",
                    "references",
                ],
                "properties": {
                    "question": {"type": "string"},
                    "choices": {"type": "array", "items": {"type": "string"}},
                    "correct_answer": {"type": "string"},
                    "explanation": {"type": "string"},
                    "incorrect_explanations": {
                        "type": "object",
                        "additionalProperties": {"type": "string"},
                    },
                    "difficulty": {"type": "string", "enum": ["beginner", "intermediate", "advanced"]},
                    "references": {"type": "array", "items": {"type": "string"}},
                },
            },
        }
    },
}
