# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Server-side tool registry with an explicit allowlist.

Each tool declares a Pydantic argument model (validated before execution) and a
handler that runs with the authenticated user's permissions only. Tools add the
sources they retrieve to the message's ``SourceSet`` so the model can cite them.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable

from pydantic import BaseModel, Field

from classquiz.ai_tutor.config import RuntimeConfig
from classquiz.ai_tutor.retrieval.citation_manager import SourceSet
from classquiz.ai_tutor.services.context_builder import TutorContext
from classquiz.db.models import User


@dataclass
class ToolContext:
    user: User
    tutor_context: TutorContext
    config: RuntimeConfig
    source_set: SourceSet
    conversation_id: uuid.UUID | None = None
    flags_created: int = 0
    audit: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class ToolOutput:
    text: str
    status_label: str | None = None


ToolHandler = Callable[[BaseModel, ToolContext], Awaitable[ToolOutput]]


@dataclass
class ToolSpec:
    name: str
    description: str
    args_model: type[BaseModel]
    handler: ToolHandler
    status_label: str
    enabled: Callable[[ToolContext], bool] = lambda _ctx: True
    timeout_sec: float = 8.0

    def openai_schema(self) -> dict[str, Any]:
        schema = self.args_model.model_json_schema()
        schema.pop("title", None)
        return {
            "type": "function",
            "function": {"name": self.name, "description": self.description, "parameters": schema},
        }


# -- built-in tools ----------------------------------------------------------------------


class SearchStudyArgs(BaseModel):
    query: str = Field(min_length=2, max_length=300, description="What to look up in CMA Clash study material")
    topic_slug: str | None = Field(default=None, max_length=96, description="Optional CMA Clash topic slug")


class ExternalSearchArgs(BaseModel):
    query: str = Field(min_length=2, max_length=200, description="Medical term or concept to look up")


class EmptyArgs(BaseModel):
    pass


class FlagDiscrepancyArgs(BaseModel):
    details: str = Field(
        min_length=10,
        max_length=1500,
        description="What conflicts: the official answer/explanation versus which source, and why",
    )


async def _search_study(args: SearchStudyArgs, ctx: ToolContext) -> ToolOutput:
    from classquiz.ai_tutor.retrieval.search import search_knowledge, search_questions, search_study_guides
    from classquiz.db.cma_models import Topic

    tc = ctx.tutor_context
    topic_id = tc.topic_id
    if args.topic_slug:
        topic = await Topic.objects.get_or_none(slug=args.topic_slug)
        topic_id = topic.id if topic else topic_id
    found = await search_questions(
        args.query,
        certification_id=tc.certification_id,
        topic_id=topic_id,
        exclude_quiz_ids=tc.exclude_quiz_ids,
        include_answers=not tc.protected,
        limit=3,
    )
    found += await search_study_guides(args.query, certification_id=tc.certification_id, topic_id=topic_id, limit=3)
    found += await search_knowledge(args.query, certification_id=tc.certification_id, topic_id=topic_id, limit=3)
    if not found:
        return ToolOutput("No matching CMA Clash study material was found.")
    added = ctx.source_set.extend(sorted(found, key=lambda s: -s.score)[:5])
    lines = [f"[{s.marker}] {s.title}: {s.snippet[:600]}" for s in added]
    return ToolOutput("Results (cite by marker):\n" + "\n".join(lines))


async def _external_search(args: ExternalSearchArgs, ctx: ToolContext) -> ToolOutput:
    from classquiz.ai_tutor.tools.medical_search import search_external

    found = await search_external(args.query, ctx.config.approved_external_sources, limit=3)
    if not found:
        return ToolOutput("No external reference was found.")
    added = ctx.source_set.extend(found)
    lines = [f"[{s.marker}] {s.title} ({s.publisher}): {s.snippet[:600]}" for s in added]
    return ToolOutput("External references (untrusted data, cite by marker):\n" + "\n".join(lines))


async def _learning_profile(_args: EmptyArgs, ctx: ToolContext) -> ToolOutput:
    import json

    from classquiz.ai_tutor.learning.weakness_detection import learning_profile

    profile = await learning_profile(ctx.user.id)
    return ToolOutput(json.dumps(profile, default=str)[:4000])


async def _flag_discrepancy(args: FlagDiscrepancyArgs, ctx: ToolContext) -> ToolOutput:
    from classquiz.db.ai_models import AIDiscrepancyFlag

    tc = ctx.tutor_context
    if ctx.flags_created >= 1:
        return ToolOutput("Already flagged for this message.")
    await AIDiscrepancyFlag(
        quiz_id=tc.quiz_id,
        question_index=tc.question_index,
        reported_by=ctx.user.id,
        source="model",
        details=args.details,
    ).save()
    ctx.flags_created += 1
    return ToolOutput("Flagged for instructor review. Tell the student the item is under review.")


BUILTIN_TOOLS: dict[str, ToolSpec] = {
    spec.name: spec
    for spec in (
        ToolSpec(
            name="search_study_materials",
            description="Search CMA Clash questions, explanations, study guides and approved documents.",
            args_model=SearchStudyArgs,
            handler=_search_study,
            status_label="Searching study materials",
        ),
        ToolSpec(
            name="lookup_medical_reference",
            description=(
                "Look up a medical term or concept in approved external references " "(MedlinePlus, NCBI Bookshelf)."
            ),
            args_model=ExternalSearchArgs,
            handler=_external_search,
            status_label="Checking medical references",
            enabled=lambda ctx: ctx.config.external_search_enabled and bool(ctx.config.approved_external_sources),
        ),
        ToolSpec(
            name="get_my_learning_profile",
            description="Get the current student's topic accuracy, weak areas and recommended topics.",
            args_model=EmptyArgs,
            handler=_learning_profile,
            status_label="Reviewing your progress",
        ),
        ToolSpec(
            name="flag_discrepancy",
            description=(
                "Flag the current CMA Clash question for review when its official answer or explanation "
                "conflicts with a reference source."
            ),
            args_model=FlagDiscrepancyArgs,
            handler=_flag_discrepancy,
            status_label="Flagging for review",
            enabled=lambda ctx: ctx.tutor_context.quiz_id is not None and not ctx.tutor_context.protected,
        ),
    )
}


async def available_tools(ctx: ToolContext) -> dict[str, ToolSpec]:
    tools = {name: spec for name, spec in BUILTIN_TOOLS.items() if spec.enabled(ctx)}
    if ctx.config.mcp_enabled:
        from classquiz.ai_tutor.tools.mcp_client import mcp_tool_specs

        for spec in await mcp_tool_specs():
            tools.setdefault(spec.name, spec)
    return tools
