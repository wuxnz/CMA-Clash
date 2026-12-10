<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { onDestroy, onMount, tick } from 'svelte';
	import { resolve } from '$app/paths';
	import type { Pathname } from '$app/types';
	import { AudioLines, History, SquarePen } from '@lucide/svelte';
	import {
		tutorApi,
		sendMessage,
		regenerate as regenerateStream,
		TutorApiError,
		type ContextSummary,
		type Conversation,
		type ExplanationAction,
		type StreamHandlers,
		type TutorContextRequest,
		type TutorMessage as Message,
		type TutorMode,
		type TutorStatus
	} from '$lib/ai-tutor/api';
	import {
		detectVoiceSupport,
		dictate,
		getTutorVoice,
		MicSession,
		PcmPlayer,
		recognizeOnce,
		setTutorVoice,
		speakableText,
		StreamingSpeech,
		transcribe,
		VoiceError,
		voiceLabel,
		type VoicePhase,
		type VoiceSupport
	} from '$lib/ai-tutor/voice';
	import TutorMessage from './TutorMessage.svelte';
	import TutorComposer from './TutorComposer.svelte';
	import SuggestedQuestions from './SuggestedQuestions.svelte';
	import ConversationHistory from './ConversationHistory.svelte';
	import QuizExplanation from './QuizExplanation.svelte';
	import VoiceConversation from './VoiceConversation.svelte';

	interface Props {
		initialContext?: TutorContextRequest | null;
		initialConversationId?: string | null;
		initialPrompt?: string | null;
		initialAction?: ExplanationAction | null;
		onConversationChange?: (_id: string | null) => void;
	}

	let {
		initialContext = null,
		initialConversationId = null,
		initialPrompt = null,
		initialAction = null,
		onConversationChange
	}: Props = $props();

	const ACTION_LABELS: Record<string, string> = {
		explain_mine: 'Why was I wrong?',
		explain_correct: 'Explain the answer',
		explain_all: 'Explain every choice',
		teach_concept: 'Teach me the concept',
		similar_question: 'Try a similar question',
		hint: 'Give me a hint'
	};

	let status = $state<TutorStatus | null>(null);
	let loadError = $state<string | null>(null);
	let conversations = $state<Conversation[]>([]);
	let active = $state<Conversation | null>(null);
	let messages = $state<Message[]>([]);
	let streamingId = $state<string | null>(null);
	let statusLabel = $state<string | null>(null);
	let error = $state<string | null>(null);
	let mode = $state<TutorMode>('explain');
	let suggestions = $state<string[]>([]);
	let historyOpen = $state(false);
	let pendingContext = $state<TutorContextRequest | null>(initialContext);
	let composerText = $state('');
	let scroller: HTMLDivElement | undefined = $state();
	let controller: AbortController | null = null;
	let stopTimer: ReturnType<typeof setTimeout> | null = null;

	// Voice
	let voice = $state<VoiceSupport>({ input: false, output: false, server: false });
	let player: PcmPlayer | null = null;
	let readAloud: StreamingSpeech | null = null;
	let speakingId = $state<string | null>(null);
	let dictating = $state(false);
	let dictation: { stop: () => void; cancel: () => void } | null = null;
	// Voice conversation
	let voiceOn = $state(false);
	let voicePhase = $state<VoicePhase>('idle');
	let voiceLevel = $state(0);
	let voiceHeard = $state('');
	let voiceReply = $state('');
	let voiceMuted = $state(false);
	let tutorVoice = $state<string | null>(null);
	let voicePreview: StreamingSpeech | null = null;
	const voiceChoices = $derived(voice.server ? (status?.voice?.voices ?? []) : []);
	let voiceError = $state<string | null>(null);
	let mic: MicSession | null = null;
	let replySpeech: StreamingSpeech | null = null;
	let browserTurn: { stop: () => void; cancel: () => void } | null = null;
	let stopBargeIn: (() => void) | null = null;
	let interrupted = false;
	const bargeInSupported = $derived(voice.server);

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
	const contextLabel = $derived(context?.topic?.name ?? context?.certification?.name ?? null);

	async function scrollToEnd() {
		await tick();
		scroller?.scrollTo({ top: scroller.scrollHeight, behavior: 'smooth' });
	}

	async function refreshList() {
		try {
			conversations = await tutorApi.listConversations();
		} catch {
			/* optional */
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
			error = e instanceof TutorApiError ? e.message : 'Could not open the conversation.';
		}
	}

	async function startNew() {
		controller?.abort();
		endVoice();
		active = null;
		messages = [];
		error = null;
		historyOpen = false;
		pendingContext = null;
		onConversationChange?.(null);
		await loadSuggestions(null);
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
			error = e instanceof TutorApiError ? e.message : 'Could not start a conversation.';
			return null;
		}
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
		messages.push({ id, role: 'assistant', content: '', status: 'streaming', citations: [] });
		streamingId = id;
		statusLabel = 'Thinking…';
		return messages[messages.length - 1];
	}

	/** Stream one answer. Resolves with the saved assistant message, or null on error. */
	function streamInto(
		placeholderId: string,
		localUserId: string | null,
		run: (_h: StreamHandlers, _s: AbortSignal) => Promise<void>,
		onDelta?: (_text: string) => void
	): Promise<Message | null> {
		return new Promise((resolveMessage) => {
			const find = () => messages.findIndex((m) => m.id === placeholderId);
			let settled = false;
			const settle = (m: Message | null) => {
				if (settled) return;
				settled = true;
				finish();
				resolveMessage(m);
			};
			controller = new AbortController();
			const handlers: StreamHandlers = {
				onUserMessage: (m) => {
					const idx = messages.findIndex((x) => x.id === localUserId);
					if (idx >= 0) messages[idx] = m;
				},
				onStatus: (label) => (statusLabel = label),
				onDelta: (text) => {
					statusLabel = null;
					const idx = find();
					if (idx >= 0) messages[idx].content += text;
					onDelta?.(text);
					void scrollToEnd();
				},
				onReplace: (text) => {
					const idx = find();
					if (idx >= 0) messages[idx].content = text;
				},
				onCitations: (items) => {
					const idx = find();
					if (idx >= 0) messages[idx].citations = items;
				},
				onDone: (m) => {
					const idx = find();
					if (idx >= 0) messages[idx] = m;
					void refreshList();
					settle(m);
				},
				onError: (_code, message) => {
					const idx = find();
					if (idx >= 0 && !messages[idx].content) messages.splice(idx, 1);
					error = message;
					settle(null);
				}
			};
			run(handlers, controller.signal).then(() => settle(null));
		});
	}

	async function send(
		text: string,
		action?: ExplanationAction,
		opts: { voice?: boolean; onDelta?: (_text: string) => void } = {}
	): Promise<Message | null> {
		if (busy) return null;
		error = null;
		const conv = await ensureConversation();
		if (!conv) return null;
		const localUserId = `local-u-${crypto.randomUUID()}`;
		const label = text || (action ? ACTION_LABELS[action] : '');
		messages.push({
			id: localUserId,
			role: 'user',
			content: label,
			status: 'complete',
			citations: []
		});
		const ph = placeholder();
		await scrollToEnd();
		return streamInto(
			ph.id,
			localUserId,
			(h, s) =>
				sendMessage(conv.id, { content: text, action, mode, voice: opts.voice }, h, s),
			opts.onDelta
		);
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
		const conv = active;
		const ph = placeholder();
		await streamInto(ph.id, null, (h, s) => regenerateStream(conv.id, h, s));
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
			const m = messages.find((x) => x.id === streamingId);
			if (m) m.status = 'cancelled';
			finish();
		}, 2500);
	}

	async function changeMode(next: TutorMode) {
		mode = next;
		if (active) {
			try {
				await tutorApi.updateConversation(active.id, { tutoring_mode: next });
			} catch {
				/* the mode also travels with the next message */
			}
		}
	}

	async function remove(id: string) {
		if (!confirm('Delete this conversation?')) return;
		try {
			await tutorApi.deleteConversation(id);
			conversations = conversations.filter((c) => c.id !== id);
			if (active?.id === id) await startNew();
		} catch (e) {
			error = e instanceof TutorApiError ? e.message : 'Could not delete.';
		}
	}

	async function feedback(messageId: string, rating: 1 | -1, reason?: string) {
		if (!active) return;
		try {
			await tutorApi.feedback(active.id, { message_id: messageId, rating, reason });
		} catch {
			/* best-effort */
		}
	}

	// -- read aloud -------------------------------------------------------------------------

	function ensurePlayer(): PcmPlayer | null {
		if (!voice.server || typeof AudioContext === 'undefined') return null;
		player ??= new PcmPlayer();
		player.resume(); // called from a click, which unlocks audio on mobile
		return player;
	}

	async function speak(m: Message) {
		if (speakingId === m.id) {
			readAloud?.stop();
			return;
		}
		readAloud?.stop();
		const speech = new StreamingSpeech(voice, ensurePlayer());
		readAloud = speech;
		speakingId = m.id;
		speech.speakAll(m.content);
		await speech.finished;
		if (readAloud === speech) {
			readAloud = null;
			speakingId = null;
		}
	}

	// -- dictation ---------------------------------------------------------------------------

	async function toggleDictation() {
		if (dictating) {
			dictation?.stop();
			return;
		}
		error = null;
		const before = composerText.trim();
		dictating = true;
		const session = dictate(
			voice,
			(t) => (composerText = [before, t].filter(Boolean).join(' '))
		);
		dictation = session;
		try {
			const text = await session.result;
			composerText = [before, text].filter(Boolean).join(' ');
		} catch (e) {
			error = e instanceof VoiceError ? e.message : 'Voice input failed.';
		} finally {
			dictating = false;
			dictation = null;
		}
	}

	// -- voice conversation ------------------------------------------------------------------

	async function startVoice() {
		if (voiceOn) return;
		readAloud?.stop();
		ensurePlayer();
		voiceError = null;
		voiceHeard = '';
		voiceReply = '';
		voiceMuted = false;
		voiceOn = true;
		voicePhase = 'idle';
		if (voice.server) {
			try {
				mic = await MicSession.open();
			} catch (e) {
				voiceError = e instanceof VoiceError ? e.message : 'Could not open the microphone.';
				return;
			}
		}
		if (voiceOn) void voiceTurn();
	}

	/** Listen for one student turn. Resolves with the transcript ('' if nothing was said). */
	async function listenTurn(): Promise<string> {
		voiceHeard = '';
		voiceReply = '';
		if (mic) {
			voicePhase = 'listening';
			const captured = await mic.capture({ onLevel: (l) => (voiceLevel = l) });
			if (!captured || !voiceOn) return '';
			voicePhase = 'transcribing';
			return transcribe(captured.blob, captured.format);
		}
		voicePhase = 'listening';
		const turn = recognizeOnce({ onInterim: (t) => (voiceHeard = t) });
		browserTurn = turn;
		try {
			return await turn.result;
		} finally {
			browserTurn = null;
		}
	}

	async function voiceTurn() {
		while (voiceOn && !voiceMuted) {
			voiceError = null;
			let heard = '';
			try {
				heard = await listenTurn();
			} catch (e) {
				voiceError = e instanceof VoiceError ? e.message : 'Voice input failed.';
				voicePhase = 'idle';
				return;
			}
			if (!voiceOn || voiceMuted) {
				if (voiceMuted) voicePhase = 'idle';
				return;
			}
			if (!heard.trim()) {
				voicePhase = 'idle'; // nothing said: wait for a tap rather than listening forever
				return;
			}
			voiceHeard = heard;
			voiceReply = '';
			voicePhase = 'thinking';
			interrupted = false;
			const speech = new StreamingSpeech(voice, player, {
				onStart: () => {
					if (voiceOn && !interrupted) voicePhase = 'speaking';
				}
			});
			replySpeech = speech;
			// Talking over the tutor interrupts it (needs the open mic of server voice), unless muted.
			stopBargeIn = mic && !voiceMuted ? mic.watchForBargeIn(() => interrupt()) : null;
			await send(heard, undefined, {
				voice: true,
				onDelta: (d) => {
					voiceReply += d;
					speech.push(d);
				}
			});
			speech.end();
			await speech.finished;
			stopBargeIn?.();
			stopBargeIn = null;
			replySpeech = null;
		}
		if (voiceMuted) voicePhase = 'idle';
	}

	/** Stop the tutor mid-reply (barge-in or tap) and go straight back to listening. */
	function interrupt() {
		interrupted = true;
		replySpeech?.stop();
		stopBargeIn?.();
		stopBargeIn = null;
		if (busy && active) {
			void tutorApi.cancel(active.id).catch(() => {});
			controller?.abort();
			const m = messages.find((x) => x.id === streamingId);
			if (m) m.status = 'cancelled';
			finish();
		}
	}

	function tapVoice() {
		if (voicePhase === 'listening') {
			mic ? mic.finish() : browserTurn?.stop();
		} else if (voicePhase === 'speaking' || voicePhase === 'thinking') {
			if (!voiceMuted) interrupt(); // muted: the tutor finishes what it is saying
		} else if (voicePhase === 'idle') {
			voiceMuted = false;
			mic?.setMuted(false);
			void voiceTurn();
		}
	}

	/**
	 * Mute turns the microphone off: the tutor can't hear the student and talking can't interrupt
	 * it. A reply that is already playing keeps going. Unmuting listens again.
	 */
	function toggleMute() {
		voiceMuted = !voiceMuted;
		mic?.setMuted(voiceMuted);
		if (voiceMuted) {
			stopBargeIn?.();
			stopBargeIn = null;
			if (voicePhase === 'listening' || voicePhase === 'transcribing') {
				mic?.cancel();
				browserTurn?.cancel();
			}
		} else if (voicePhase === 'idle') {
			void voiceTurn();
		} else if (mic && replySpeech && !stopBargeIn) {
			stopBargeIn = mic.watchForBargeIn(() => interrupt());
		}
	}

	/** Pick the tutor's voice. When nothing else is playing, it says a short line as a sample. */
	function chooseVoice(choice: string) {
		const fallback = status?.voice?.default_voice ?? null;
		tutorVoice = choice;
		setTutorVoice(choice === fallback ? null : choice);
		voicePreview?.stop();
		voicePreview = null;
		if (!voiceOn || voicePhase !== 'idle') return;
		const sample = new StreamingSpeech(voice, ensurePlayer());
		voicePreview = sample;
		sample.speakAll(`Hi, I'm ${voiceLabel(choice)}. Ask me anything about your exam.`);
	}

	function endVoice() {
		voicePreview?.stop();
		voicePreview = null;
		voiceOn = false;
		interrupt();
		mic?.close();
		mic = null;
		browserTurn?.cancel();
		voicePhase = 'idle';
		voiceLevel = 0;
	}

	function onKeydown(e: KeyboardEvent) {
		if (voiceOn && e.key === 'Escape') endVoice();
	}

	onMount(async () => {
		try {
			status = await tutorApi.status();
		} catch {
			loadError = 'The AI tutor could not be reached.';
			return;
		}
		voice = status.voice?.enabled
			? detectVoiceSupport(Boolean(status.voice?.server))
			: { input: false, output: false, server: false };
		const saved = getTutorVoice();
		tutorVoice = saved && status.voice?.voices?.includes(saved) ? saved : null;
		if (!status.enabled || !status.signed_in) return;
		void refreshList();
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

	onDestroy(() => {
		controller?.abort();
		endVoice();
		readAloud?.stop();
		dictation?.cancel();
		void player?.ctx.close();
	});
</script>

<svelte:window onkeydown={onKeydown} />

{#if loadError}
	<p class="text-ink-muted p-6">{loadError}</p>
{:else if !status}
	<p class="text-ink-subtle p-6" aria-live="polite">Loading…</p>
{:else if !status.enabled}
	<p class="text-ink-muted p-6">The AI tutor is turned off on this site.</p>
{:else if !status.signed_in}
	<div class="max-w-md mx-auto text-center py-16">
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
	<div class="flex flex-col h-full min-h-0">
		<header class="flex items-center gap-2 pb-2 border-b border-line">
			<button
				type="button"
				class="w-9 h-9 inline-flex items-center justify-center text-ink-muted hover:text-ink hover:bg-elevated"
				aria-label="Past conversations"
				title="Past conversations"
				onclick={() => (historyOpen = true)}><History size={18} /></button
			>
			<h1 class="flex-1 min-w-0 truncate text-sm font-semibold text-ink">
				{active?.title ?? 'AI Tutor'}
			</h1>
			<button
				type="button"
				class="w-9 h-9 inline-flex items-center justify-center text-ink-muted hover:text-ink hover:bg-elevated"
				aria-label="New conversation"
				title="New conversation"
				onclick={startNew}><SquarePen size={18} /></button
			>
		</header>

		<div bind:this={scroller} class="flex-1 min-h-0 overflow-y-auto overlay-scroll">
			<div class="max-w-3xl mx-auto w-full px-1 py-6 space-y-6" aria-live="polite">
				{#if context && isQuestionContext}
					<QuizExplanation {context} disabled={busy} onAction={(a) => send('', a)} />
				{/if}

				{#if messages.length === 0 && !isQuestionContext}
					<div class="text-center pt-8 sm:pt-16 space-y-5">
						<div>
							<h2 class="text-2xl font-semibold text-ink tracking-tight">
								How can I help you study?
							</h2>
							<p class="text-sm text-ink-muted mt-2">
								{contextLabel
									? `Ask anything about ${contextLabel}.`
									: 'Ask a question, explain a mistake, or quiz yourself.'}
							</p>
						</div>
						{#if voice.input && voice.output}
							<button
								type="button"
								class="btn btn-secondary btn-sm w-auto gap-2"
								onclick={startVoice}
							>
								<AudioLines size={16} /> Start a voice conversation
							</button>
						{/if}
						<SuggestedQuestions {suggestions} disabled={busy} onPick={(s) => send(s)} />
						<a
							href={resolve('/tutor/practice')}
							class="inline-block text-sm text-primary underline-offset-4 hover:underline"
							>Or generate a practice set →</a
						>
					</div>
				{/if}

				{#each messages as m (m.id)}
					<TutorMessage
						message={m}
						streaming={m.id === streamingId}
						canRegenerate={!busy && !voiceOn && m.id === lastAssistantId}
						canSpeak={voice.output}
						speaking={speakingId === m.id}
						onRegenerate={regenerate}
						onSpeak={() => speak(m)}
						onFeedback={(rating, reason) => feedback(m.id, rating, reason)}
					/>
				{/each}

				{#if statusLabel}
					<p class="text-sm text-ink-subtle animate-pulse" role="status">{statusLabel}</p>
				{/if}
				{#if error}
					<p class="text-sm text-danger" role="alert">{error}</p>
				{/if}
			</div>
		</div>

		<div class="max-w-3xl mx-auto w-full pt-2">
			{#if voiceOn}
				<VoiceConversation
					phase={voicePhase}
					level={voiceLevel}
					heard={voiceHeard}
					reply={speakableText(voiceReply, false)}
					muted={voiceMuted}
					canBargeIn={bargeInSupported}
					error={voiceError}
					onTap={tapVoice}
					onToggleMute={toggleMute}
					onEnd={endVoice}
					voices={voiceChoices}
					voice={tutorVoice ?? status?.voice?.default_voice ?? null}
					onVoiceChange={chooseVoice}
				/>
			{:else}
				<TutorComposer
					bind:text={composerText}
					{busy}
					{mode}
					modes={status.modes}
					canDictate={voice.input}
					{dictating}
					canTalk={voice.input && voice.output}
					onSend={(t) => send(t)}
					onStop={stop}
					onModeChange={changeMode}
					onDictate={toggleDictation}
					onTalk={startVoice}
				/>
			{/if}
			<p class="mt-1.5 text-[11px] text-ink-subtle text-center">
				AI can make mistakes. For study only, not medical advice.
			</p>
		</div>
	</div>

	{#if historyOpen}
		<ConversationHistory
			{conversations}
			activeId={active?.id ?? null}
			onSelect={openConversation}
			onDelete={remove}
			onClose={() => (historyOpen = false)}
		/>
	{/if}
{/if}
