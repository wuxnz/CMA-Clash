// SPDX-FileCopyrightText: 2026 CMA Clash contributors
//
// SPDX-License-Identifier: MPL-2.0

import { describe, expect, it } from 'vitest';
import { readSse } from './api';

function streamOf(chunks: string[]): Response {
	const encoder = new TextEncoder();
	const body = new ReadableStream({
		start(controller) {
			for (const c of chunks) controller.enqueue(encoder.encode(c));
			controller.close();
		}
	});
	return new Response(body, { headers: { 'content-type': 'text/event-stream' } });
}

describe('readSse', () => {
	it('dispatches events split across network chunks', async () => {
		const events = [
			{ type: 'status', code: 'searching_internal', label: 'Searching study materials' },
			{ type: 'delta', text: 'Blood cultures ' },
			{ type: 'delta', text: 'first [S1].' },
			{
				type: 'done',
				message: {
					id: 'm1',
					role: 'assistant',
					content: 'x',
					status: 'complete',
					citations: []
				}
			}
		];
		const raw = events.map((e) => `event: ${e.type}\ndata: ${JSON.stringify(e)}\n\n`).join('');
		const res = streamOf([raw.slice(0, 37), raw.slice(37, 120), raw.slice(120)]);
		const seen: string[] = [];
		let text = '';
		let done = '';
		await readSse(res, {
			onStatus: (label) => seen.push(label),
			onDelta: (t) => (text += t),
			onDone: (m) => (done = m.id)
		});
		expect(seen).toEqual(['Searching study materials']);
		expect(text).toBe('Blood cultures first [S1].');
		expect(done).toBe('m1');
	});

	it('reports error events', async () => {
		const res = streamOf([
			`data: ${JSON.stringify({ type: 'error', code: 'ai_daily_limit', message: 'limit' })}\n\n`
		]);
		let code = '';
		await readSse(res, { onError: (c) => (code = c) });
		expect(code).toBe('ai_daily_limit');
	});
});
