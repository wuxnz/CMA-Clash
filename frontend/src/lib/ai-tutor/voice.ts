// SPDX-FileCopyrightText: 2026 CMA Clash contributors
//
// SPDX-License-Identifier: MPL-2.0

/**
 * Voice conversation for the AI tutor.
 *
 * - Output: the reply is split into sentences while it streams in; each chunk is synthesized by the
 *   backend (ZenMux, streamed PCM) and scheduled gaplessly with Web Audio, so speech starts after the
 *   first sentence instead of after the whole answer.
 * - Input: one microphone stream stays open for the whole conversation. Voice activity detection
 *   ends a turn after a short pause, and speaking while the tutor talks interrupts it.
 * - Fallback: the browser's Web Speech APIs when server voice isn't configured.
 */

const BASE = '/api/v1/clash/ai/voice';

export type VoicePhase = 'listening' | 'transcribing' | 'thinking' | 'speaking' | 'idle';
export type VoiceSupport = { input: boolean; output: boolean; server: boolean };

export class VoiceError extends Error {}

// ---------------------------------------------------------------------------------------------
// Voice choice (kept per browser)

const VOICE_KEY = 'cmaclash.tutorVoice';

/** The student's chosen tutor voice, or null for the site default. */
export function getTutorVoice(): string | null {
	try {
		return localStorage.getItem(VOICE_KEY);
	} catch {
		return null;
	}
}

export function setTutorVoice(voice: string | null) {
	try {
		if (voice) localStorage.setItem(VOICE_KEY, voice);
		else localStorage.removeItem(VOICE_KEY);
	} catch {
		/* storage unavailable: the choice lasts for this page only */
	}
}

/** "Cindy_v3.1" -> "Cindy". */
export function voiceLabel(voice: string): string {
	return voice.replace(/_v[\d.]+$/, '');
}

// ---------------------------------------------------------------------------------------------
// Capability detection and text helpers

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
		typeof AudioContext !== 'undefined' &&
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

/**
 * Plain text for speech: no Markdown symbols, citation markers or URLs. Lines get a closing
 * period so list items are read with a pause; pass `terminate: false` for on-screen captions.
 */
