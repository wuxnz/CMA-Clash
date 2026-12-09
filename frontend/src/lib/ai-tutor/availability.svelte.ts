// SPDX-FileCopyrightText: 2026 CMA Clash contributors
//
// SPDX-License-Identifier: MPL-2.0

/** Whether the AI tutor is turned on (fetched once per page load; entry points hide when it is off). */
import { browser } from '$app/environment';

export const tutorAvailability = $state({ checked: false, enabled: false });

let pending: Promise<void> | null = null;

export function checkTutorAvailability(): Promise<void> {
	if (!browser) return Promise.resolve();
	if (!pending) {
		pending = fetch('/api/v1/clash/ai/status', { credentials: 'include' })
			.then((r) => (r.ok ? r.json() : null))
			.then((s) => {
				tutorAvailability.enabled = Boolean(s?.enabled && s?.available);
			})
			.catch(() => {
				tutorAvailability.enabled = false;
			})
			.finally(() => {
				tutorAvailability.checked = true;
			});
	}
	return pending;
}
