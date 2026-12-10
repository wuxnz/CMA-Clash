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
	let expanded = $state(false);

	const TYPE_LABELS: Record<string, string> = {
		question_explanation: 'CMA Clash explanation',
		question_reference: 'Question reference',
		quiz_question: 'CMA Clash question bank',
		study_guide: 'Study guide',
		knowledge: 'Study document',
		external: 'External reference'
	};
	const VISIBLE = 3;
	const shown = $derived(expanded ? citations : citations.slice(0, VISIBLE));
</script>

{#if citations.length}
	<div class="mt-3 border-t border-line pt-2">
		<p class="text-[11px] uppercase tracking-[0.14em] text-ink-subtle mb-1">Sources</p>
		<ol class="space-y-1 text-sm">
			{#each shown as c (c.marker)}
				<li id="{idPrefix}-{c.marker}" class="scroll-mt-24 flex gap-2 min-w-0">
					<span class="font-mono text-xs text-primary mt-0.5 shrink-0"
						>{c.marker.slice(1)}</span
					>
					<span class="min-w-0">
						{#if c.url}
							<!-- External source URL from a retrieved record, not an app route. -->
							<!-- eslint-disable svelte/no-navigation-without-resolve -->
							<a
								href={c.url}
								target="_blank"
								rel="noopener noreferrer"
								class="text-ink underline underline-offset-4 decoration-line hover:text-primary hover:decoration-primary break-words"
								>{c.title}</a
							>
							<!-- eslint-enable svelte/no-navigation-without-resolve -->
						{:else}
							<span class="text-ink break-words">{c.title}</span>
						{/if}
						<span class="text-xs text-ink-subtle">
							· {TYPE_LABELS[c.source_type] ?? c.source_type}</span
						>
					</span>
				</li>
			{/each}
		</ol>
		{#if citations.length > VISIBLE}
			<button
				type="button"
				class="mt-1 text-xs text-ink-subtle hover:text-ink"
				aria-expanded={expanded}
				onclick={() => (expanded = !expanded)}
			>
				{expanded ? 'Show fewer' : `Show ${citations.length - VISIBLE} more`}
			</button>
		{/if}
	</div>
{/if}
