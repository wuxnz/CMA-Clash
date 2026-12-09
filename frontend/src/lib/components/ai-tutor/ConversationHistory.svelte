<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { X } from '@lucide/svelte';
	import type { Conversation } from '$lib/ai-tutor/api';

	interface Props {
		conversations: Conversation[];
		activeId: string | null;
		onSelect: (_id: string) => void;
		onDelete: (_id: string) => void;
		onClose: () => void;
	}

	let { conversations, activeId, onSelect, onDelete, onClose }: Props = $props();

	function when(iso: string | null): string {
		if (!iso) return '';
		const d = new Date(iso);
		return d.toDateString() === new Date().toDateString()
			? d.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' })
			: d.toLocaleDateString([], { month: 'short', day: 'numeric' });
	}
</script>

<div
	class="fixed inset-0 z-50 flex"
	role="dialog"
	aria-modal="true"
	aria-label="Past conversations"
>
	<button type="button" class="absolute inset-0 bg-black/40" aria-label="Close" onclick={onClose}
	></button>
	<nav class="relative w-80 max-w-[85vw] h-full bg-paper border-r border-line flex flex-col">
		<div class="flex items-center justify-between px-4 py-3 border-b border-line">
			<h2 class="text-sm font-semibold text-ink">Past conversations</h2>
			<button
				type="button"
				class="w-8 h-8 inline-flex items-center justify-center text-ink-muted hover:text-ink"
				aria-label="Close"
				onclick={onClose}><X size={16} /></button
			>
		</div>
		<ul class="flex-1 min-h-0 overflow-y-auto overlay-scroll py-2">
			{#each conversations as c (c.id)}
				<li class="group flex items-stretch">
					<button
						type="button"
						class="flex-1 min-w-0 text-left px-4 py-2 text-sm transition {c.id ===
						activeId
							? 'bg-elevated text-ink'
							: 'text-ink-muted hover:bg-elevated hover:text-ink'}"
						aria-current={c.id === activeId ? 'true' : undefined}
						onclick={() => onSelect(c.id)}
					>
						<span class="block truncate">{c.title}</span>
						<span class="block text-[11px] text-ink-subtle">{when(c.updated_at)}</span>
					</button>
					<button
						type="button"
						class="px-3 text-ink-subtle hover:text-danger sm:opacity-0 group-hover:opacity-100 focus:opacity-100"
						aria-label="Delete {c.title}"
						onclick={() => onDelete(c.id)}><X size={14} /></button
					>
				</li>
			{:else}
				<li class="px-4 py-2 text-sm text-ink-subtle">No conversations yet.</li>
			{/each}
		</ul>
	</nav>
</div>
