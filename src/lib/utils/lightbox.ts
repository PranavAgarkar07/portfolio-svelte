let lightboxPromise: Promise<any> | null = null;

/**
 * Lazily imports and initializes lightbox3 on first interaction so the
 * library JS and CSS stay completely out of the initial page load path.
 */
export async function openLightboxUrl(url: string, triggerEl?: HTMLElement | null): Promise<void> {
	try {
		if (!lightboxPromise) {
			lightboxPromise = Promise.all([
				import('lightbox3'),
				import('lightbox3/style.css'),
			]).then(([{ Lightbox }]) => {
				if (!(Lightbox as any).instance) {
					Lightbox.init({
						springOpen: { stiffness: 500, damping: 40, mass: 0.8 },
						springClose: { stiffness: 400, damping: 35, mass: 0.8 },
					});
				}
				return Lightbox;
			});
		}
		const Lightbox = await lightboxPromise;
		(Lightbox as any).instance.open(url, triggerEl ?? undefined);
	} catch {
		window.open(url, '_blank', 'noopener,noreferrer');
	}
}
