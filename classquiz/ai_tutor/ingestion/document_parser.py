# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Turn uploaded study documents (plain text, Markdown, HTML) into clean text with section headings."""

from __future__ import annotations

import html
import re

_SCRIPT = re.compile(r"<(script|style)[^>]*>.*?</\1>", re.IGNORECASE | re.DOTALL)
_HEADING = re.compile(r"<h([1-4])[^>]*>(.*?)</h\1>", re.IGNORECASE | re.DOTALL)
_BLOCK = re.compile(r"</?(p|div|li|br|tr|section|article)[^>]*>", re.IGNORECASE)
_TAG = re.compile(r"<[^>]+>")


def parse_document(content: str, content_type: str = "text/markdown") -> str:
    text = content or ""
    if "html" in content_type:
        text = _SCRIPT.sub(" ", text)
        text = _HEADING.sub(lambda m: "\n\n" + "#" * int(m.group(1)) + " " + _TAG.sub("", m.group(2)) + "\n\n", text)
        text = _BLOCK.sub("\n", text)
        text = html.unescape(_TAG.sub("", text))
    text = text.replace("\r\n", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
