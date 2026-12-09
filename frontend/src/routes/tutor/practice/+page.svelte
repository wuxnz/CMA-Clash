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

<div class="max-w-2xl mx-auto w-full px-4 py-8">
	<a class="text-sm text-ink-muted hover:text-ink" href={resolve('/tutor')}>← AI Tutor</a>
	<h1 class="text-2xl sm:text-3xl font-semibold text-ink tracking-tight mt-4 mb-6">
		Practice set
	</h1>
	{#if browser}
		<PracticeGenerator
			initialTopic={params.get('topic_slug')}
			initialCertification={params.get('certification_slug')}
			initialSessionId={params.get('session')}
		/>
	{/if}
</div>
