<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import RandomizedPracticeTest from '$lib/study/RandomizedPracticeTest.svelte';
	import type { PageData } from './$types';

	let { data }: { data: PageData } = $props();
</script>

{#key data.deck.slug}
	<RandomizedPracticeTest
		title={data.deck.title}
		cards={data.deck.cards}
		categories={data.deck.categories}
		backHref="/study/{data.deck.slug}"
		backLabel="Study guide"
	/>
{/key}
