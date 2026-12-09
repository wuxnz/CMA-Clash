<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { browser } from '$app/environment';
	import { page } from '$app/state';
	import { resolve } from '$app/paths';
	import { navbarVisible } from '$lib/stores.svelte';
	import PracticeGenerator from '$lib/components/ai-tutor/PracticeGenerator.svelte';

	navbarVisible.visible = true;
	const params = page.url.searchParams;
</script>

<svelte:head>
	<title>CMA Clash: AI Practice</title>
</svelte:head>

<div class="max-w-3xl mx-auto w-full px-4 py-8">
	<a class="text-sm text-ink-muted hover:text-ink" href={resolve('/tutor')}>← AI Tutor</a>
	<p class="eyebrow mt-4">AI practice</p>
	<h1 class="text-2xl sm:text-3xl font-semibold text-ink tracking-tight mb-6">
		Generate practice questions
	</h1>
	{#if browser}
		<PracticeGenerator
			initialTopic={params.get('topic_slug')}
			initialCertification={params.get('certification_slug')}
			initialSessionId={params.get('session')}
		/>
	{/if}
</div>
