// SPDX-FileCopyrightText: 2026 CMA Clash contributors
//
// SPDX-License-Identifier: MPL-2.0

/** AI tutor REST + streaming client (`/api/v1/clash/ai/*`). Provider keys never reach the browser. */

const BASE = '/api/v1/clash/ai';

export type TutorMode = 'explain' | 'socratic' | 'quiz_me' | 'quick_review';
export type ExplanationAction =
	| 'explain_correct'
	| 'explain_mine'
	| 'explain_all'
	| 'teach_concept'
	| 'similar_question'
	| 'hint';

export type ContextType =
	| 'general'
	| 'certification'
	| 'topic'
	| 'quiz'
	| 'quiz_question'
	| 'game_question'
	| 'practice'
	| 'study_card';

export type StudyCard = {
	question: string;
	choices: string[];
	correct_answer?: string | null;
	explanation?: string | null;
	source_title?: string | null;
	source_url?: string | null;
	category?: string | null;
};

export type TutorContextRequest = {
	context_type: ContextType;
	certification_slug?: string;
	topic_slug?: string;
	quiz_id?: string;
	question_index?: number;
	game_pin?: string;
	practice_id?: string;
	student_answer?: number | string;
	study_card?: StudyCard;
};

export type Citation = {
	marker: string;
	source_type: string;
	source_id: string;
	title: string;
	url: string | null;
	section: string | null;
	page_number: number | null;
	snippet: string;
	retrieved_at: string | null;
};

export type TutorMessage = {
	id: string;
	role: 'user' | 'assistant';
	content: string;
	status: string;
	model?: string | null;
	provider?: string | null;
	created_at?: string | null;
	citations: Citation[];
	action?: string | null;
	protected?: boolean;
};

export type ContextSummary = {
	context_type: ContextType;
	protected?: boolean;
	unavailable?: boolean;
	certification?: { slug: string; name: string };
	topic?: { slug: string; name: string };
	quiz?: { id: string; title: string };
	question?: { text: string; index: number | null; has_student_answer?: boolean };
};

export type Conversation = {
	id: string;
	title: string;
	context_type: ContextType;
	tutoring_mode: TutorMode;
	certification_id: string | null;
	topic_id: string | null;
	created_at: string | null;
	updated_at: string | null;
	context: ContextSummary | null;
	messages?: TutorMessage[];
};

export type TutorStatus = {
	enabled: boolean;
	available: boolean;
	signed_in: boolean;
	streaming: boolean;
	modes: { id: TutorMode; label: string }[];
	actions: { id: ExplanationAction; label: string }[];
	practice_xp_enabled: boolean;
	voice?: { enabled: boolean; server: boolean; voices?: string[]; default_voice?: string };
	disclaimer: string;
};

export type Recommendation = {
	topic_slug: string;
	topic_name: string;
	certification_slug: string | null;
	status: string;
	title: string;
	reason: string;
	study_path: string;
	quiz_id: string | null;
	practice_path: string | null;
	tutor_prompt: string;
};

export type PracticeQuestion = {
	index: number;
	question: string;
	choices: string[];
	format: 'multiple_choice' | 'true_false' | 'short_answer';
	difficulty: string;
	correct_answer?: string;
	explanation?: string;
	incorrect_explanations?: Record<string, string>;
	references?: { marker: string; title: string; url: string | null; publisher?: string | null }[];
	your_answer?: string | null;
	correct?: boolean | null;
};

export type PracticeSession = {
	id: string;
	difficulty: string;
	question_format: string;
	validation_status: string;
	question_count: number;
	questions: PracticeQuestion[];
	submitted: boolean;
	score_correct: number | null;
	score_total: number | null;
	xp_awarded: number;
	created_at: string | null;
	notice: string;
};

export class TutorApiError extends Error {
	status: number;
	code: string;

