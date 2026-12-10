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
	<div class="flex flex-wrap justify-center gap-2">
		{#each suggestions.slice(0, 4) as s (s)}
			<button
				type="button"
				class="border border-line px-3 py-2 text-sm text-ink-muted hover:text-ink hover:border-primary transition disabled:opacity-60 text-left"
				{disabled}
				onclick={() => onPick(s)}>{s}</button
			>
		{/each}
	</div>
{/if}
