<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { resolve } from '$app/paths';
	import Footer from '$lib/footer.svelte';
	import { navbarVisible } from '$lib/stores.svelte';
	import Button from '$lib/ui/Button.svelte';
	import type { QuizBrowseItem, StudyBlock, Topic } from '$lib/cma/client';
	import { onMount } from 'svelte';
	import { page } from '$app/state';
	import { goto } from '$app/navigation';
	import { createBattle } from '$lib/cma/client';
	import { setBattleHostSecret } from '$lib/cma/battle-guest';
	import StartGamePopup from '$lib/dashboard/start_game.svelte';
	import QuestionCountPicker from '$lib/quiz/QuestionCountPicker.svelte';
	import AskTutorLink from '$lib/components/ai-tutor/AskTutorLink.svelte';
	import { STUDY_DECK_INDEX, studyDeckPracticePath } from '$lib/study/source-study-deck-index';

	navbarVisible.visible = true;

	const slug = $derived(page.params.topic_slug);

	let topic = $state<Topic | null>(null);
	let quizzes = $state<QuizBrowseItem[]>([]);
	let loading = $state(true);
	let notFound = $state(false);

	const blocks = $derived((topic?.study_content ?? []) as StudyBlock[]);

	// Practice tests that belong to a study guide, keyed by topic slug.
	const PRACTICE_TESTS: Record<string, { href: string; label: string }> = {
		'ccma-diabetes': { href: '/practice-test/diabetes', label: 'Diabetes and insulin practice test' },
		'diabetes-study-guide': { href: '/practice-test/diabetes', label: 'Diabetes and insulin practice test' },
		'diabetes-test-2nd-half': {
			href: '/practice-test/diabetes-test-2nd-half',
			label: 'Diabetes Test 2nd Half practice test'
		},
		'diabetes-test-1st-half': {
			href: '/practice-test/diabetes-test-1st-half',
			label: 'Diabetes Test 1st Half practice test'
		},
		'phlebotomy-test-study': {
			href: '/practice-test/phlebotomy-test-study',
			label: 'Phlebotomy Test Study Guide practice test'
		},
		'teas-test-study': {
			href: '/practice-test/teas-test-study',
			label: 'TEAS Test Study Guide practice test'
		},
		...Object.fromEntries(
			STUDY_DECK_INDEX.map((deck) => [deck.slug, { href: studyDeckPracticePath(deck.slug), label: `${deck.title} practice test` }])
		)
	};
	const practiceTest = $derived(PRACTICE_TESTS[slug] ?? null);

	// These study guide quizzes can be played as a battle or a match.
	const GAME_TOPICS = ['diabetes-study-guide', 'diabetes-test-2nd-half', 'diabetes-test-1st-half', 'phlebotomy-test-study', 'teas-test-study', ...STUDY_DECK_INDEX.map((deck) => deck.slug)];
	const gameQuiz = $derived(GAME_TOPICS.includes(slug) ? (quizzes[0] ?? null) : null);
	let startGame = $state<string | null>(null);
	let battleStarting = $state(false);
	// Fewest questions a battle can use; the server enforces the same minimum.
	const MIN_QUESTIONS = 8;
	let battleQuestionCount = $state(MIN_QUESTIONS);

	$effect(() => {
		if (gameQuiz) battleQuestionCount = Math.max(MIN_QUESTIONS, Math.min(gameQuiz.question_count, gameQuiz.questions_per_game ?? 10));
	});
	let battleError = $state('');

	async function startBattle(quizId: string) {
		if (battleStarting) return;
		battleStarting = true;
		battleError = '';
		const result = await createBattle(quizId, 4, undefined, battleQuestionCount);
		battleStarting = false;
		if (!result.ok) {
			const detail = 'detail' in result ? result.detail : undefined;
			battleError = detail ?? 'Could not create battle. Try again.';
			return;
		}
		const lobby = result.data;
		if (lobby.host_secret) setBattleHostSecret(lobby.battle_code, lobby.host_secret);
		goto(resolve('/battle/[code]', { code: lobby.battle_code }));
	}

	onMount(async () => {
		try {
			const topicRes = await fetch(`/api/v1/clash/topics/${slug}`);
			if (topicRes.status === 404) {
				notFound = true;
				return;
			}
			if (topicRes.ok) topic = await topicRes.json();
			const quizRes = await fetch(`/api/v1/clash/quizzes?topic_slug=${encodeURIComponent(slug)}&page_size=50`);
			if (quizRes.ok) quizzes = await quizRes.json();
		} finally {
			loading = false;
		}
	});
</script>

<svelte:head>
	<title>CMA Clash: Study {topic?.name ?? 'topic'}</title>
</svelte:head>

