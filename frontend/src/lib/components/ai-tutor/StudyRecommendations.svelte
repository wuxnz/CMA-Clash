<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { onMount } from 'svelte';
	import { resolve } from '$app/paths';
	import type { Pathname } from '$app/types';
	import { tutorApi, tutorHref, type Recommendation } from '$lib/ai-tutor/api';
	import { checkTutorAvailability, tutorAvailability } from '$lib/ai-tutor/availability.svelte';

	let items = $state<Recommendation[]>([]);
	let loaded = $state(false);

	onMount(async () => {
		await checkTutorAvailability();
		if (!tutorAvailability.enabled) return;
		try {
			items = (await tutorApi.recommendations()).recommendations;
		} catch {
			items = [];
		}
		loaded = true;
	});
</script>

{#if tutorAvailability.enabled && loaded}
	<section class="mt-12">
		<h2 class="eyebrow">Study next</h2>
		{#if items.length === 0}
			<p class="text-sm text-ink-muted mt-3">
				Answer more questions to get personalized recommendations, or
				<a href={resolve('/tutor')} class="text-ink link-hover">ask the AI tutor</a>.
			</p>
		{:else}
			<ul class="mt-4 space-y-4">
				{#each items.slice(0, 3) as rec (rec.topic_slug)}
					<li class="text-sm">
						<a
							href={resolve(rec.study_path as Pathname)}
							class="text-ink link-hover font-medium">{rec.title}</a
						>
						<p class="text-xs text-ink-muted mt-0.5">{rec.reason}</p>
						<div class="mt-1 flex gap-3 text-xs">
							{#if rec.practice_path}
								<a
									href={resolve(rec.practice_path as Pathname)}
									class="text-primary link-hover">Practice</a
								>
							{/if}
							<a
								href={resolve(
									tutorHref({
										context_type: 'topic',
										topic_slug: rec.topic_slug,
										prompt: rec.tutor_prompt
									}) as Pathname
								)}
								class="text-primary link-hover">Review with tutor</a
							>
						</div>
					</li>
				{/each}
			</ul>
		{/if}
	</section>
{/if}