	constructor(status: number, code: string, message: string) {
		super(message);
		this.status = status;
		this.code = code;
	}
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
	let res: Response;
	try {
		res = await fetch(`${BASE}${path}`, {
			credentials: 'include',
			...init,
			headers: { 'Content-Type': 'application/json', ...(init.headers ?? {}) }
		});
	} catch {
		throw new TutorApiError(
			0,
			'network',
			'Network error. Check your connection and try again.'
		);
	}
	if (!res.ok) {
		let code = 'error';
		let message = `Request failed (${res.status})`;
		try {
			const body = await res.json();
			const detail = body?.detail;
			if (typeof detail === 'string') message = detail;
			else if (detail?.message) {
				message = detail.message;
				code = detail.code ?? code;
			}
		} catch {
			/* ignore */
		}
		if (res.status === 401) message = 'Sign in to use the AI tutor.';
		throw new TutorApiError(res.status, code, message);
	}
	return (await res.json()) as T;
}

export const tutorApi = {
	status: () => request<TutorStatus>('/status'),
	suggestions: (params: { certification_slug?: string; topic_slug?: string }) => {
		const q = new URLSearchParams();
		if (params.certification_slug) q.set('certification_slug', params.certification_slug);
		if (params.topic_slug) q.set('topic_slug', params.topic_slug);
		return request<{ suggestions: string[] }>(`/suggestions?${q}`);
	},
	listConversations: () => request<Conversation[]>('/conversations?limit=50'),
	getConversation: (id: string) => request<Conversation>(`/conversations/${id}`),
	createConversation: (context: TutorContextRequest, tutoring_mode: TutorMode = 'explain') =>
		request<Conversation>('/conversations', {
			method: 'POST',
			body: JSON.stringify({ context, tutoring_mode })
		}),
	updateConversation: (id: string, changes: { title?: string; tutoring_mode?: TutorMode }) =>
		request<Conversation>(`/conversations/${id}`, {
			method: 'PATCH',
			body: JSON.stringify(changes)
		}),
	deleteConversation: (id: string) =>
		request<{ deleted: boolean }>(`/conversations/${id}`, { method: 'DELETE' }),
	cancel: (id: string) =>
		request<{ cancelled: boolean }>(`/conversations/${id}/cancel`, { method: 'POST' }),
	feedback: (
		id: string,
		body: { message_id: string; rating: 1 | -1; reason?: string; comment?: string }
	) =>
		request<{ ok: boolean }>(`/conversations/${id}/feedback`, {
			method: 'POST',
			body: JSON.stringify(body)
		}),
	recommendations: () => request<{ recommendations: Recommendation[] }>('/recommendations'),
	usage: () =>
		request<{ messages_today: number; daily_limit: number; remaining_today: number | null }>(
			'/usage'
		),
	generatePractice: (body: {
		certification_slug?: string;
		topic_slug?: string;
		difficulty: string;
		count: number;
		question_format: string;
		focus?: string;
	}) =>
		request<PracticeSession>('/practice/generate', {
			method: 'POST',
			body: JSON.stringify(body)
		}),
	listPractice: () => request<PracticeSession[]>('/practice'),
	getPractice: (id: string) => request<PracticeSession>(`/practice/${id}`),
	submitPractice: (id: string, answers: (string | null)[]) =>
		request<PracticeSession>(`/practice/${id}/submit`, {
			method: 'POST',
			body: JSON.stringify({ answers })
		})
};

export type StreamHandlers = {
	onUserMessage?: (_m: TutorMessage) => void;
	onStatus?: (_label: string, _code: string) => void;
	onDelta?: (_text: string) => void;
	onReplace?: (_text: string) => void;
	onCitations?: (_items: Citation[]) => void;
	onDone?: (_m: TutorMessage) => void;
	onError?: (_code: string, _message: string) => void;
};

