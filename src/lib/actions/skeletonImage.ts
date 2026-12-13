/**
 * Svelte action that adds a shimmer skeleton state to an image's parent container
 * while the image is loading, and fades the image in once ready.
 *
 * Uses a MutationObserver on `src` so dynamic src swaps (e.g. modal slides)
 * also show the shimmer until the new image finishes decoding.
 */
export function skeletonImage(node: HTMLImageElement) {
	const container = node.parentElement;

	const markLoading = () => {
		container?.classList.add('is-img-loading');
		node.classList.add('is-img-pending');
		node.classList.remove('is-img-loaded');
	};

	const markDone = () => {
		container?.classList.remove('is-img-loading');
		node.classList.remove('is-img-pending');
		node.classList.add('is-img-loaded');
	};

	const sync = () => {
		if (node.complete && node.naturalWidth > 0) {
			markDone();
		} else if (node.getAttribute('src')) {
			markLoading();
		}
	};

	node.addEventListener('load', markDone);
	node.addEventListener('error', markDone);

	const observer = new MutationObserver((mutations) => {
		for (const m of mutations) {
			if (m.attributeName === 'src') {
				sync();
				break;
			}
		}
	});
	observer.observe(node, { attributes: true, attributeFilter: ['src'] });

	sync();

	return {
		destroy() {
			node.removeEventListener('load', markDone);
			node.removeEventListener('error', markDone);
			observer.disconnect();
			container?.classList.remove('is-img-loading');
			node.classList.remove('is-img-pending', 'is-img-loaded');
		},
	};
}
