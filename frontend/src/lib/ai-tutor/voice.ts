// SPDX-FileCopyrightText: 2026 CMA Clash contributors
//
// SPDX-License-Identifier: MPL-2.0

/**
 * Voice input/output for the AI tutor.
 *
 * Server voice (ZenMux speech-to-text / text-to-speech through the backend) is used when the
 * backend reports it; otherwise the browser's built-in Web Speech APIs are used where available.
 */

const BASE = '/api/v1/clash/ai/voice';

export type VoicePhase = 'listening' | 'transcribing' | 'thinking' | 'speaking' | 'idle';

export type VoiceSupport = { input: boolean; output: boolean; server: boolean };

type SpeechRecognitionLike = {
	lang: string;
	interimResults: boolean;
	continuous: boolean;
	onresult: ((_e: any) => void) | null;
	onerror: ((_e: any) => void) | null;
	onend: (() => void) | null;
	start: () => void;
	stop: () => void;
	abort: () => void;
};

function browserRecognitionCtor(): (new () => SpeechRecognitionLike) | null {
	if (typeof window === 'undefined') return null;
	const w = window as unknown as Record<string, unknown>;
	return (w.SpeechRecognition ?? w.webkitSpeechRecognition ?? null) as
		| (new () => SpeechRecognitionLike)
		| null;
}

function canRecord(): boolean {
	return (
		typeof window !== 'undefined' &&
		typeof MediaRecorder !== 'undefined' &&
		!!navigator.mediaDevices?.getUserMedia
	);
}

export function detectVoiceSupport(serverVoice: boolean): VoiceSupport {
	const browserTts = typeof window !== 'undefined' && 'speechSynthesis' in window;
	return {
		server: serverVoice,
		input: (serverVoice && canRecord()) || !!browserRecognitionCtor(),
		output: serverVoice || browserTts
	};
}

