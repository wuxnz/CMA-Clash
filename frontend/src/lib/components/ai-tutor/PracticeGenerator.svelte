<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { onMount } from 'svelte';
	import { resolve } from '$app/paths';
	import type { Pathname } from '$app/types';
	import {
		fetchCertifications,
		fetchTopics,
		type Certification,
		type Topic
	} from '$lib/cma/client';
	import { tutorApi, tutorHref, TutorApiError, type PracticeSession } from '$lib/ai-tutor/api';

	interface Props {
		initialTopic?: string | null;
		initialCertification?: string | null;
		initialSessionId?: string | null;
	}

	let {
		initialTopic = null,
		initialCertification = null,
		initialSessionId = null
	}: Props = $props();

	const LETTERS = ['A', 'B', 'C', 'D', 'E', 'F'];

	let certifications = $state<Certification[]>([]);
	let topics = $state<Topic[]>([]);
	let topicChoice = $state(
		initialTopic
			? `topic:${initialTopic}`
			: initialCertification
				? `cert:${initialCertification}`
				: ''
	);
	let difficulty = $state('intermediate');
	let count = $state(5);
	let format = $state('multiple_choice');
	let focus = $state('');
	let generating = $state(false);
	let submitting = $state(false);
	let error = $state<string | null>(null);
	let session = $state<PracticeSession | null>(null);
	let answers = $state<(string | null)[]>([]);

	const answeredCount = $derived(answers.filter((a) => a !== null && a !== '').length);

	onMount(async () => {
		[certifications, topics] = await Promise.all([fetchCertifications(), fetchTopics()]);
		if (initialSessionId) await load(initialSessionId);
	});

	async function load(id: string) {
		try {
			session = await tutorApi.getPractice(id);
			answers = session.questions.map((q) => q.your_answer ?? null);
		} catch (e) {
			error = e instanceof TutorApiError ? e.message : 'Could not load the practice session.';
		}
	}

	async function generate() {
		error = null;
		generating = true;
		session = null;
		try {
			session = await tutorApi.generatePractice({
				certification_slug: topicChoice.startsWith('cert:')
					? topicChoice.slice(5)
					: undefined,
				topic_slug: topicChoice.startsWith('topic:') ? topicChoice.slice(6) : undefined,
				difficulty,
				count,
				question_format: format,
				focus: focus.trim() || undefined
			});
			answers = session.questions.map(() => null);
		} catch (e) {
			error = e instanceof TutorApiError ? e.message : 'Could not generate questions.';
		} finally {
			generating = false;
		}
	}

	async function submit() {
		if (!session) return;
		submitting = true;
		error = null;
		try {
			session = await tutorApi.submitPractice(session.id, answers);
		} catch (e) {
			error = e instanceof TutorApiError ? e.message : 'Could not submit.';
		} finally {
			submitting = false;
		}
	}
</script>

