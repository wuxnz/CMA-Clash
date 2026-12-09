<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { Conversation } from '$lib/ai-tutor/api';

	interface Props {
		conversations: Conversation[];
		activeId: string | null;
		onSelect: (_id: string) => void;
		onNew: () => void;
		onDelete: (_id: string) => void;
	}

	let { conversations, activeId, onSelect, onNew, onDelete }: Props = $props();

	function when(iso: string | null): string {
		if (!iso) return '';
		const d = new Date(iso);
		const today = new Date();
		return d.toDateString() === today.toDateString()
			? d.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' })
			: d.toLocaleDateString([], { month: 'short', day: 'numeric' });
	}
</script>

<nav class="flex flex-col h-full min-h-0" aria-label="Tutor conversations">
	<button type="button" class="btn btn-primary btn-sm w-full" onclick={onNew}
		>New conversation</button
	>
	<ul class="mt-3 flex-1 min-h-0 overflow-y-auto overlay-scroll space-y-1">
		{#each conversations as c (c.id)}
			<li class="group flex items-stretch">
				<button
					type="button"
					class="flex-1 min-w-0 text-left px-3 py-2 text-sm border-l-2 transition {c.id ===
					activeId
						? 'border-primary bg-elevated text-ink'
						: 'border-transparent text-ink-muted hover:bg-elevated hover:text-ink'}"
					aria-current={c.id === activeId ? 'true' : undefined}
					onclick={() => onSelect(c.id)}
				>
					<span class="block truncate">{c.title}</span>
					<span class="block text-[11px] text-ink-subtle">{when(c.updated_at)}</span>
				</button>
				<button
					type="button"
					class="px-2 text-ink-subtle hover:text-danger opacity-100 sm:opacity-0 group-hover:opacity-100 focus:opacity-100"
					aria-label="Delete conversation {c.title}"
					onclick={() => onDelete(c.id)}>×</button
				>
			</li>
		{:else}
			<li class="px-3 py-2 text-sm text-ink-subtle">No conversations yet.</li>
		{/each}
	</ul>
</nav>
