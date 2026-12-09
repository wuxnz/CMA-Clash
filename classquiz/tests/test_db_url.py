# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

from classquiz.db import async_connect_options

NEON = "postgresql://user:pw@ep-example-123.c-12.us-east-1.aws.neon.tech/neondb"


def test_sslmode_is_passed_to_the_async_driver():
    assert async_connect_options(f"{NEON}?sslmode=require") == {"ssl": "require"}
    assert async_connect_options(f"{NEON}?channel_binding=require&sslmode=require") == {"ssl": "require"}
    assert async_connect_options(f"{NEON}?sslmode=verify-full") == {"ssl": "verify-full"}


def test_local_urls_are_unchanged():
    assert async_connect_options("postgresql://postgres:pw@localhost:5432/classquiz") == {}
    assert async_connect_options("postgresql://postgres:pw@db/classquiz?sslmode=disable") == {}
    assert async_connect_options("postgresql://postgres:pw@db/classquiz?sslmode=bogus") == {}
