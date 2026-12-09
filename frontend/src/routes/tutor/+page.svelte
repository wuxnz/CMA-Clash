<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { browser } from '$app/environment';
	import { page } from '$app/state';
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { navbarVisible } from '$lib/stores.svelte';
	import TutorPanel from '$lib/components/ai-tutor/TutorPanel.svelte';
	import {
		STUDY_CARD_KEY,
		type ContextType,
		type ExplanationAction,
		type StudyCard,
		type TutorContextRequest
	} from '$lib/ai-tutor/api';

	navbarVisible.visible = true;

	const params = page.url.searchParams;
	const conversationId = params.get('conversation');

	function readContext(): TutorContextRequest | null {
		const type = params.get('context_type') as ContextType | null;
		const topic = params.get('topic_slug') ?? undefined;
		const cert = params.get('certification_slug') ?? undefined;
		if (!type && !topic && !cert) return null;
		const index = params.get('question_index');
		const answer = params.get('student_answer');
		const ctx: TutorContextRequest = {
			context_type: type ?? (topic ? 'topic' : 'certification'),
			topic_slug: topic,
			certification_slug: cert,
			quiz_id: params.get('quiz_id') ?? undefined,
			game_pin: params.get('game_pin') ?? undefined,
			practice_id: params.get('practice_id') ?? undefined,
			question_index: index !== null ? Number(index) : undefined,
			student_answer:
				answer !== null ? (/^\d+$/.test(answer) ? Number(answer) : answer) : undefined
		};
		if (params.get('card') && browser) {
			try {
				const raw = sessionStorage.getItem(STUDY_CARD_KEY);
				if (raw) ctx.study_card = JSON.parse(raw) as StudyCard;
			} catch {
				/* ignore */
			}
		}
		return ctx;
	}

	const initialContext = conversationId ? null : readContext();

	function onConversationChange(id: string | null) {
		if (!browser) return;
		const url = id ? `/tutor?conversation=${id}` : '/tutor';
		if (page.url.pathname + page.url.search !== url) {
			goto(resolve(url as '/tutor'), { replaceState: true, keepFocus: true, noScroll: true });
		}
	}
</script>

<svelte:head>
	<title>CMA Clash: AI Tutor</title>
</svelte:head>

<div class="max-w-6xl mx-auto w-full px-4 py-6 flex flex-col h-[calc(100dvh-4.5rem)] min-h-[32rem]">
	<div class="flex flex-wrap items-end justify-between gap-3 mb-4">
		<div>
			<p class="eyebrow">Study</p>
			<h1 class="text-2xl sm:text-3xl font-semibold text-ink tracking-tight">AI Tutor</h1>
		</div>
		<a class="btn btn-secondary btn-sm w-auto" href={resolve('/tutor/practice')}
			>Generate practice questions</a
		>
	</div>
	{#if browser}
		<div class="flex-1 min-h-0">
			<TutorPanel
				{initialContext}
				initialConversationId={conversationId}
				initialPrompt={params.get('prompt')}
				initialAction={params.get('action') as ExplanationAction | null}
				{onConversationChange}
			/>
		</div>
	{/if}
</div>
