# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""External, approved medical education sources.

* MedlinePlus Health Topics web service (U.S. National Library of Medicine, public domain summaries).
* NCBI Bookshelf via E-utilities (titles and links to open-access textbooks such as StatPearls).

Results are cached in Redis and returned as untrusted ``Source`` records with
retrieval timestamps. They are reference material only; their text can never
change system instructions.
"""

from __future__ import annotations

import html
import logging
import re
import xml.etree.ElementTree as ET

import httpx

from classquiz.ai_tutor.retrieval.cache import EXTERNAL_TTL_SEC, cache_get, cache_set
from classquiz.ai_tutor.retrieval.sources import Source

LOGGER = logging.getLogger(__name__)

MEDLINEPLUS_URL = "https://wsearch.nlm.nih.gov/ws/query"
EUTILS_SEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
EUTILS_SUMMARY = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
TIMEOUT = httpx.Timeout(6.0, connect=4.0)
_TAG = re.compile(r"<[^>]+>")


def _clean(text: str | None) -> str:
    return re.sub(r"\s+", " ", html.unescape(_TAG.sub(" ", text or ""))).strip()


def _client(transport: httpx.AsyncBaseTransport | None = None) -> httpx.AsyncClient:
    return httpx.AsyncClient(timeout=TIMEOUT, transport=transport, headers={"User-Agent": "cma-clash-tutor/1.0"})


async def search_medlineplus(query: str, limit: int = 3, transport=None) -> list[Source]:
    cache_key = {"q": query.lower().strip(), "n": limit}
    cached = await cache_get("medlineplus", cache_key)
    if cached is not None:
        return [Source.from_dict(d) for d in cached]
    params = {"db": "healthTopics", "term": query, "retmax": str(limit)}
    try:
        async with _client(transport) as client:
            resp = await client.get(MEDLINEPLUS_URL, params=params)
        resp.raise_for_status()
        root = ET.fromstring(resp.text)
    except (httpx.HTTPError, ET.ParseError) as exc:
        LOGGER.info("MedlinePlus search failed: %s", exc)
        return []
    sources: list[Source] = []
    for doc in root.iter("document"):
        url = doc.get("url")
        fields = {c.get("name"): _clean("".join(c.itertext())) for c in doc.findall("content")}
        title = fields.get("title") or "MedlinePlus"
        summary = fields.get("FullSummary") or fields.get("snippet") or ""
        if not url or not url.startswith("https://"):
            continue
        sources.append(
            Source(
                source_type="external",
                source_id=f"medlineplus:{url}",
                title=title,
                snippet=summary[:1500],
                url=url,
                publisher="MedlinePlus (U.S. National Library of Medicine)",
                untrusted=True,
                score=1.0,
            )
        )
        if len(sources) >= limit:
            break
    await cache_set("medlineplus", cache_key, [s.to_dict() for s in sources], EXTERNAL_TTL_SEC)
    return sources


async def search_ncbi_bookshelf(query: str, limit: int = 3, transport=None) -> list[Source]:
    cache_key = {"q": query.lower().strip(), "n": limit}
    cached = await cache_get("ncbi_bookshelf", cache_key)
    if cached is not None:
        return [Source.from_dict(d) for d in cached]
    try:
        async with _client(transport) as client:
            search = await client.get(
                EUTILS_SEARCH, params={"db": "books", "term": query, "retmode": "json", "retmax": str(limit)}
            )
            search.raise_for_status()
            ids = (search.json().get("esearchresult") or {}).get("idlist") or []
            if not ids:
                return []
            summary = await client.get(EUTILS_SUMMARY, params={"db": "books", "id": ",".join(ids), "retmode": "json"})
            summary.raise_for_status()
            result = summary.json().get("result") or {}
    except (httpx.HTTPError, ValueError) as exc:
        LOGGER.info("NCBI Bookshelf search failed: %s", exc)
        return []
    sources: list[Source] = []
    for uid in result.get("uids") or ids:
        item = result.get(uid) or {}
        accession = item.get("accessionid") or item.get("rid")
        title = _clean(item.get("title"))
        if not accession or not title:
            continue
        book = _clean(item.get("booktitle") or item.get("book"))
        sources.append(
            Source(
                source_type="external",
                source_id=f"ncbi_bookshelf:{accession}",
                title=title,
                snippet=f"{title}. {book}".strip(". "),
                url=f"https://www.ncbi.nlm.nih.gov/books/{accession}/",
                publisher="NCBI Bookshelf",
                section=book or None,
                untrusted=True,
                score=0.8,
            )
        )
    await cache_set("ncbi_bookshelf", cache_key, [s.to_dict() for s in sources], EXTERNAL_TTL_SEC)
    return sources


EXTERNAL_SEARCHERS = {
    "medlineplus": search_medlineplus,
    "ncbi_bookshelf": search_ncbi_bookshelf,
}


async def search_external(query: str, approved: list[str], limit: int = 3) -> list[Source]:
    out: list[Source] = []
    for name in approved:
        searcher = EXTERNAL_SEARCHERS.get(name)
        if searcher is None:
            continue
        out.extend(await searcher(query, limit=limit))
        if len(out) >= limit:
            break
    return out[:limit]
