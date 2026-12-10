<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { ArrowUp, Mic, Square, AudioLines } from '@lucide/svelte';
	import type { TutorMode } from '$lib/ai-tutor/api';

	interface Props {
		text: string;
		busy: boolean;
		mode: TutorMode;
		modes: { id: TutorMode; label: string }[];
		canDictate: boolean;
		dictating: boolean;
		canTalk: boolean;
		onSend: (_text: string) => void;
		onStop: () => void;
		onModeChange: (_mode: TutorMode) => void;
		onDictate: () => void;
		onTalk: () => void;
	}

	let {
		text = $bindable(),
		busy,
		mode,
		modes,
		canDictate,
		dictating,
		canTalk,
		onSend,
		onStop,
		onModeChange,
		onDictate,
		onTalk
	}: Props = $props();

	let textarea: HTMLTextAreaElement | undefined = $state();

	function submit() {
		const value = text.trim();
		if (!value || busy) return;
		onSend(value);
		text = '';
		queueMicrotask(resize);
	}

	function onKeydown(e: KeyboardEvent) {
		if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
			e.preventDefault();
			submit();
		}
	}

	function resize() {
		if (!textarea) return;
		textarea.style.height = 'auto';
		textarea.style.height = `${Math.min(textarea.scrollHeight, 180)}px`;
	}

	$effect(() => {
		void text;
		resize();
	});

	const iconBtn =
		'inline-flex items-center justify-center w-9 h-9 shrink-0 transition disabled:opacity-40 disabled:cursor-not-allowed';
</script>

<form
	class="border border-line bg-elevated focus-within:border-primary transition"
	onsubmit={(e) => {
		e.preventDefault();
		submit();
	}}
>
	<label for="tutor-input" class="sr-only">Message the tutor</label>
	<textarea
		id="tutor-input"
		bind:this={textarea}
		bind:value={text}
		onkeydown={onKeydown}
		rows="1"
		maxlength={4000}
		placeholder={dictating ? 'Listening…' : 'Ask anything about your studies'}
		class="block w-full resize-none bg-transparent px-4 pt-3 pb-1 text-ink placeholder:text-ink-subtle outline-none max-h-[180px]"
	></textarea>
	<div class="flex items-center gap-1 px-2 pb-2">
		<label class="sr-only" for="tutor-mode">Tutoring style</label>
		<select
			id="tutor-mode"
			class="bg-transparent text-xs text-ink-muted hover:text-ink px-2 py-1.5 outline-none cursor-pointer"
			value={mode}
			disabled={busy}
			onchange={(e) =>
				onModeChange((e.currentTarget as HTMLSelectElement).value as TutorMode)}
		>
			{#each modes as m (m.id)}<option value={m.id}>{m.label}</option>{/each}
		</select>
		<div class="flex-1"></div>
		{#if canDictate}
			<button
				type="button"
				class="{iconBtn} {dictating ? 'text-danger' : 'text-ink-muted hover:text-ink'}"
				aria-label={dictating ? 'Stop dictation' : 'Dictate'}
				title={dictating ? 'Stop dictation' : 'Dictate'}
				aria-pressed={dictating}
				disabled={busy}
				onclick={onDictate}
			>
				{#if dictating}<Square size={16} />{:else}<Mic size={18} />{/if}
			</button>
		{/if}
		{#if canTalk}
			<button
				type="button"
				class="inline-flex items-center gap-1.5 h-9 px-3 shrink-0 text-sm text-primary border border-primary/40 hover:bg-primary-soft transition disabled:opacity-40"
				aria-label="Start a voice conversation"
				title="Start a voice conversation"
				disabled={busy || dictating}
				onclick={onTalk}><AudioLines size={16} /> Talk</button
			>
		{/if}
		{#if busy}
			<button
				type="button"
				class="{iconBtn} bg-ink text-paper"
				aria-label="Stop generating"
				title="Stop"
				onclick={onStop}><Square size={14} /></button
			>
		{:else}
			<button
				type="submit"
				class="{iconBtn} bg-primary text-white"
				aria-label="Send"
				title="Send"
				disabled={!text.trim()}><ArrowUp size={18} /></button
			>
		{/if}
	</div>
</form>
