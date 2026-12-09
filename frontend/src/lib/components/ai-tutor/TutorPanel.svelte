<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { onDestroy, onMount, tick } from 'svelte';
	import { resolve } from '$app/paths';
	import type { Pathname } from '$app/types';
	import {
		tutorApi,
		sendMessage,
		regenerate as regenerateStream,
		TutorApiError,
		type Citation,
		type ContextSummary,
		type Conversation,
		type ExplanationAction,
		type StreamHandlers,
		type TutorContextRequest,
		type TutorMessage as Message,
		type TutorMode,
		type TutorStatus
	} from '$lib/ai-tutor/api';
	import TutorMessage from './TutorMessage.svelte';
	import TutorComposer from './TutorComposer.svelte';
	import TutorModeSelector from './TutorModeSelector.svelte';
	import SuggestedQuestions from './SuggestedQuestions.svelte';
	import ConversationHistory from './ConversationHistory.svelte';
	import QuizExplanation from './QuizExplanation.svelte';

	interface Props {
		initialContext?: TutorContextRequest | null;
		initialConversationId?: string | null;
		initialPrompt?: string | null;
		initialAction?: ExplanationAction | null;
		showHistory?: boolean;
		onConversationChange?: (_id: string | null) => void;
	}

	let {
		initialContext = null,
		initialConversationId = null,
		initialPrompt = null,
		initialAction = null,
		showHistory = true,
		onConversationChange
	}: Props = $props();

	let status = $state<TutorStatus | null>(null);
	let loadError = $state<string | null>(null);
	let conversations = $state<Conversation[]>([]);
	let active = $state<Conversation | null>(null);
	let messages = $state<Message[]>([]);
	let streamingId = $state<string | null>(null);
	let statusLabel = $state<string | null>(null);
	let error = $state<{ message: string; retry?: () => void } | null>(null);
	let mode = $state<TutorMode>('explain');
	let suggestions = $state<string[]>([]);
	let historyOpen = $state(false);
	let pendingContext = $state<TutorContextRequest | null>(initialContext);
	let scroller: HTMLDivElement | undefined = $state();
	let controller: AbortController | null = null;
	let stopTimer: ReturnType<typeof setTimeout> | null = null;

	const busy = $derived(streamingId !== null);
	const context = $derived<ContextSummary | null>(active?.context ?? null);
	const isQuestionContext = $derived(
		!!context &&
			['quiz_question', 'game_question', 'practice', 'study_card'].includes(
				context.context_type
			)
	);
	const lastAssistantId = $derived(
		[...messages].reverse().find((m) => m.role === 'assistant')?.id ?? null
	);

	async function scrollToEnd() {
		await tick();
		scroller?.scrollTo({ top: scroller.scrollHeight, behavior: 'smooth' });
	}

	async function refreshList() {
		if (!showHistory) return;
		try {
			conversations = await tutorApi.listConversations();
		} catch {
			/* list is optional */
		}
	}

	async function loadSuggestions(ctx: TutorContextRequest | null) {
		try {
			suggestions = (
				await tutorApi.suggestions({
					certification_slug: ctx?.certification_slug,
					topic_slug: ctx?.topic_slug
				})
			).suggestions;
		} catch {
			suggestions = [];
		}
	}

	async function openConversation(id: string) {
		error = null;
		historyOpen = false;
		try {
			const conv = await tutorApi.getConversation(id);
			active = conv;
			messages = conv.messages ?? [];
			mode = conv.tutoring_mode;
			pendingContext = null;
			onConversationChange?.(conv.id);
			await scrollToEnd();
		} catch (e) {
			error = {
				message: e instanceof TutorApiError ? e.message : 'Could not open the conversation.'
			};
		}
	}

	async function startNew(ctx: TutorContextRequest | null = null) {
		controller?.abort();
		active = null;
		messages = [];
		error = null;
		historyOpen = false;
		pendingContext = ctx;
		onConversationChange?.(null);
		await loadSuggestions(ctx);
	}

	async function ensureConversation(): Promise<Conversation | null> {
		if (active) return active;
		try {
			const conv = await tutorApi.createConversation(
				pendingContext ?? { context_type: 'general' },
				mode
			);
			active = conv;
			mode = conv.tutoring_mode;
			pendingContext = null;
			onConversationChange?.(conv.id);
			return conv;
		} catch (e) {
			error = {
				message: e instanceof TutorApiError ? e.message : 'Could not start a conversation.'
			};
			return null;
		}
	}

	function handlers(placeholderId: string, localUserId: string | null): StreamHandlers {
		const update = (fn: (_m: Message) => void) => {
			const idx = messages.findIndex((m) => m.id === placeholderId);
			if (idx >= 0) fn(messages[idx]);
		};
		return {
			onUserMessage: (m) => {
				if (localUserId) {
					const idx = messages.findIndex((x) => x.id === localUserId);
					if (idx >= 0) messages[idx] = m;
				}
			},
			onStatus: (label) => (statusLabel = label),
			onDelta: (text) => {
				statusLabel = null;
				update((m) => (m.content += text));
				void scrollToEnd();
			},
			onReplace: (text) => update((m) => (m.content = text)),
			onCitations: (items: Citation[]) => update((m) => (m.citations = items)),
			onDone: (m) => {
				const idx = messages.findIndex((x) => x.id === placeholderId);
				if (idx >= 0) messages[idx] = m;
				finish();
				void refreshList();
			},
			onError: (_code, message) => {
				const idx = messages.findIndex((x) => x.id === placeholderId);
				if (idx >= 0 && !messages[idx].content) messages.splice(idx, 1);
				error = { message };
				finish();
			}
		};
	}

	function finish() {
		streamingId = null;
		statusLabel = null;
		controller = null;
		if (stopTimer) clearTimeout(stopTimer);
		stopTimer = null;
	}

	function placeholder(): Message {
		const id = `local-a-${crypto.randomUUID()}`;
		const msg: Message = {
			id,
			role: 'assistant',
			content: '',
			status: 'streaming',
			citations: []
		};
		messages.push(msg);
		streamingId = id;
		statusLabel = 'Preparing explanation';
		return msg;
	}

	async function send(text: string, action?: ExplanationAction) {
		if (busy) return;
		error = null;
		const conv = await ensureConversation();
		if (!conv) return;
		const localUserId = `local-u-${crypto.randomUUID()}`;
		const label =
			text || status?.actions.find((a) => a.id === action)?.label || 'Give me a hint';
		messages.push({
			id: localUserId,
			role: 'user',
			content: label,
			status: 'complete',
			citations: []
		});
		const ph = placeholder();
		await scrollToEnd();
		controller = new AbortController();
		await sendMessage(
			conv.id,
			{ content: text, action, mode },
			handlers(ph.id, localUserId),
			controller.signal
		);
		if (streamingId === ph.id) finish(); // stream ended without done/error
	}

	async function regenerate() {
		if (!active || busy) return;
		error = null;
		for (let i = messages.length - 1; i >= 0; i--) {
			if (messages[i].role === 'assistant') {
				messages.splice(i, 1);
				break;
			}
		}
		const ph = placeholder();
		controller = new AbortController();
		await regenerateStream(active.id, handlers(ph.id, null), controller.signal);
		if (streamingId === ph.id) finish();
	}

	async function stop() {
		if (!active || !busy) return;
		statusLabel = 'Stopping…';
		try {
			await tutorApi.cancel(active.id);
		} catch {
			/* fall through to abort */
		}
		// Give the server a moment to save the partial answer, then drop the connection.
		stopTimer = setTimeout(() => {
			controller?.abort();
			const id = streamingId;
			if (id) {
				const m = messages.find((x) => x.id === id);
				if (m) m.status = 'cancelled';
			}
			finish();
		}, 2500);
	}

	async function changeMode(next: TutorMode) {
		mode = next;
		if (active) {
			try {
				await tutorApi.updateConversation(active.id, { tutoring_mode: next });
			} catch {
				/* mode also travels with the next message */
			}
		}
	}

	async function remove(id: string) {
		if (!confirm('Delete this conversation?')) return;
		try {
			await tutorApi.deleteConversation(id);
			conversations = conversations.filter((c) => c.id !== id);
			if (active?.id === id) await startNew(null);
		} catch (e) {
			error = { message: e instanceof TutorApiError ? e.message : 'Could not delete.' };
		}
	}

	async function feedback(messageId: string, rating: 1 | -1, reason?: string) {
		if (!active) return;
		try {
			await tutorApi.feedback(active.id, { message_id: messageId, rating, reason });
		} catch {
			/* feedback is best-effort */
		}
	}

	onMount(async () => {
		try {
			status = await tutorApi.status();
		} catch {
			loadError = 'The AI tutor could not be reached.';
			return;
		}
		if (!status.enabled || !status.signed_in) return;
		await refreshList();
		if (initialConversationId) {
			await openConversation(initialConversationId);
			return;
		}
		await loadSuggestions(initialContext);
		if (initialContext && initialContext.context_type !== 'general') {
			const conv = await ensureConversation();
			if (conv && initialAction) await send('', initialAction);
			else if (conv && initialPrompt) await send(initialPrompt);
		} else if (initialPrompt) {
			await send(initialPrompt);
		}
	});

	onDestroy(() => controller?.abort());
