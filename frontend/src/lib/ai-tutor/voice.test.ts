// SPDX-FileCopyrightText: 2026 CMA Clash contributors
//
// SPDX-License-Identifier: MPL-2.0

import { describe, expect, it } from 'vitest';
import { SentenceChunker, speakableText } from './voice';

function stream(text: string, step = 7) {
	const chunker = new SentenceChunker();
	const out: string[] = [];
	for (let i = 0; i < text.length; i += step) out.push(...chunker.push(text.slice(i, i + step)));
	out.push(...chunker.flush());
	return out;
}

describe('SentenceChunker', () => {
	it('releases the first sentence early so speech can start', () => {
		const chunker = new SentenceChunker();
		expect(chunker.push('Blood cultures are drawn first')).toEqual([]);
		expect(chunker.push(' [S1]. Then come the')).toEqual(['Blood cultures are drawn first.']);
	});

	it('groups later sentences and keeps all the text, without markdown or citations', () => {
		const md =
			'**Blood cultures** go first [S1]. They must stay sterile. Next comes the light blue citrate tube, ' +
			'then serum tubes, then heparin [S2]. EDTA and gray tops come last because their additives ' +
			'could contaminate other tubes. Want to try a practice question?';
		const chunks = stream(md);
		expect(chunks[0]).toBe('Blood cultures go first.');
		expect(chunks.length).toBeGreaterThan(1);
		expect(chunks.length).toBeLessThan(5);
		const joined = chunks.join(' ');
		expect(joined).not.toMatch(/\[S\d|\*\*/);
		expect(joined).toContain('Want to try a practice question?');
	});

	it('speaks list items as separate phrases', () => {
		const chunks = stream('The order is:\n- blood cultures\n- light blue\n- red\n');
		expect(chunks.join(' ')).toBe('The order is: blood cultures. light blue. red.');
	});

	it('splits very long sentences at a comma or space', () => {
		const long = 'word, '.repeat(120);
		const chunks = stream(long, 50);
		expect(chunks.every((c) => c.length <= 400)).toBe(true);
	});
});

describe('speakableText', () => {
	it('drops links, code and headings', () => {
		expect(speakableText('## Tip\nSee [CLSI](https://clsi.org) and `EDTA`.')).toBe(
			'Tip. See CLSI and EDTA.'
		);
	});
});

describe('SentenceChunker eager mode', () => {
	it('releases a short sentence early when playback is about to run dry', () => {
		const c = new SentenceChunker();
		expect(c.push('Blood cultures are drawn first. ')).toEqual([
			'Blood cultures are drawn first.'
		]);
		expect(c.push('They stay sterile. ')).toEqual([]);
		expect(c.push('Next', true)).toEqual(['They stay sterile.']);
	});
});