<div class="min-h-screen flex flex-col overflow-x-hidden">
	<div class="w-full max-w-3xl mx-auto px-4 pt-8 pb-16 min-w-0">
		<p class="text-sm text-ink-muted">
			<a href={resolve('/study')} class="link-hover text-ink-muted">Study guides</a>
		</p>

		{#if loading}
			<p class="text-sm text-ink-muted mt-6" aria-busy="true">Loading…</p>
		{:else if notFound || !topic}
			<h1 class="text-xl font-semibold text-ink mt-4">Topic not found</h1>
			<Button href="/study" class="w-auto mt-6">Back to study guides</Button>
		{:else}
			<h1 class="text-xl sm:text-2xl font-semibold text-ink tracking-tight mt-4">{topic.name}</h1>

			{#if blocks.length === 0}
				<p class="text-sm text-ink-muted mt-4">No study notes for this topic yet.</p>
			{:else}
				<div class="mt-8 space-y-8">
					{#each blocks as block (block.title)}
						<section>
							<div class="flex flex-wrap items-baseline gap-x-3 gap-y-1">
								<h2 class="text-sm font-semibold text-ink">{block.title}</h2>
								{#if block.source}
									<span class="text-xs text-ink-muted">{block.source}</span>
								{/if}
							</div>
							<p class="text-sm text-ink-muted mt-2 leading-relaxed">{block.summary}</p>
							{#if block.bullets && block.bullets.length > 0}
								<ul class="mt-3 space-y-1.5">
									{#each block.bullets as bullet (bullet)}
										<li class="flex gap-2 text-sm text-ink-muted leading-relaxed">
											<span aria-hidden="true" class="text-primary select-none">—</span>
											<span>{bullet}</span>
										</li>
									{/each}
								</ul>
							{/if}
							<p class="mt-2">
								<a
									class="text-sm text-ink link-hover break-all"
									href={block.url}
									target="_blank"
									rel="noreferrer external"
								>
									{block.url}
								</a>
							</p>
						</section>
					{/each}
				</div>
			{/if}

			<section class="mt-12">
				<h2 class="text-sm font-semibold text-ink">Practice sets</h2>
				{#if quizzes.length === 0}
					<p class="text-sm text-ink-muted mt-2">Quizzes will appear after the content seed runs.</p>
				{:else}
					<ul class="mt-3 divide-y divide-white/[0.07]">
						{#each quizzes as quiz (quiz.id)}
							<li>
								<a
									href={resolve('/view/[quiz_id]', { quiz_id: quiz.id })}
									class="flex items-center justify-between gap-3 py-3 min-h-11 text-sm text-ink link-hover"
								>
									<span>{quiz.title}</span>
									<span class="text-xs text-ink-muted tabular-nums">{quiz.question_count} questions</span>
								</a>
							</li>
						{/each}
					</ul>
				{/if}
				<div class="mt-6 flex flex-wrap gap-3">
					<Button href="/explore">Explore</Button>
					{#if quizzes[0] && !practiceTest}
						<Button variant="secondary" href="/practice?quiz_id={quizzes[0].id}">Practice</Button>
					{/if}
					<AskTutorLink variant="button" context={{ context_type: 'topic', topic_slug: slug }} />
				</div>
			</section>

			{#if practiceTest}
				<section class="mt-12">
					<h2 class="text-sm font-semibold text-ink">Practice test</h2>
					<p class="text-sm text-ink-muted mt-2">Untimed questions. Answers and your score appear when you submit.</p>
					<p class="mt-3">
						<a
							class="text-sm text-ink link-hover"
							href={practiceTest.href}
						>
							{practiceTest.label}
						</a>
					</p>
				</section>
			{/if}

			{#if gameQuiz}
				<section class="mt-12">
					<h2 class="text-sm font-semibold text-ink">Play the quiz</h2>
					<p class="text-sm text-ink-muted mt-2">{gameQuiz.title}: battle another player, or host a match for a room.</p>
					{#if gameQuiz.question_count >= MIN_QUESTIONS}
						<div class="mt-4">
							<QuestionCountPicker min={MIN_QUESTIONS} max={gameQuiz.question_count} bind:value={battleQuestionCount} disabled={battleStarting} />
						</div>
					{/if}
					<div class="mt-4 flex flex-wrap gap-3">
						<Button onclick={() => startBattle(gameQuiz.id)} disabled={battleStarting}>
							{battleStarting ? 'Starting battle…' : 'Battle'}
						</Button>
						<Button variant="secondary" onclick={() => (startGame = gameQuiz.id)}>Match</Button>
					</div>
					{#if battleError}
						<p class="text-sm text-ink mt-3" role="alert">{battleError}</p>
					{/if}
				</section>
			{/if}
		{/if}
	</div>
	{#if startGame !== null}
		<StartGamePopup bind:quiz_id={startGame} title={gameQuiz?.title ?? ''} />
	{/if}
	<Footer />
</div>