/** Plain text for speech: no Markdown symbols, citation markers or URLs. */
export function speakableText(markdown: string): string {
	return (markdown || '')
		.replace(/```[\s\S]*?```/g, ' ')
		.replace(/\s*\[S\d{1,2}(?:\s*,\s*S\d{1,2})*\]/g, '')
		.replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
		.replace(/https?:\/\/\S+/g, '')
		.replace(/`([^`]*)`/g, '$1')
		.replace(/^\s{0,3}#{1,6}\s*/gm, '')
		.replace(/^\s*>\s?/gm, '')
		.replace(/^\s*(?:[-*+]|\d+[.)])\s+/gm, '')
		.replace(/(\*\*|__|\*|_|~~)(.+?)\1/g, '$2')
		.split('\n')
		.map((l) => l.trim())
		.filter(Boolean)
		.map((l) => (/[.!?:;]$/.test(l) ? l : `${l}.`))
		.join(' ')
		.replace(/\s+/g, ' ')
		.trim();
}

function pickMimeType(): { mime: string; format: string } {
	const options = [
		{ mime: 'audio/webm;codecs=opus', format: 'webm' },
		{ mime: 'audio/webm', format: 'webm' },
		{ mime: 'audio/mp4', format: 'm4a' },
		{ mime: 'audio/ogg;codecs=opus', format: 'ogg' }
	];
	for (const o of options) {
		if (MediaRecorder.isTypeSupported?.(o.mime)) return o;
	}
	return { mime: '', format: 'webm' };
}

async function blobToBase64(blob: Blob): Promise<string> {
	const buf = new Uint8Array(await blob.arrayBuffer());
	let binary = '';
	const chunk = 0x8000;
	for (let i = 0; i < buf.length; i += chunk) {
		binary += String.fromCharCode(...buf.subarray(i, i + chunk));
	}
	return btoa(binary);
}

export class VoiceError extends Error {}

export type ListenOptions = {
	/** Stop automatically after a pause in speech (hands-free conversation). */
	autoStop?: boolean;
	maxSeconds?: number;
	onLevel?: (_level: number) => void;
	onInterim?: (_text: string) => void;
	onPhase?: (_phase: 'listening' | 'transcribing') => void;
};

/**
 * One listening session. `result` resolves with the transcript ('' if nothing was said).
 * Call `stop()` to finish early (the audio so far is still transcribed) or `cancel()` to discard.
 */
export type ListenSession = { result: Promise<string>; stop: () => void; cancel: () => void };

export function listen(support: VoiceSupport, opts: ListenOptions = {}): ListenSession {
	if (support.server && canRecord()) return listenServer(opts);
	const Ctor = browserRecognitionCtor();
	if (Ctor) return listenBrowser(Ctor, opts);
	return {
		result: Promise.reject(new VoiceError('Voice input is not supported in this browser.')),
		stop: () => {},
		cancel: () => {}
	};
}

function listenServer(opts: ListenOptions): ListenSession {
	let stopFn = () => {};
	let cancelled = false;
	let cancelFn = () => {
		cancelled = true;
	};
	const result = (async () => {
		let stream: MediaStream;
		try {
			stream = await navigator.mediaDevices.getUserMedia({
				audio: { echoCancellation: true, noiseSuppression: true }
			});
		} catch {
			throw new VoiceError(
				'Microphone access was blocked. Allow it in your browser settings.'
			);
		}
		const { mime, format } = pickMimeType();
		const recorder = new MediaRecorder(stream, mime ? { mimeType: mime } : undefined);
		const chunks: Blob[] = [];
		recorder.ondataavailable = (e) => e.data.size && chunks.push(e.data);

		const ctx = new AudioContext();
		const analyser = ctx.createAnalyser();
		analyser.fftSize = 1024;
		ctx.createMediaStreamSource(stream).connect(analyser);
		const samples = new Uint8Array(analyser.fftSize);
		let raf = 0;
		let heardSpeech = false;
		let silentSince = 0;
		const started = performance.now();
		const maxMs = (opts.maxSeconds ?? 60) * 1000;

		const stopped = new Promise<void>((resolve) => (recorder.onstop = () => resolve()));
		const finish = () => {
			cancelAnimationFrame(raf);
			if (recorder.state !== 'inactive') recorder.stop();
		};
		stopFn = finish;
		cancelFn = () => {
			cancelled = true;
			finish();
		};

		const tick = () => {
			analyser.getByteTimeDomainData(samples);
			let sum = 0;
			for (const v of samples) sum += ((v - 128) / 128) ** 2;
			const level = Math.min(1, Math.sqrt(sum / samples.length) * 4);
			opts.onLevel?.(level);
			const now = performance.now();
			if (level > 0.08) {
				heardSpeech = true;
				silentSince = 0;
			} else if (heardSpeech && !silentSince) {
				silentSince = now;
			}
			const pauseDone =
				opts.autoStop && heardSpeech && silentSince && now - silentSince > 1300;
			const idleTooLong = opts.autoStop && !heardSpeech && now - started > 8000;
			if (pauseDone || idleTooLong || now - started > maxMs) {
				finish();
				return;
			}
			raf = requestAnimationFrame(tick);
		};

		opts.onPhase?.('listening');
		recorder.start(250);
		raf = requestAnimationFrame(tick);
		await stopped;
		stream.getTracks().forEach((t) => t.stop());
		void ctx.close();
		opts.onLevel?.(0);
		if (cancelled || !heardSpeech || chunks.length === 0) return '';

		opts.onPhase?.('transcribing');
		const audio = await blobToBase64(new Blob(chunks, { type: mime || 'audio/webm' }));
		const res = await fetch(`${BASE}/transcribe`, {
			method: 'POST',
			credentials: 'include',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify({
				audio,
				format,
				language: navigator.language?.slice(0, 2) || 'en'
			})
		});
		if (!res.ok) {
			let message = 'Could not transcribe that. Try again.';
			try {
				const body = await res.json();
				message = body?.detail?.message ?? message;
			} catch {
				/* ignore */
			}
			throw new VoiceError(message);
		}
		return ((await res.json()).text as string) ?? '';
	})();
	return { result, stop: () => stopFn(), cancel: () => cancelFn() };
}

function listenBrowser(Ctor: new () => SpeechRecognitionLike, opts: ListenOptions): ListenSession {
	const rec = new Ctor();
	rec.lang = navigator.language || 'en-US';
	rec.interimResults = true;
	rec.continuous = !opts.autoStop;
	let finalText = '';
	let cancelled = false;
	const result = new Promise<string>((resolve, reject) => {
		rec.onresult = (e: any) => {
			let interim = '';
			finalText = '';
			for (let i = 0; i < e.results.length; i++) {
				const r = e.results[i];
				if (r.isFinal) finalText += r[0].transcript;
				else interim += r[0].transcript;
			}
			opts.onInterim?.((finalText + ' ' + interim).trim());
			opts.onLevel?.(0.6);
		};
		rec.onerror = (e: any) => {
			if (e?.error === 'no-speech' || e?.error === 'aborted') return;
			reject(
				new VoiceError(
					e?.error === 'not-allowed'
						? 'Microphone access was blocked. Allow it in your browser settings.'
						: 'Voice input stopped unexpectedly.'
				)
			);
		};
		rec.onend = () => {
			opts.onLevel?.(0);
			resolve(cancelled ? '' : finalText.trim());
		};
	});
	opts.onPhase?.('listening');
	rec.start();
	return {
		result,
		stop: () => rec.stop(),
		cancel: () => {
			cancelled = true;
			rec.abort();
		}
	};
}

/** Plays tutor answers. Reuses one <audio> element so mobile browsers keep playback unlocked. */
export class Speaker {
	private audio: HTMLAudioElement | null = null;
	private url: string | null = null;
	private finish: (() => void) | null = null;
	private support: VoiceSupport;

	constructor(support: VoiceSupport) {
		this.support = support;
	}

	/** Call from a click/tap handler before the first automatic playback (iOS/Safari). */
	unlock() {
		if (!this.support.server && typeof window !== 'undefined' && 'speechSynthesis' in window) {
			window.speechSynthesis.speak(new SpeechSynthesisUtterance(''));
			return;
		}
		if (this.audio) return;
		this.audio = new Audio();
		this.audio.src =
			'data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YQAAAAA=';
		void this.audio.play().catch(() => {});
	}

	async speak(messageId: string | null, markdown: string): Promise<void> {
		this.stop();
		if (this.support.server && messageId && !messageId.startsWith('local-')) {
			try {
				return await this.speakServer(messageId);
			} catch {
				/* fall back to the browser voice below */
			}
		}
		if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
			await this.speakBrowser(speakableText(markdown));
		}
	}

	private async speakServer(messageId: string) {
		const res = await fetch(`${BASE}/speech`, {
			method: 'POST',
			credentials: 'include',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify({ message_id: messageId })
		});
		if (!res.ok) throw new VoiceError('speech failed');
		const blob = await res.blob();
		this.url = URL.createObjectURL(blob);
		this.audio ??= new Audio();
		const audio = this.audio;
		audio.src = this.url;
		await new Promise<void>((resolve, reject) => {
			this.finish = resolve;
			audio.onended = () => resolve();
			audio.onerror = () => reject(new VoiceError('playback failed'));
			audio.play().catch(reject);
		});
		this.cleanup();
	}

	private speakBrowser(text: string): Promise<void> {
		return new Promise((resolve) => {
			if (!text) return resolve();
			const u = new SpeechSynthesisUtterance(text);
			u.lang = navigator.language || 'en-US';
			u.rate = 1.02;
			u.onend = () => resolve();
			u.onerror = () => resolve();
			this.finish = resolve;
			window.speechSynthesis.speak(u);
		});
	}

	stop() {
		if (this.audio) {
			this.audio.pause();
			this.audio.currentTime = 0;
		}
		if (typeof window !== 'undefined' && 'speechSynthesis' in window)
			window.speechSynthesis.cancel();
		this.finish?.();
		this.finish = null;
		this.cleanup();
	}

	private cleanup() {
		if (this.url) URL.revokeObjectURL(this.url);
		this.url = null;
	}
}
