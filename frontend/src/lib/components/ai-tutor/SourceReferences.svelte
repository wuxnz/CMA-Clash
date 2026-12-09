<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { Citation } from '$lib/ai-tutor/api';

	interface Props {
		citations: Citation[];
		idPrefix: string;
	}

	let { citations, idPrefix }: Props = $props();

	const TYPE_LABELS: Record<string, string> = {
		question_explanation: 'CMA Clash explanation',
		question_reference: 'Question reference',
		quiz_question: 'CMA Clash question bank',
		study_guide: 'Study guide',
		knowledge: 'Approved study document',
		external: 'External reference'
	};

	function retrieved(at: string | null): string {
		if (!at) return '';
		const d = new Date(at);
		return Number.isNaN(d.getTime()) ? '' : d.toLocaleDateString();
	}
</script>

{#if citations.length}
	<details class="mt-3 border-t border-line pt-2 text-sm group" open={citations.length <= 3}>
		<summary
			class="cursor-pointer select-none text-xs font-mono uppercase tracking-[0.14em] text-ink-subtle"
		>
			Sources ({citations.length})
		</summary>
		<ol class="mt-2 space-y-2">
			{#each citations as c (c.marker)}
				<li id="{idPrefix}-{c.marker}" class="flex gap-2 scroll-mt-24">
					<span class="shrink-0 font-mono text-xs text-primary mt-0.5"
						>{c.marker.slice(1)}</span
					>
					<div class="min-w-0">
						{#if c.url}
							<!-- External source URL from a retrieved record, not an app route. -->
							<!-- eslint-disable svelte/no-navigation-without-resolve -->
							<a
								href={c.url}
								target="_blank"
								rel="noopener noreferrer"
								class="text-ink underline underline-offset-4 hover:text-primary break-words"
								>{c.title}</a
							>
							<!-- eslint-enable svelte/no-navigation-without-resolve -->
						{:else}
							<span class="text-ink break-words">{c.title}</span>
						{/if}
						<p class="text-xs text-ink-subtle">
							{TYPE_LABELS[c.source_type] ?? c.source_type}{#if c.section}
								· {c.section}{/if}{#if c.page_number}
								· p. {c.page_number}{/if}{#if retrieved(c.retrieved_at)}
								· retrieved {retrieved(c.retrieved_at)}{/if}
						</p>
						{#if c.snippet}
							<p class="text-xs text-ink-muted mt-1 line-clamp-3">{c.snippet}</p>
						{/if}
					</div>
				</li>
			{/each}
		</ol>
	</details>
{/if}
