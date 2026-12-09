<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	interface Props {
		busy: boolean;
		disabled?: boolean;
		placeholder?: string;
		onSend: (_text: string) => void;
		onStop: () => void;
	}

	let {
		busy,
		disabled = false,
		placeholder = 'Ask a study question…',
		onSend,
		onStop
	}: Props = $props();

	let text = $state('');
	let textarea: HTMLTextAreaElement | undefined = $state();
	const MAX = 4000;

	function submit() {
		const value = text.trim();
		if (!value || busy || disabled) return;
		onSend(value);
		text = '';
		resize();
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
		textarea.style.height = `${Math.min(textarea.scrollHeight, 200)}px`;
	}

	export function focus() {
		textarea?.focus();
	}
</script>

<form
	class="flex items-end gap-2 border border-line bg-elevated p-2"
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
		oninput={resize}
		onkeydown={onKeydown}
		rows="1"
		maxlength={MAX}
		{placeholder}
		{disabled}
		class="flex-1 resize-none bg-transparent px-2 py-2 text-ink placeholder:text-ink-subtle outline-none min-h-11 max-h-[200px]"
	></textarea>
	{#if busy}
		<button type="button" class="btn btn-secondary btn-sm" onclick={onStop}>Stop</button>
	{:else}
		<button type="submit" class="btn btn-primary btn-sm" disabled={disabled || !text.trim()}
			>Send</button
		>
	{/if}
</form>