export function speakableText(markdown: string, terminate = true): string {
	return (markdown || '')
		.replace(/```[\s\S]*?```/g, ' ')
		.replace(/\s*\[S\d{1,2}(?:\s*,\s*S\d{1,2})*\]/g, '')
		.replace(/\[S\d*$/g, '')
		.replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
		.replace(/https?:\/\/\S+/g, '')
		.replace(/`([^`]*)`/g, '$1')
		.replace(/^\s{0,3}#{1,6}\s*/gm, '')
		.replace(/^\s*>\s?/gm, '')
		.replace(/^\s*(?:[-*+]|\d+[.)])\s+/gm, '')
		.replace(/(\*\*|__|\*|_|~~)(.+?)\1/g, '$2')
		.replace(/[*_#>|]/g, ' ')
		.split('\n')
		.map((l) => l.trim())
		.filter(Boolean)
		.map((l, i, all) =>
			(!terminate && i === all.length - 1) || /[.!?:;,]$/.test(l) ? l : `${l}.`
		)
		.join(' ')
		.replace(/\s+/g, ' ')
		.trim();
}

/**
 * Splits streamed Markdown into speakable chunks at sentence boundaries. The first chunk is
 * released as early as possible so speech starts quickly; later chunks are a bit longer, which
 * sounds more natural and means fewer synthesis requests.
 */
/** How often the mic level is checked while listening or watching for interruptions. */
const TICK_MS = 30;

export class SentenceChunker {
	private buffer = '';
	private emitted = 0;

	/**
	 * Add text and return the chunks ready to speak. `eager` (playback about to run dry) lets any
	 * complete sentence go instead of waiting for a longer chunk, so speech has no gaps.
	 */
	push(text: string, eager = false): string[] {
		this.buffer += text;
		const out: string[] = [];
		for (;;) {
			const chunk = this.take(false, eager && out.length === 0);
			if (chunk === null) break;
			out.push(chunk);
		}
		return out;
	}

	flush(): string[] {
		const rest = this.take(true);
		return rest ? [rest] : [];
	}

	private take(final: boolean, eager = false): string | null {
		// Whole sentences, and several of them after the first, keep the voice's natural rhythm:
		// each chunk is synthesized separately, so tiny fragments sound choppy. The first sentence
		// still goes alone so speech starts quickly.
		const min = eager ? 16 : this.emitted === 0 ? 24 : 220;
		const boundary = /([.!?])(?:\s*\[S\d{1,2}(?:\s*,\s*S\d{1,2})*\])?(?=\s)|\n+/g;
		let cut = -1;
		let m: RegExpExecArray | null;
		while ((m = boundary.exec(this.buffer))) {
			const end = m.index + m[0].length;
			if (end >= min) {
				cut = end;
				break;
			}
		}
		if (cut === -1 && this.buffer.length > 360) {
			const soft = Math.max(
				this.buffer.lastIndexOf(', ', 360),
				this.buffer.lastIndexOf(' ', 360)
			);
			cut = soft > 80 ? soft + 1 : 360;
		}
		if (cut === -1 && final) cut = this.buffer.length;
		if (cut === -1) return null;
		const raw = this.buffer.slice(0, cut);
		this.buffer = this.buffer.slice(cut);
		const spoken = speakableText(raw);
		if (!spoken) return final ? null : this.take(final);
		this.emitted += 1;
		return spoken;
	}
}

// ---------------------------------------------------------------------------------------------
// Audio output

/** Sample rate of the backend's PCM (ZenMux returns 24 kHz). */
const SPEECH_RATE = 24000;
/** Length of the fade at the edges of each synthesized chunk, so they don't start or stop with a click. */
const EDGE_FADE_S = 0.008;

/** Gapless playback of raw 16-bit PCM chunks with Web Audio. */
export class PcmPlayer {
	readonly ctx: AudioContext;
	private out: GainNode;
	private nextTime = 0;
	private sources = new Set<AudioBufferSourceNode>();
	private idleWaiters: (() => void)[] = [];

	constructor() {
		// Running the context at the speech rate avoids resampling every block separately, which
		// leaves tiny discontinuities (pops) where the blocks meet.
		let ctx: AudioContext;
		try {
			ctx = new AudioContext({ sampleRate: SPEECH_RATE, latencyHint: 'playback' });
		} catch {
			ctx = new AudioContext();
		}
		this.ctx = ctx;
		this.out = ctx.createGain();
		this.out.gain.value = 0.9; // a little headroom so loud syllables don't clip
		this.out.connect(ctx.destination);
	}

	/** Must run inside a click/tap handler the first time (browser autoplay rules). */
	resume() {
		if (this.ctx.state !== 'running') void this.ctx.resume();
	}

	/**
	 * Queue samples right after what is already scheduled. `fadeIn`/`fadeOut` ramp the block's edges;
	 * a block that has to start after a gap (playback ran dry) is always faded in.
	 */
	schedule(
		samples: Int16Array,
		sampleRate: number,
		opts: { fadeIn?: boolean; fadeOut?: boolean } = {}
	) {
		if (!samples.length) return;
		const buffer = this.ctx.createBuffer(1, samples.length, sampleRate);
		const channel = buffer.getChannelData(0);
		for (let i = 0; i < samples.length; i++) channel[i] = samples[i] / 32768;
		const earliest = this.ctx.currentTime + 0.03;
		const afterGap = this.nextTime < earliest;
		const fade = Math.min(channel.length, Math.round(sampleRate * EDGE_FADE_S));
		if (opts.fadeIn || afterGap) {
			for (let i = 0; i < fade; i++) channel[i] *= i / fade;
		}
		if (opts.fadeOut) {
			for (let i = 0; i < fade; i++) channel[channel.length - 1 - i] *= i / fade;
		}
		const src = this.ctx.createBufferSource();
		src.buffer = buffer;
		src.connect(this.out);
		const start = afterGap ? earliest : this.nextTime;
		src.start(start);
		this.nextTime = start + buffer.duration;
		this.sources.add(src);
		src.onended = () => {
			this.sources.delete(src);
			if (this.sources.size === 0) this.notifyIdle();
		};
	}

	get playing(): boolean {
		return this.sources.size > 0;
	}

	/** Resolves once everything scheduled so far has finished playing. */
	/** Seconds of audio scheduled but not yet played. */
	ahead(): number {
		return Math.max(0, this.nextTime - this.ctx.currentTime);
	}

	idle(): Promise<void> {
		if (this.sources.size === 0) return Promise.resolve();
		return new Promise((resolve) => this.idleWaiters.push(resolve));
	}

	stop() {
		for (const src of this.sources) {
			src.onended = null;
			try {
				src.stop();
			} catch {
				/* already stopped */
			}
		}
		this.sources.clear();
		this.nextTime = 0;
		this.notifyIdle();
	}

	private notifyIdle() {
		const waiters = this.idleWaiters;
		this.idleWaiters = [];
		waiters.forEach((w) => w());
	}
}

function pickBrowserVoice(): SpeechSynthesisVoice | null {
	if (typeof window === 'undefined' || !('speechSynthesis' in window)) return null;
	const voices = window.speechSynthesis.getVoices();
	const us = voices.filter((v) => v.lang?.toLowerCase().startsWith('en-us'));
	const preferred = [
		'Google US English',
		'Samantha',
		'Ava',
		'Allison',
		'Microsoft Aria',
		'Microsoft Jenny'
	];
	for (const name of preferred) {
		const hit = us.find((v) => v.name.includes(name));
		if (hit) return hit;
	}
	return us[0] ?? null;
}

export type SpeechCallbacks = {
	/** First audio for this reply has started playing. */
	onStart?: () => void;
};

/**
 * Speaks a reply while it is being written: push() text deltas, then end(). `finished` resolves
 * when everything has been spoken, or as soon as stop() is called.
 */
export class StreamingSpeech {
	readonly finished: Promise<void>;
	private chunker = new SentenceChunker();
	private queue: string[] = [];
	private ended = false;
	private stopped = false;
	private started = false;
	private running = false;
	private useBrowser: boolean;
	private abort: AbortController | null = null;
	private resolveFinished!: () => void;
	private player: PcmPlayer | null;
	private callbacks: SpeechCallbacks;

	constructor(support: VoiceSupport, player: PcmPlayer | null, callbacks: SpeechCallbacks = {}) {
		this.player = player;
		this.callbacks = callbacks;
		this.useBrowser = !(support.server && player);
		this.finished = new Promise((resolve) => (this.resolveFinished = resolve));
	}

	push(delta: string) {
		if (this.stopped || this.ended) return;
		this.enqueue(this.chunker.push(delta, this.runningDry()));
	}

	/** Nothing waiting to be synthesized and under a second of audio left to play. */
	private runningDry(): boolean {
		if (this.queue.length) return false;
		if (this.useBrowser || !this.player) return !this.running;
		return this.player.ahead() < 1;
	}

	end() {
		if (this.stopped || this.ended) return;
		this.ended = true;
		this.enqueue(this.chunker.flush());
		if (!this.running && this.queue.length === 0) void this.finishWhenIdle();
	}

	/** Speak a complete text (read-aloud button). */
	speakAll(text: string) {
		this.push(text);
		this.end();
	}

	stop() {
		if (this.stopped) return;
		this.stopped = true;
		this.queue = [];
		this.abort?.abort();
		this.player?.stop();
		if (typeof window !== 'undefined' && 'speechSynthesis' in window)
			window.speechSynthesis.cancel();
		this.resolveFinished();
	}

	private enqueue(chunks: string[]) {
		if (!chunks.length) return;
		this.queue.push(...chunks);
		if (!this.running) void this.run();
	}

	private markStarted() {
		if (this.started || this.stopped) return;
		this.started = true;
		this.callbacks.onStart?.();
	}

	private async run() {
		this.running = true;
		while (!this.stopped && this.queue.length) {
			const chunk = this.queue.shift()!;
			if (!this.useBrowser) {
				try {
					await this.synthesize(chunk);
					continue;
				} catch (e) {
					if (this.stopped || (e as Error)?.name === 'AbortError') break;
					// Server voice failed: finish this reply with the browser voice if there is one.
					if (!('speechSynthesis' in window)) continue;
					this.useBrowser = true;
				}
			}
			this.speakBrowser(chunk);
		}
		this.running = false;
		if (this.ended && !this.stopped && this.queue.length === 0) await this.finishWhenIdle();
	}

	/** Stream one chunk's PCM from the backend into the player (synthesis runs ahead of playback). */
	private async synthesize(text: string) {
		this.abort = new AbortController();
		const res = await fetch(`${BASE}/speak`, {
			method: 'POST',
			credentials: 'include',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify({ text, voice: getTutorVoice() ?? undefined }),
			signal: this.abort.signal
		});
		if (res.status === 204) return;
		if (!res.ok || !res.body) throw new VoiceError(`speech failed (${res.status})`);
		const rate = Number(res.headers.get('X-Sample-Rate')) || SPEECH_RATE;
		const reader = res.body.getReader();
		const player = this.player!;
		// Hold more audio before starting when nothing is playing yet, so network jitter doesn't cut
		// the voice off mid-word; once playback is ahead, smaller blocks keep latency low.
		const blockBytes = () => Math.round(rate * (player.ahead() < 0.25 ? 0.3 : 0.15)) * 2;
		let pending: Uint8Array = new Uint8Array(0);
		let first = true;
		// Fade in the chunk's first block and out its last, so chunks meet without a click.
		const take = (bytes: Uint8Array, last = false): Uint8Array => {
			const even = bytes.length - (bytes.length % 2);
			if (!even) return bytes;
			player.schedule(new Int16Array(bytes.slice(0, even).buffer), rate, {
				fadeIn: first,
				fadeOut: last
			});
			first = false;
			this.markStarted();
			return bytes.slice(even);
		};
		for (;;) {
			const { value, done } = await reader.read();
			if (done) break;
			if (this.stopped) return;
			const merged = new Uint8Array(pending.length + value.length);
			merged.set(pending);
			merged.set(value, pending.length);
			pending = merged.length >= blockBytes() ? take(merged) : merged;
		}
		if (this.stopped) return;
		if (pending.length >= 2) take(pending, true);
	}

	private speakBrowser(text: string) {
		if (typeof window === 'undefined' || !('speechSynthesis' in window)) return;
		const u = new SpeechSynthesisUtterance(text);
		const v = pickBrowserVoice();
		if (v) u.voice = v;
		u.lang = v?.lang ?? 'en-US';
		u.rate = 1.03;
		u.onstart = () => this.markStarted();
		window.speechSynthesis.speak(u);
	}

	private async finishWhenIdle() {
		if (this.useBrowser && typeof window !== 'undefined' && 'speechSynthesis' in window) {
			while (
				!this.stopped &&
				(window.speechSynthesis.speaking || window.speechSynthesis.pending)
			) {
				await new Promise((r) => setTimeout(r, 120));
			}
		}
		if (this.player) await this.player.idle();
		this.resolveFinished();
	}
}

// ---------------------------------------------------------------------------------------------
// Audio input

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
	for (let i = 0; i < buf.length; i += 0x8000) {
		binary += String.fromCharCode(...buf.subarray(i, i + 0x8000));
	}
	return btoa(binary);
}

export async function transcribe(blob: Blob, format: string): Promise<string> {
	const audio = await blobToBase64(blob);
	const res = await fetch(`${BASE}/transcribe`, {
		method: 'POST',
		credentials: 'include',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify({ audio, format, language: navigator.language?.slice(0, 2) || 'en' })
	});
	if (!res.ok) {
		let message = 'Could not understand that. Try again.';
		try {
			message = (await res.json())?.detail?.message ?? message;
		} catch {
			/* ignore */
		}
		throw new VoiceError(message);
	}
	return (((await res.json()).text as string) ?? '').trim();
}

export type CaptureOptions = {
	onLevel?: (_level: number) => void;
	onSpeechStart?: () => void;
	/** Pause length that ends the turn. */
	endSilenceMs?: number;
	/** Give up if nothing is said for this long. */
	noSpeechMs?: number;
	maxMs?: number;
};

/**
 * One microphone stream for a whole voice conversation (no permission prompt or warm-up per turn),
 * with voice activity detection for turn-taking and barge-in.
 */
export class MicSession {
	private ctx: AudioContext;
	private analyser: AnalyserNode;
	private samples: Uint8Array<ArrayBuffer>;
	private noiseFloor = 0.015;
	private finishCurrent: (() => void) | null = null;
	private cancelled = false;
	private muted = false;
	private stream: MediaStream;

	private constructor(stream: MediaStream) {
		this.stream = stream;
		this.ctx = new AudioContext();
		this.analyser = this.ctx.createAnalyser();
		this.analyser.fftSize = 1024;
		this.ctx.createMediaStreamSource(stream).connect(this.analyser);
		this.samples = new Uint8Array(new ArrayBuffer(this.analyser.fftSize));
	}

	static async open(): Promise<MicSession> {
		try {
			const stream = await navigator.mediaDevices.getUserMedia({
				audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true }
			});
			return new MicSession(stream);
		} catch {
			throw new VoiceError(
				'Microphone access was blocked. Allow it in your browser settings to talk.'
			);
		}
	}

	/**
	 * Muted: the microphone track is switched off, so nothing is heard, recorded or sent, and
	 * talking can't interrupt the tutor.
	 */
	setMuted(muted: boolean) {
		this.muted = muted;
		this.stream.getAudioTracks().forEach((t) => (t.enabled = !muted));
	}

	level(): number {
		if (this.muted) return 0;
		this.analyser.getByteTimeDomainData(this.samples);
		let sum = 0;
		for (const v of this.samples) sum += ((v - 128) / 128) ** 2;
		return Math.min(1, Math.sqrt(sum / this.samples.length) * 4);
	}

	private speechThreshold() {
		return Math.max(0.06, this.noiseFloor * 3);
	}

	/** Record one utterance. Resolves with the audio, or null if nothing was said. */
	capture(opts: CaptureOptions = {}): Promise<{ blob: Blob; format: string } | null> {
		const endSilence = opts.endSilenceMs ?? 850;
		const noSpeech = opts.noSpeechMs ?? 12000;
		const maxMs = opts.maxMs ?? 60000;
		const { mime, format } = pickMimeType();
		const recorder = new MediaRecorder(this.stream, mime ? { mimeType: mime } : undefined);
		const chunks: Blob[] = [];
		recorder.ondataavailable = (e) => e.data.size && chunks.push(e.data);
		this.cancelled = false;

		return new Promise((resolve) => {
			let timer: ReturnType<typeof setInterval> | undefined;
			let speechMs = 0;
			let speaking = false;
			let silentSince = 0;
			let last = performance.now();
			const started = last;
			const finish = () => {
				clearInterval(timer);
				this.finishCurrent = null;
				opts.onLevel?.(0);
				if (recorder.state !== 'inactive') recorder.stop();
			};
			this.finishCurrent = finish;
			recorder.onstop = () => {
				if (this.cancelled || !speaking || !chunks.length) resolve(null);
				else resolve({ blob: new Blob(chunks, { type: mime || 'audio/webm' }), format });
			};
			const tick = () => {
				const now = performance.now();
				const dt = now - last;
				last = now;
				const level = this.level();
				opts.onLevel?.(level);
				const threshold = this.speechThreshold();
				if (level > threshold) {
					speechMs += dt;
					silentSince = 0;
					if (!speaking && speechMs > 120) {
						speaking = true;
						opts.onSpeechStart?.();
					}
				} else {
					if (!speaking) {
						speechMs = Math.max(0, speechMs - dt);
						// Track background noise while nobody is talking.
						this.noiseFloor = this.noiseFloor * 0.97 + level * 0.03;
					}
					if (speaking && !silentSince) silentSince = now;
				}
				const turnDone = speaking && silentSince && now - silentSince > endSilence;
				const gaveUp = !speaking && now - started > noSpeech;
				if (turnDone || gaveUp || now - started > maxMs) {
					finish();
				}
			};
			recorder.start(200);
			// A timer rather than requestAnimationFrame, which stops when the tab is hidden.
			timer = setInterval(tick, TICK_MS);
		});
	}

	/** End the current capture now (keeps what was said). */
	finish() {
		this.finishCurrent?.();
	}

	/** Abort the current capture (discards it). */
	cancel() {
		this.cancelled = true;
		this.finishCurrent?.();
	}

	/**
	 * Call `onBargeIn` when the student starts talking over the tutor. Uses a higher threshold than
	 * normal listening because echo cancellation leaves some of the tutor's own voice in the mic.
	 */
	watchForBargeIn(onBargeIn: () => void): () => void {
		let timer: ReturnType<typeof setInterval> | undefined;
		let loudMs = 0;
		let last = performance.now();
		let active = true;
		const threshold = Math.max(0.2, this.noiseFloor * 5);
		const tick = () => {
			if (!active) return;
			const now = performance.now();
			const dt = now - last;
			last = now;
			loudMs = this.level() > threshold ? loudMs + dt : Math.max(0, loudMs - dt * 0.5);
			if (loudMs > 260) {
				active = false;
				clearInterval(timer);
				onBargeIn();
			}
		};
		timer = setInterval(tick, TICK_MS);
		return () => {
			active = false;
			clearInterval(timer);
		};
	}

	close() {
		this.cancel();
		this.stream.getTracks().forEach((t) => t.stop());
		void this.ctx.close();
	}
}

/** Browser speech recognition for one turn (fallback when server voice isn't available). */
export function recognizeOnce(opts: {
	continuous?: boolean;
	onInterim?: (_text: string) => void;
}): { result: Promise<string>; stop: () => void; cancel: () => void } {
	const Ctor = browserRecognitionCtor();
	if (!Ctor) {
		return {
			result: Promise.reject(new VoiceError('Voice input is not supported in this browser.')),
			stop: () => {},
			cancel: () => {}
		};
	}
	const rec = new Ctor();
	rec.lang = navigator.language || 'en-US';
	rec.interimResults = true;
	rec.continuous = !!opts.continuous;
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
		};
		rec.onerror = (e: any) => {
			if (e?.error === 'no-speech' || e?.error === 'aborted') return;
			reject(
				new VoiceError(
					e?.error === 'not-allowed'
						? 'Microphone access was blocked. Allow it in your browser settings to talk.'
						: 'Voice input stopped unexpectedly.'
				)
			);
		};
		rec.onend = () => resolve(cancelled ? '' : finalText.trim());
	});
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

/** Dictation into the message box: records until a long pause or stop(). */
export function dictate(
	support: VoiceSupport,
	onInterim: (_text: string) => void
): { result: Promise<string>; stop: () => void; cancel: () => void } {
	if (support.server && canRecord()) {
		let session: MicSession | null = null;
		let stopped = false;
		const result = (async () => {
			session = await MicSession.open();
			if (stopped) {
				session.close();
				return '';
			}
			const captured = await session.capture({ endSilenceMs: 2500, noSpeechMs: 15000 });
			session.close();
			if (!captured) return '';
			return transcribe(captured.blob, captured.format);
		})();
		return {
			result,
			stop: () => {
				stopped = true;
				(session as MicSession | null)?.finish();
			},
			cancel: () => {
				stopped = true;
				(session as MicSession | null)?.close();
			}
		};
	}
	return recognizeOnce({ continuous: true, onInterim });
}
