<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { Copy, Check, Volume2, Square, RefreshCw, ThumbsUp, ThumbsDown } from '@lucide/svelte';
	import type { Citation, TutorMessage } from '$lib/ai-tutor/api';
	import { renderTutorMarkdown } from '$lib/ai-tutor/markdown';
	import SourceReferences from './SourceReferences.svelte';

	interface Props {
		message: TutorMessage;
		streaming?: boolean;
		canRegenerate?: boolean;
		canSpeak?: boolean;
		speaking?: boolean;
		onRegenerate?: () => void;
		onSpeak?: () => void;
		onFeedback?: (_rating: 1 | -1, _reason?: string) => void;
	}

	let {
		message,
		streaming = false,
		canRegenerate = false,
		canSpeak = false,
		speaking = false,
		onRegenerate,
		onSpeak,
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
	const saved = $derived(!message.id.startsWith('local-'));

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
		{ id: 'conflicts_with_answer_key', label: 'Disagrees with the answer key' },
		{ id: 'other', label: 'Other' }
	];

	const iconBtn =
		'inline-flex items-center justify-center w-8 h-8 text-ink-subtle hover:text-ink hover:bg-elevated transition';
</script>

{#if message.role === 'user'}
	<div class="flex justify-end">
		<div class="max-w-[85%] bg-elevated text-ink px-4 py-2.5 whitespace-pre-wrap break-words">
			{message.content}
		</div>
	</div>
{:else}
	<article class="group" aria-busy={streaming}>
		<div
			class="prose prose-sm sm:prose-base max-w-none text-ink prose-headings:text-ink prose-strong:text-ink prose-a:text-primary dark:prose-invert tutor-prose"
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
		{#if !streaming && message.content}
			<SourceReferences citations={message.citations ?? []} {idPrefix} />
			<div class="mt-1 -ml-2 flex items-center text-ink-subtle">
				<button type="button" class={iconBtn} onclick={copy} aria-label="Copy" title="Copy">
					{#if copied}<Check size={16} />{:else}<Copy size={16} />{/if}
				</button>
				{#if canSpeak}
					<button
						type="button"
						class="{iconBtn} {speaking ? 'text-primary' : ''}"
						onclick={() => onSpeak?.()}
						aria-label={speaking ? 'Stop reading' : 'Read aloud'}
						title={speaking ? 'Stop reading' : 'Read aloud'}
					>
						{#if speaking}<Square size={15} />{:else}<Volume2 size={16} />{/if}
					</button>
				{/if}
				{#if canRegenerate}
					<button
						type="button"
						class={iconBtn}
						onclick={() => onRegenerate?.()}
						aria-label="Regenerate"
						title="Regenerate"><RefreshCw size={15} /></button
					>
				{/if}
				{#if onFeedback && saved}
					<button
						type="button"
						class="{iconBtn} {rated === 1 ? 'text-success' : ''}"
						aria-pressed={rated === 1}
						aria-label="Helpful"
						title="Helpful"
						onclick={() => rate(1)}><ThumbsUp size={15} /></button
					>
					<button
						type="button"
						class="{iconBtn} {rated === -1 ? 'text-danger' : ''}"
						aria-pressed={rated === -1}
						aria-expanded={showReasons}
						aria-label="Not helpful"
						title="Not helpful"
						onclick={() => (showReasons = !showReasons)}
						><ThumbsDown size={15} /></button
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
