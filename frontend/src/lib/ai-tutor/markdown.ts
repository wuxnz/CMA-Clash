// SPDX-FileCopyrightText: 2026 CMA Clash contributors
//
// SPDX-License-Identifier: MPL-2.0

import DOMPurify from 'dompurify';
import { marked } from 'marked';

// Leading whitespace is consumed so the marker sits right after the word (and leaves no gap when hidden).
const MARKER = /\s*\[(S\d{1,2}(?:\s*,\s*S\d{1,2})*)\]/g;

/**
 * Render tutor Markdown to sanitized HTML. Citation markers like [S1] become small
 * buttons that point at the source list; only markers present in `known` are linked.
 */
export function renderTutorMarkdown(text: string, known: Set<string>, idPrefix: string): string {
	const withMarkers = (text || '').replace(MARKER, (_m, group: string) => {
		const parts = group
			.split(',')
			.map((s) => s.trim())
			.map((marker) =>
				known.has(marker)
					? `<a href="#${idPrefix}-${marker}" class="tutor-cite" data-marker="${marker}">${marker.slice(1)}</a>`
					: ''
			)
			.filter(Boolean);
		return parts.length ? `<sup class="tutor-cite-group">${parts.join('')}</sup>` : '';
	});
	const html = marked.parse(withMarkers, { async: false, gfm: true, breaks: false }) as string;
	const clean = DOMPurify.sanitize(html, {
		ALLOWED_ATTR: ['href', 'class', 'data-marker', 'title'],
		FORBID_TAGS: ['img', 'iframe', 'style', 'script', 'form', 'input']
	});
	// Links written by the model are not verified sources: show their text, not a clickable URL.
	// Verified links appear only in the source list, which comes from retrieved records.
	return clean.replace(/<a href="(?!#)[^"]*"[^>]*>(.*?)<\/a>/gs, '$1');
}