{#if !session}
	<form
		class="space-y-5"
		onsubmit={(e) => {
			e.preventDefault();
			generate();
		}}
	>
		<label class="grid gap-1.5 text-sm">
			<span class="text-ink-muted">Topic</span>
			<select class="ledger-input" bind:value={topicChoice} required>
				<option value="" disabled>Choose a topic</option>
				{#each certifications as c (c.id)}
					<option value={`cert:${c.slug}`}>{c.name}: all topics</option>
					<optgroup label={c.name}>
						{#each topics.filter((t) => t.certification_id === c.id) as t (t.id)}
							<option value={`topic:${t.slug}`}>{t.name}</option>
						{/each}
					</optgroup>
				{/each}
			</select>
		</label>
		<div class="grid sm:grid-cols-2 gap-5">
			<fieldset class="grid gap-1.5 text-sm">
				<legend class="text-ink-muted mb-1.5">Difficulty</legend>
				<div class="flex gap-1" role="radiogroup">
					{#each [['beginner', 'Easy'], ['intermediate', 'Medium'], ['advanced', 'Hard']] as [value, label] (value)}
						<button
							type="button"
							role="radio"
							aria-checked={difficulty === value}
							class="chip flex-1 min-h-10 text-sm {difficulty === value
								? 'chip-active'
								: ''}"
							onclick={() => (difficulty = value)}>{label}</button
						>
					{/each}
				</div>
			</fieldset>
			<fieldset class="grid gap-1.5 text-sm">
				<legend class="text-ink-muted mb-1.5">Questions</legend>
				<div class="flex gap-1" role="radiogroup">
					{#each [5, 10] as n (n)}
						<button
							type="button"
							role="radio"
							aria-checked={count === n}
							class="chip flex-1 min-h-10 text-sm {count === n ? 'chip-active' : ''}"
							onclick={() => (count = n)}>{n}</button
						>
					{/each}
				</div>
			</fieldset>
		</div>
		<details class="text-sm">
			<summary class="cursor-pointer text-ink-muted hover:text-ink select-none"
				>More options</summary
			>
			<div class="grid sm:grid-cols-2 gap-4 mt-3">
				<label class="grid gap-1.5">
					<span class="text-ink-muted">Format</span>
					<select class="ledger-input" bind:value={format}>
						<option value="multiple_choice">Multiple choice</option>
						<option value="true_false">True / false</option>
						<option value="short_answer">Short answer</option>
					</select>
				</label>
				<label class="grid gap-1.5">
					<span class="text-ink-muted">Focus on</span>
					<input
						class="ledger-input"
						maxlength="200"
						placeholder="e.g. tube additives"
						bind:value={focus}
					/>
				</label>
			</div>
		</details>
		<div>
			<button
				type="submit"
				class="btn btn-primary w-full sm:w-auto"
				disabled={generating || !topicChoice}
			>
				{generating ? 'Writing and checking questions…' : 'Generate practice set'}
			</button>
			<p class="text-xs text-ink-subtle mt-2">
				Based on CMA Clash study material, double-checked, and private to you.
			</p>
		</div>
	</form>
{:else}
	<div class="space-y-4">
		<div class="flex flex-wrap items-center justify-between gap-3">
			<p class="text-sm text-ink-muted">{session.notice}</p>
			<button type="button" class="chip min-h-9 text-xs" onclick={() => (session = null)}
				>New practice set</button
			>
		</div>
		{#if session.submitted}
			<div class="border border-line p-5">
				<p class="eyebrow">Score</p>
				<p class="font-display text-3xl text-ink mt-1">
					{session.score_correct} / {session.score_total}
				</p>
				{#if session.xp_awarded}<p class="text-sm text-success mt-1">
						+{session.xp_awarded} XP
					</p>{/if}
			</div>
		{/if}
		{#each session.questions as q, i (q.index)}
			<fieldset
				class="border border-line p-5 {session.submitted
					? q.correct
						? 'border-l-[3px] border-l-success'
						: 'border-l-[3px] border-l-danger'
					: ''}"
			>
				<legend class="sr-only">Question {i + 1}</legend>
				<p class="text-xs font-mono uppercase tracking-[0.16em] text-ink-subtle">
					Question {i + 1}
				</p>
				<p class="font-display text-lg text-ink mt-2 leading-snug">{q.question}</p>
				{#if q.choices.length}
					<div class="mt-3 grid gap-2">
						{#each q.choices as choice, ci (choice)}
							<label
								class="flex items-start gap-3 border px-3 py-2 text-sm cursor-pointer {answers[
									i
								] === choice
									? 'border-primary bg-primary-soft'
									: 'border-line'} {session.submitted &&
								choice === q.correct_answer
									? 'border-success'
									: ''}"
							>
								<input
									type="radio"
									name="q{i}"
									value={choice}
									bind:group={answers[i]}
									disabled={session.submitted}
									class="mt-0.5"
								/>
								<span
									><span class="font-mono text-ink-subtle mr-1"
										>{LETTERS[ci]}.</span
									>{choice}</span
								>
							</label>
						{/each}
					</div>
				{:else}
					<input
						class="ledger-input mt-3"
						placeholder="Your answer"
						bind:value={answers[i]}
						disabled={session.submitted}
						maxlength="300"
					/>
				{/if}
				{#if session.submitted}
					<div class="mt-3 text-sm space-y-2">
						<p>
							<span class="text-ink-muted">Answer:</span>
							<span class="text-ink">{q.correct_answer}</span>
						</p>
						<p class="text-ink-muted leading-relaxed">{q.explanation}</p>
						{#if q.references?.length}
							<p class="text-xs text-ink-subtle">
								Sources:
								<!-- External source URLs from retrieved records, not app routes. -->
								<!-- eslint-disable svelte/no-navigation-without-resolve -->
								{#each q.references as r, ri (r.marker)}
									{#if r.url}<a
											class="underline underline-offset-4"
											href={r.url}
											target="_blank"
											rel="noopener noreferrer">{r.title}</a
										>{:else}{r.title}{/if}{ri < q.references.length - 1
										? '; '
										: ''}
								{/each}
								<!-- eslint-enable svelte/no-navigation-without-resolve -->
							</p>
						{/if}
						<a
							class="text-xs text-primary underline underline-offset-4"
							href={resolve(
								tutorHref({
									context_type: 'practice',
									practice_id: session.id,
									question_index: i,
									student_answer: q.your_answer ?? undefined,
									action: q.correct ? 'teach_concept' : 'explain_mine'
								}) as Pathname
							)}>Ask the tutor about this</a
						>
					</div>
				{/if}
			</fieldset>
		{/each}
		{#if !session.submitted}
			<div class="flex items-center gap-3">
				<button
					type="button"
					class="btn btn-primary"
					disabled={submitting}
					onclick={submit}
				>
					{submitting ? 'Checking…' : 'Submit answers'}
				</button>
				<span class="text-sm text-ink-subtle"
					>{answeredCount} of {session.questions.length} answered</span
				>
			</div>
		{/if}
	</div>
{/if}

{#if error}
	<p class="mt-3 border border-danger/40 bg-danger/5 px-4 py-3 text-sm text-ink" role="alert">
		{error}
	</p>
{/if}
