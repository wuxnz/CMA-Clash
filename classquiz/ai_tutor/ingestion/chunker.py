# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Split documents into retrieval chunks that keep their section heading."""

from __future__ import annotations

import re
from dataclasses import dataclass

_HEADING_LINE = re.compile(r"^(#{1,4})\s+(.+)$")


@dataclass
class Chunk:
    content: str
    section: str | None
    position: int


def chunk_text(text: str, max_chars: int = 1200, overlap: int = 150) -> list[Chunk]:
    sections: list[tuple[str | None, list[str]]] = [(None, [])]
    for line in text.split("\n"):
        match = _HEADING_LINE.match(line.strip())
        if match:
            sections.append((match.group(2).strip()[:300], []))
        else:
            sections[-1][1].append(line)
    chunks: list[Chunk] = []
    for section, lines in sections:
        body = "\n".join(lines).strip()
        if not body:
            continue
        paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]
        current = ""
        for para in paragraphs:
            while len(para) > max_chars:
                head, para = para[:max_chars], para[max_chars - overlap :]
                if current:
                    chunks.append(Chunk(current, section, len(chunks)))
                    current = ""
                chunks.append(Chunk(head, section, len(chunks)))
            if current and len(current) + len(para) + 2 > max_chars:
                chunks.append(Chunk(current, section, len(chunks)))
                current = current[-overlap:] + "\n\n" + para if overlap else para
            else:
                current = f"{current}\n\n{para}" if current else para
        if current:
            chunks.append(Chunk(current, section, len(chunks)))
    return chunks