</script>

{#if loadError}
	<p class="text-ink-muted p-6">{loadError}</p>
{:else if !status}
	<p class="text-ink-subtle p-6" aria-live="polite">Loading tutor…</p>
{:else if !status.enabled}
	<div class="border border-line p-6 text-ink-muted">
		The AI tutor is turned off on this site.
	</div>
{:else if !status.signed_in}
	<div class="border border-line p-6">
		<p class="text-ink">
			Sign in to use the AI tutor. Your conversations are saved to your account.
		</p>
		<a
			class="btn btn-primary btn-sm mt-4 w-auto"
			href={resolve(
				('/account/login?returnTo=' +
					encodeURIComponent(location.pathname + location.search)) as Pathname
			)}>Sign in</a
		>
	</div>
{:else}
	<div
		class="grid grid-cols-1 {showHistory
			? 'lg:grid-cols-[16rem_1fr]'
			: ''} gap-4 h-full min-h-0"
	>
		{#if showHistory}
			<aside class="hidden lg:flex flex-col min-h-0 border border-line p-3">
				<ConversationHistory
					{conversations}
					activeId={active?.id ?? null}
					onSelect={openConversation}
					onNew={() => startNew(null)}
					onDelete={remove}
				/>
			</aside>
		{/if}

		<section class="flex flex-col min-h-0 min-w-0 h-full" aria-label="AI tutor chat">
			<div class="flex items-center justify-between gap-2 pb-3 border-b border-line">
				<div class="flex items-center gap-2 min-w-0">
					{#if showHistory}
						<button
							type="button"
							class="lg:hidden chip min-h-9 text-xs"
							aria-expanded={historyOpen}
							onclick={() => (historyOpen = !historyOpen)}>History</button
						>
					{/if}
					<h2 class="font-display text-ink truncate">
						{active?.title ?? 'New conversation'}
					</h2>
				</div>
				{#if active}
					<button
						type="button"
						class="chip min-h-9 text-xs shrink-0"
						onclick={() => startNew(null)}>New</button
					>
				{/if}
			</div>

			{#if showHistory && historyOpen}
				<div class="lg:hidden border border-line p-3 mt-3 max-h-80 flex flex-col">
					<ConversationHistory
						{conversations}
						activeId={active?.id ?? null}
						onSelect={openConversation}
						onNew={() => startNew(null)}
						onDelete={remove}
					/>
				</div>
			{/if}

			<div class="mt-3">
				<TutorModeSelector
					modes={status.modes}
					value={mode}
					disabled={busy}
					onChange={changeMode}
				/>
			</div>

			<div
				bind:this={scroller}
				class="flex-1 min-h-0 overflow-y-auto overlay-scroll py-4 space-y-5"
				aria-live="polite"
			>
				{#if context && isQuestionContext}
					<QuizExplanation
						{context}
						actions={status.actions}
						hasStudentAnswer={!!context.question?.has_student_answer}
						disabled={busy}
						onAction={(a) => send('', a)}
					/>
				{:else if context?.topic || context?.certification}
					<p class="eyebrow">
						Studying {context.topic?.name ?? context.certification?.name}
					</p>
				{/if}

				{#if messages.length === 0 && !isQuestionContext}
					<div>
						<p class="text-ink-muted mb-3">What would you like to work on?</p>
						<SuggestedQuestions {suggestions} disabled={busy} onPick={(s) => send(s)} />
					</div>
				{/if}

				{#each messages as m (m.id)}
					<TutorMessage
						message={m}
						streaming={m.id === streamingId}
						canRegenerate={!busy && m.id === lastAssistantId}
						onRegenerate={regenerate}
						onFeedback={(rating, reason) => feedback(m.id, rating, reason)}
					/>
				{/each}

				{#if statusLabel}
					<p
						class="text-xs font-mono uppercase tracking-[0.14em] text-ink-subtle animate-pulse"
						role="status"
					>
						{statusLabel}
					</p>
				{/if}

				{#if error}
					<div
						class="border border-danger/40 bg-danger/5 px-4 py-3 text-sm text-ink"
						role="alert"
					>
						{error.message}
					</div>
				{/if}
			</div>

			<TutorComposer {busy} onSend={(t) => send(t)} onStop={stop} />
			<p class="mt-2 text-[11px] text-ink-subtle leading-snug">{status.disclaimer}</p>
		</section>
	</div>
{/if}
