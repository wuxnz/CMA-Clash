# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""AI tutor API, mounted at ``/api/v1/clash/ai``."""

from fastapi import APIRouter

from classquiz.ai_tutor.api import admin, chat, conversations, feedback, learning_profile, practice, voice

router = APIRouter()
router.include_router(learning_profile.router)
router.include_router(conversations.router)
router.include_router(chat.router)
router.include_router(feedback.router)
router.include_router(practice.router)
router.include_router(voice.router)
router.include_router(admin.router)
