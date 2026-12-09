<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { onMount } from 'svelte';
	import { resolve } from '$app/paths';
	import type { Pathname } from '$app/types';
	import { tutorHref, type ExplanationAction, type TutorContextRequest } from '$lib/ai-tutor/api';
	import { checkTutorAvailability, tutorAvailability } from '$lib/ai-tutor/availability.svelte';

	interface Props {
		context: Partial<TutorContextRequest>;
		action?: ExplanationAction;
		prompt?: string;
		label?: string;
		newTab?: boolean;
		variant?: 'link' | 'button';
		/** chat = /tutor conversation, practice = AI practice generator for the topic/certification. */
		destination?: 'chat' | 'practice';
		class?: string;
	}

	let {
		context,
		action,
		prompt,
		label = 'Ask the AI tutor',
		newTab = false,
		variant = 'link',
		destination = 'chat',
		class: className = ''
	}: Props = $props();

	onMount(() => {
		void checkTutorAvailability();
	});

	// Built on click so study-card payloads are written to sessionStorage only when used.
	function open(e: MouseEvent) {
		let href = tutorHref({ ...context, action, prompt });
		if (destination === 'practice') {
			const parts: string[] = [];
			if (context.topic_slug)
				parts.push(`topic_slug=${encodeURIComponent(context.topic_slug)}`);
			if (context.certification_slug)
				parts.push(`certification_slug=${encodeURIComponent(context.certification_slug)}`);
			href = `/tutor/practice?${parts.join('&')}`;
		}
		(e.currentTarget as HTMLAnchorElement).href = resolve(href as Pathname);
	}
</script>

{#if tutorAvailability.enabled}
	<a
		href={resolve('/tutor')}
		onclick={open}
		target={newTab ? '_blank' : undefined}
		rel={newTab ? 'noopener' : undefined}
		class={variant === 'button'
			? `btn btn-secondary w-auto ${className}`
			: `text-sm text-primary underline underline-offset-4 hover:text-primary-hover ${className}`}
		>{label}</a
	>
{/if}
