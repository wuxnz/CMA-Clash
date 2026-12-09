<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import DOMPurify from 'dompurify';
	import type { ContextSummary, ExplanationAction } from '$lib/ai-tutor/api';

	interface Props {
		context: ContextSummary;
		disabled?: boolean;
		onAction: (_action: ExplanationAction, _label: string) => void;
	}

	let { context, disabled = false, onAction }: Props = $props();

	const actions = $derived.by(() => {
		if (context.protected) return [{ id: 'hint' as const, label: 'Give me a hint' }];
		const list: { id: ExplanationAction; label: string }[] = [];
		if (context.question?.has_student_answer)
			list.push({ id: 'explain_mine', label: 'Why was I wrong?' });
		list.push(
			{ id: 'explain_correct', label: 'Explain the answer' },
			{ id: 'teach_concept', label: 'Teach me the concept' },
			{ id: 'similar_question', label: 'Try a similar question' }
		);
		return list;
	});

	const html = $derived(
		DOMPurify.sanitize(context.question?.text ?? '', {
			ALLOWED_TAGS: ['b', 'strong', 'i', 'em', 'sub', 'sup', 'mark', 'small']
		})
	);
</script>

<section class="border-l-2 border-primary pl-4" aria-label="Question you're asking about">
	<p class="text-xs text-ink-subtle">
		{context.protected ? 'Live question · hints only' : 'About this question'}{context.topic
			? ` · ${context.topic.name}`
			: ''}
	</p>
	{#if html}
		<p class="text-ink mt-1 leading-snug line-clamp-3">
			<!-- Quiz HTML is limited to inline formatting tags by DOMPurify. -->
			<!-- eslint-disable-next-line svelte/no-at-html-tags -->
			{@html html}
		</p>
	{/if}
	{#if context.protected}
		<p class="text-xs text-ink-muted mt-1">
			Full explanations unlock when the question closes.
		</p>
	{/if}
	<div class="mt-3 flex gap-2 overflow-x-auto overlay-scroll sm:flex-wrap pb-1">
		{#each actions as a (a.id)}
			<button
				type="button"
				class="chip min-h-9 text-xs"
				{disabled}
				onclick={() => onAction(a.id, a.label)}>{a.label}</button
			>
		{/each}
	</div>
</section>
