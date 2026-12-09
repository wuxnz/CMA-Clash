<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { X } from '@lucide/svelte';
	import type { VoicePhase } from '$lib/ai-tutor/voice';

	interface Props {
		phase: VoicePhase;
		level: number;
		heard: string;
		error: string | null;
		onTap: () => void;
		onEnd: () => void;
	}

	let { phase, level, heard, error, onTap, onEnd }: Props = $props();

	const LABELS: Record<VoicePhase, string> = {
		listening: 'Listening… tap when you’re done',
		transcribing: 'Got it…',
		thinking: 'Thinking…',
		speaking: 'Speaking… tap to interrupt',
		idle: 'Tap to talk'
	};
	const scale = $derived(phase === 'listening' ? 1 + level * 0.35 : 1);
</script>

<div
	class="border border-line bg-elevated px-4 py-5 flex flex-col items-center gap-3"
	role="group"
	aria-label="Voice conversation"
>
	<button
		type="button"
		class="relative w-20 h-20 rounded-full flex items-center justify-center focus-visible:ring-2 focus-visible:ring-primary/60"
		aria-label={LABELS[phase]}
		onclick={onTap}
	>
		<span
			class="absolute inset-0 rounded-full bg-primary/20 transition-transform duration-100"
			style="transform: scale({scale})"
		></span>
		<span
			class="relative w-14 h-14 rounded-full {phase === 'speaking'
				? 'bg-primary animate-pulse'
				: phase === 'listening'
					? 'bg-primary'
					: 'bg-primary/60 animate-pulse'}"
		></span>
	</button>
	<p class="text-sm text-ink" aria-live="polite">{error ?? LABELS[phase]}</p>
	{#if heard && (phase === 'listening' || phase === 'transcribing')}
		<p class="text-sm text-ink-muted text-center max-w-md line-clamp-2">“{heard}”</p>
	{/if}
	<button type="button" class="chip min-h-9 text-xs gap-1" onclick={onEnd}
		><X size={14} /> End voice</button
	>
</div>
