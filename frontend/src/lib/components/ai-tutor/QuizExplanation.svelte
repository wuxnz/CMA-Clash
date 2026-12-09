<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import DOMPurify from 'dompurify';
	import type { ContextSummary, ExplanationAction } from '$lib/ai-tutor/api';

	interface Props {
		context: ContextSummary;
		actions: { id: ExplanationAction; label: string }[];
		hasStudentAnswer: boolean;
		disabled?: boolean;
		onAction: (_action: ExplanationAction) => void;
	}

	let { context, actions, hasStudentAnswer, disabled = false, onAction }: Props = $props();

	const visible = $derived(
		context.protected
			? [{ id: 'hint' as ExplanationAction, label: 'Give me a hint' }]
			: actions.filter((a) => a.id !== 'explain_mine' || hasStudentAnswer)
	);
</script>

<section class="border border-line bg-paper p-4" aria-label="Question context">
	<p class="eyebrow">
		{[context.protected ? 'Live question · hints only' : 'Question', context.topic?.name]
			.filter(Boolean)
			.join(' · ')}
	</p>
	{#if context.question?.text}
		<p class="font-display text-ink mt-2 leading-snug">
			<!-- Quiz HTML is limited to inline formatting tags by DOMPurify. -->
			<!-- eslint-disable-next-line svelte/no-at-html-tags -->
			{@html DOMPurify.sanitize(context.question.text, {
				ALLOWED_TAGS: ['b', 'strong', 'i', 'em', 'sub', 'sup', 'mark', 'small']
			})}
		</p>
	{/if}
	{#if context.protected}
		<p class="text-xs text-ink-muted mt-2">
			This question is still open, so the tutor can only give a hint. Full explanations unlock
			when it closes.
		</p>
	{/if}
	<div class="mt-3 flex gap-2 overflow-x-auto overlay-scroll sm:flex-wrap -mx-1 px-1">
		{#each visible as a (a.id)}
			<button
				type="button"
				class="chip min-h-9 text-xs"
				{disabled}
				onclick={() => onAction(a.id)}>{a.label}</button
			>
		{/each}
	</div>
</section>
