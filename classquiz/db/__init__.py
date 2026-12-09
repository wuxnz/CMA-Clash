# SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
#
# SPDX-License-Identifier: MPL-2.0


from urllib.parse import parse_qs, urlsplit

import databases
import sqlalchemy

from classquiz.config import settings

settings = settings()

# libpq/asyncpg SSL modes. Managed Postgres (Neon, Supabase, RDS, ...) requires one of the stricter ones.
_SSL_MODES = {"disable", "allow", "prefer", "require", "verify-ca", "verify-full"}


def async_connect_options(db_url: object) -> dict:
    """Connection options the async driver needs but can't read from the URL.

    `databases` passes only host, port, user, password and database to asyncpg and ignores
    standard query options such as `sslmode=require`, so hosted databases that require TLS
    would be reached without it. Alembic (psycopg2/libpq) reads the same URL natively.
    """
    query = parse_qs(urlsplit(str(db_url)).query)
    mode = (query.get("sslmode") or [""])[0].lower()
    if mode in _SSL_MODES and mode != "disable":
        return {"ssl": mode}
    return {}


database = databases.Database(str(settings.db_url), **async_connect_options(settings.db_url))
metadata = sqlalchemy.MetaData()