/** Parse a Server-Sent Events body from a fetch Response (POST streams can't use EventSource). */
export async function readSse(res: Response, handlers: StreamHandlers): Promise<void> {
	if (!res.body) return;
	const reader = res.body.getReader();
	const decoder = new TextDecoder();
	let buffer = '';
	const dispatch = (raw: string) => {
		const data = raw
			.split('\n')
			.filter((l) => l.startsWith('data:'))
			.map((l) => l.slice(5).trimStart())
			.join('\n');
		if (!data) return;
		let event: Record<string, any>;
		try {
			event = JSON.parse(data);
		} catch {
			return;
		}
		switch (event.type) {
			case 'user_message':
				handlers.onUserMessage?.(event.message);
				break;
			case 'status':
				handlers.onStatus?.(event.label, event.code);
				break;
			case 'delta':
				handlers.onDelta?.(event.text);
				break;
			case 'replace':
				handlers.onReplace?.(event.text);
				break;
			case 'citations':
				handlers.onCitations?.(event.items);
				break;
			case 'done':
				handlers.onDone?.(event.message);
				break;
			case 'error':
				handlers.onError?.(event.code, event.message);
				break;
		}
	};
	for (;;) {
		const { value, done } = await reader.read();
		if (done) break;
		buffer += decoder.decode(value, { stream: true });
		let idx: number;
		while ((idx = buffer.indexOf('\n\n')) !== -1) {
			dispatch(buffer.slice(0, idx));
			buffer = buffer.slice(idx + 2);
		}
	}
	if (buffer.trim()) dispatch(buffer);
}

async function streamPost(
	path: string,
	body: unknown,
	handlers: StreamHandlers,
	signal?: AbortSignal
) {
	let res: Response;
	try {
		res = await fetch(`${BASE}${path}`, {
			method: 'POST',
			credentials: 'include',
			headers: { 'Content-Type': 'application/json', Accept: 'text/event-stream' },
			body: JSON.stringify(body),
			signal
		});
	} catch (e) {
		if ((e as Error)?.name === 'AbortError') return;
		handlers.onError?.('network', 'Connection lost. Your conversation is saved; try again.');
		return;
	}
	if (!res.ok) {
		let message = `Request failed (${res.status})`;
		let code = 'error';
		try {
			const b = await res.json();
			if (typeof b?.detail === 'string') message = b.detail;
			else if (b?.detail?.message) {
				message = b.detail.message;
				code = b.detail.code ?? code;
			}
		} catch {
			/* ignore */
		}
		handlers.onError?.(code, message);
		return;
	}
	try {
		await readSse(res, handlers);
	} catch (e) {
		if ((e as Error)?.name === 'AbortError') return;
		handlers.onError?.(
			'network',
			'Connection lost. Your conversation is saved; reload to see the latest.'
		);
	}
}

export function sendMessage(
	conversationId: string,
	body: { content: string; action?: ExplanationAction; mode?: TutorMode; voice?: boolean },
	handlers: StreamHandlers,
	signal?: AbortSignal
) {
	return streamPost(
		`/conversations/${conversationId}/messages`,
		{ ...body, stream: true },
		handlers,
		signal
	);
}

export function regenerate(conversationId: string, handlers: StreamHandlers, signal?: AbortSignal) {
	return streamPost(
		`/conversations/${conversationId}/regenerate`,
		{ stream: true },
		handlers,
		signal
	);
}

/** Build a link to the tutor page with context. Large study-card payloads go through sessionStorage. */
export const STUDY_CARD_KEY = 'cmaclash:tutor-study-card';

export function tutorHref(
	ctx: Partial<TutorContextRequest> & { prompt?: string; action?: ExplanationAction }
) {
	const q = new URLSearchParams();
	if (ctx.study_card) {
		try {
			sessionStorage.setItem(STUDY_CARD_KEY, JSON.stringify(ctx.study_card));
		} catch {
			/* storage unavailable: the tutor opens without the card */
		}
		q.set('card', '1');
	}
	for (const key of [
		'context_type',
		'certification_slug',
		'topic_slug',
		'quiz_id',
		'question_index',
		'game_pin',
		'practice_id',
		'student_answer',
		'prompt',
		'action'
	] as const) {
		const v = (ctx as Record<string, unknown>)[key];
		if (v !== undefined && v !== null && v !== '') q.set(key, String(v));
	}
	return `/tutor?${q}`;
}
