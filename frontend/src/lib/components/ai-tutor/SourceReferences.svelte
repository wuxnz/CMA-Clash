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
	let open = $state(false);

	const TYPE_LABELS: Record<string, string> = {
		question_explanation: 'CMA Clash explanation',
		question_reference: 'Question reference',
		quiz_question: 'CMA Clash question bank',
		study_guide: 'Study guide',
		knowledge: 'Study document',
		external: 'External reference'
	};
</script>

{#if citations.length}
	<div class="mt-2">
		<button
			type="button"
			class="text-xs text-ink-subtle hover:text-ink underline-offset-4 hover:underline"
			aria-expanded={open}
			onclick={() => (open = !open)}
		>
			{citations.length}
			{citations.length === 1 ? 'source' : 'sources'}
		</button>
		{#if open}
			<ol class="mt-2 space-y-1.5 text-sm border-l border-line pl-3">
				{#each citations as c (c.marker)}
					<li id="{idPrefix}-{c.marker}" class="scroll-mt-24">
						<span class="font-mono text-xs text-primary mr-1">{c.marker.slice(1)}</span>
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
						<span class="text-xs text-ink-subtle">
							· {TYPE_LABELS[c.source_type] ?? c.source_type}</span
						>
					</li>
				{/each}
			</ol>
		{/if}
	</div>
{/if}
