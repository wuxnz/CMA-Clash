<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	interface Props {
		suggestions: string[];
		disabled?: boolean;
		onPick: (_text: string) => void;
	}

	let { suggestions, disabled = false, onPick }: Props = $props();
</script>

{#if suggestions.length}
	<div class="grid sm:grid-cols-2 gap-2">
		{#each suggestions as s (s)}
			<button
				type="button"
				class="text-left border border-line px-4 py-3 text-sm text-ink hover:border-primary hover:bg-elevated transition disabled:opacity-60"
				{disabled}
				onclick={() => onPick(s)}>{s}</button
			>
		{/each}
	</div>
{/if}
