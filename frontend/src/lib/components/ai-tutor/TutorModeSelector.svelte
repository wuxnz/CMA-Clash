<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { TutorMode } from '$lib/ai-tutor/api';

	interface Props {
		modes: { id: TutorMode; label: string }[];
		value: TutorMode;
		disabled?: boolean;
		onChange: (_mode: TutorMode) => void;
	}

	let { modes, value, disabled = false, onChange }: Props = $props();
</script>

<div class="flex gap-1 overflow-x-auto overlay-scroll" role="radiogroup" aria-label="Tutoring mode">
	{#each modes as mode (mode.id)}
		<button
			type="button"
			role="radio"
			aria-checked={value === mode.id}
			class="chip min-h-9 text-xs {value === mode.id ? 'chip-active' : ''}"
			{disabled}
			onclick={() => onChange(mode.id)}>{mode.label}</button
		>
	{/each}
</div>
