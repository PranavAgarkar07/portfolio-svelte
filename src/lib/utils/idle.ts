/**
 * Run non-critical work (motion libraries, background CMS revalidation) when
 * the main thread is idle, or after `timeout` ms at the latest so the feature
 * still initialises on browsers without requestIdleCallback.
 */
export function onIdle(callback: () => void, timeout = 2500): () => void {
	if (typeof window === "undefined") return () => {};
	type IdleWindow = Window & {
		requestIdleCallback?: (cb: () => void, opts?: { timeout: number }) => number;
		cancelIdleCallback?: (id: number) => void;
	};
	const w = window as IdleWindow;
	if (typeof w.requestIdleCallback === "function") {
		const id = w.requestIdleCallback(() => callback(), { timeout });
		return () => w.cancelIdleCallback?.(id);
	}
	const id = window.setTimeout(callback, Math.min(timeout, 200));
	return () => window.clearTimeout(id);
}
