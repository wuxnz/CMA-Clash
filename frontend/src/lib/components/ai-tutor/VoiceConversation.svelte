<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { Mic, MicOff, PhoneOff } from '@lucide/svelte';
	import type { VoicePhase } from '$lib/ai-tutor/voice';

	interface Props {
		phase: VoicePhase;
		level: number;
		heard: string;
		reply: string;
		muted: boolean;
		canBargeIn: boolean;
		error: string | null;
		onTap: () => void;
		onToggleMute: () => void;
		onEnd: () => void;
		voices?: string[];
		voice?: string | null;
		onVoiceChange?: (_voice: string) => void;
	}

	let {
		phase,
		level,
		heard,
		reply,
		muted,
		canBargeIn,
		error,
		onTap,
		onToggleMute,
		onEnd,
		voices = [],
		voice = null,
		onVoiceChange
	}: Props = $props();

	const label = $derived.by(() => {
		if (error) return error;
		if (muted) {
			return phase === 'speaking' || phase === 'thinking'
				? "Muted · the tutor can't hear you and won't be interrupted"
				: "Muted · the tutor can't hear you";
		}
		switch (phase) {
			case 'listening':
				return 'Listening…';
			case 'transcribing':
				return 'Got it…';
			case 'thinking':
				return 'Thinking…';
			case 'speaking':
				return canBargeIn
					? 'Speaking · just start talking to interrupt'
					: 'Speaking · tap to interrupt';
			default:
				return 'Tap the circle and start talking';
		}
	});
	const scale = $derived(phase === 'listening' ? 1 + Math.min(level, 1) * 0.45 : 1);
	const tail = $derived(reply.length > 220 ? '…' + reply.slice(-220) : reply);
</script>

<div
	class="border border-line bg-elevated px-4 pt-5 pb-4 flex flex-col items-center gap-3"
	role="group"
	aria-label="Voice conversation"
>
	<button
		type="button"
		class="relative w-24 h-24 rounded-full flex items-center justify-center focus-visible:ring-2 focus-visible:ring-primary/60"
		aria-label={label}
		onclick={onTap}
	>
		<span
			class="absolute inset-0 rounded-full bg-primary/15 transition-transform duration-100"
			style="transform: scale({scale})"
		></span>
		{#if phase === 'speaking'}
			<span class="absolute inset-2 rounded-full border-2 border-primary/40 animate-ping"
			></span>
		{/if}
		<span
			class="relative w-16 h-16 rounded-full transition-colors {muted
				? 'bg-ink-subtle/40'
				: phase === 'listening'
					? 'bg-primary'
					: phase === 'speaking'
						? 'bg-primary'
						: phase === 'idle'
							? 'bg-primary/50'
							: 'bg-primary/60 animate-pulse'}"
		></span>
	</button>

	<p class="text-sm {error ? 'text-danger' : 'text-ink'} text-center" aria-live="polite">
		{label}
	</p>

	<div class="w-full max-w-xl space-y-1.5 text-sm min-h-[2.5rem]" aria-live="polite">
		{#if heard}
			<p class="text-ink-muted">
				<span class="text-ink-subtle text-xs mr-1">You</span>{heard}
			</p>
		{/if}
		{#if tail && (phase === 'thinking' || phase === 'speaking')}
			<p class="text-ink"><span class="text-ink-subtle text-xs mr-1">Tutor</span>{tail}</p>
		{/if}
	</div>

	<div class="flex flex-wrap items-center justify-center gap-2">
		<button
			type="button"
			class="chip min-h-10 text-sm gap-1.5"
			aria-pressed={muted}
			onclick={onToggleMute}
		>
			{#if muted}<MicOff size={16} /> Unmute{:else}<Mic size={16} /> Mute{/if}
		</button>
		{#if voices.length > 1 && onVoiceChange}
			<label class="chip min-h-10 text-sm gap-1.5">
				<span class="sr-only">Tutor voice</span>
				<span aria-hidden="true" class="text-ink-subtle">Voice</span>
				<select
					class="bg-transparent text-ink outline-none"
					value={voice ?? voices[0]}
					onchange={(e) => onVoiceChange((e.currentTarget as HTMLSelectElement).value)}
				>
					{#each voices as v (v)}
						<option value={v}>{v.replace(/_v[\d.]+$/, '')}</option>
					{/each}
				</select>
			</label>
		{/if}
		<button type="button" class="chip min-h-10 text-sm gap-1.5 text-danger" onclick={onEnd}>
			<PhoneOff size={16} /> End
		</button>
	</div>
	<p class="text-[11px] text-ink-subtle">Esc ends the conversation. Headphones work best.</p>
</div>
