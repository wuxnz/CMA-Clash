<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { Citation, TutorMessage } from '$lib/ai-tutor/api';
	import { renderTutorMarkdown } from '$lib/ai-tutor/markdown';
	import SourceReferences from './SourceReferences.svelte';

	interface Props {
		message: TutorMessage;
		streaming?: boolean;
		canRegenerate?: boolean;
		onRegenerate?: () => void;
		onFeedback?: (_rating: 1 | -1, _reason?: string) => void;
	}

	let {
		message,
		streaming = false,
		canRegenerate = false,
		onRegenerate,
		onFeedback
	}: Props = $props();

	let copied = $state(false);
	let rated = $state<0 | 1 | -1>(0);
	let showReasons = $state(false);

	const idPrefix = $derived(`m-${message.id}`);
	const known = $derived(new Set((message.citations ?? []).map((c: Citation) => c.marker)));
	const html = $derived(
		message.role === 'assistant' ? renderTutorMarkdown(message.content, known, idPrefix) : ''
	);

	async function copy() {
		try {
			await navigator.clipboard.writeText(message.content);
			copied = true;
			setTimeout(() => (copied = false), 1500);
		} catch {
			/* clipboard blocked */
		}
	}

	function rate(value: 1 | -1, reason?: string) {
		rated = value;
		showReasons = false;
		onFeedback?.(value, reason);
	}

	const REASONS = [
		{ id: 'incorrect', label: 'Incorrect' },
		{ id: 'unclear', label: 'Unclear' },
		{ id: 'conflicts_with_answer_key', label: 'Conflicts with the answer key' },
		{ id: 'unsafe', label: 'Unsafe' },
		{ id: 'other', label: 'Other' }
	];
</script>

{#if message.role === 'user'}
	<div class="flex justify-end">
		<div
			class="max-w-[85%] bg-primary-soft text-ink px-4 py-2.5 whitespace-pre-wrap break-words"
		>
			{message.content}
		</div>
	</div>
{:else}
	<article class="max-w-full" aria-busy={streaming}>
		<div
			class="prose prose-sm max-w-none text-ink prose-headings:text-ink prose-strong:text-ink prose-a:text-primary dark:prose-invert tutor-prose"
		>
			<!-- Sanitized with DOMPurify in renderTutorMarkdown. -->
			<!-- eslint-disable-next-line svelte/no-at-html-tags -->
			{@html html}
			{#if streaming}<span
					class="inline-block w-2 h-4 align-middle bg-primary animate-pulse"
					aria-hidden="true"
				></span>{/if}
		</div>
		{#if message.status === 'cancelled'}
			<p class="text-xs text-ink-subtle mt-1">Stopped.</p>
		{/if}
		{#if !streaming}
			<SourceReferences citations={message.citations ?? []} {idPrefix} />
			<div class="mt-2 flex flex-wrap items-center gap-1 text-xs text-ink-subtle">
				<button type="button" class="px-2 py-1 hover:text-ink" onclick={copy}
					>{copied ? 'Copied' : 'Copy'}</button
				>
				{#if canRegenerate}
					<button
						type="button"
						class="px-2 py-1 hover:text-ink"
						onclick={() => onRegenerate?.()}>Regenerate</button
					>
				{/if}
				{#if onFeedback && !message.id.startsWith('local-')}
					<button
						type="button"
						class="px-2 py-1 hover:text-ink {rated === 1 ? 'text-success' : ''}"
						aria-pressed={rated === 1}
						onclick={() => rate(1)}>Helpful</button
					>
					<button
						type="button"
						class="px-2 py-1 hover:text-ink {rated === -1 ? 'text-danger' : ''}"
						aria-pressed={rated === -1}
						aria-expanded={showReasons}
						onclick={() => (showReasons = !showReasons)}>Not helpful</button
					>
				{/if}
			</div>
			{#if showReasons}
				<div class="mt-1 flex flex-wrap gap-1" role="group" aria-label="What was wrong?">
					{#each REASONS as r (r.id)}
						<button
							type="button"
							class="chip min-h-8 text-xs"
							onclick={() => rate(-1, r.id)}>{r.label}</button
						>
					{/each}
				</div>
			{/if}
		{/if}
	</article>
{/if}

<style>
	:global(.tutor-prose .tutor-cite) {
		display: inline-block;
		min-width: 1.1rem;
		margin-left: 0.15rem;
		padding: 0 0.25rem;
		font-size: 0.65rem;
		line-height: 1rem;
		text-align: center;
		text-decoration: none;
		color: var(--color-primary);
		border: 1px solid var(--color-line);
	}
	:global(.tutor-prose .tutor-cite:hover) {
		border-color: var(--color-primary);
	}
</style>
