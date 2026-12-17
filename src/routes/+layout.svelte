<script lang="ts">
    import { dev } from "$app/environment";
    import { base } from "$app/paths";
    import { API_BASE_URL } from "$lib/config";
    import { theme } from "$lib/stores/theme";
    import { scrollY } from "$lib/stores/scroll";
    import { onMount } from "svelte";
    import { afterNavigate, goto } from "$app/navigation";
    import { initAnalytics, pageview, trackVisit } from "$lib/analytics";
    import { onIdle } from "$lib/utils/idle";
    import type Lenis from "lenis";
    import Header from "$lib/components/Header.svelte";
    import InteractiveBackdrop from "$lib/components/InteractiveBackdrop.svelte";
    import { portfolioData } from "$lib/data";

    let { children } = $props();
    let { profile } = portfolioData;
    // Lenis instance is dynamically imported (F-P0-1) — type-only here so
    // the root layout never statically bundles gsap/lenis/lightbox.
    let lenis: Lenis | null = null;

    function getDocumentTop(el: HTMLElement): number {
        let top = 0;
        let current: HTMLElement | null = el;
        while (current) {
            top += current.offsetTop;
            current = current.offsetParent as HTMLElement | null;
        }
        return top;
    }

    onMount(() => {
        let cleanup: (() => void) | undefined;
        let cancelled = false;
        let cancelMotionIdle: (() => void) | null = null;
        (async () => {
            let gsapInstance: any = null;
            let tickerCb: ((time: number) => void) | null = null;
            const hash = window.location.hash.slice(1);
            initAnalytics();
            pageview(window.location.pathname);
            trackVisit(window.location.pathname);

        function applyTheme(value: 'dark' | 'light') {
            document.getElementById('theme-guard')?.remove();
            // The inline script in app.html already set the class before
            // hydration. Only run the transition guard when the class really
            // has to change (user toggle / OS preference) — the initial
            // subscribe used to force a synchronous layout on first paint.
            const wantsLight = value === 'light';
            if (document.body.classList.contains('light-mode') === wantsLight) return;
            const style = document.createElement('style');
            style.id = 'theme-guard';
            style.textContent = '*,*::before,*::after{transition-duration:0s!important;transition-property:none!important;animation-duration:0s!important}';
            document.head.appendChild(style);
            document.body.offsetHeight;
            if (value === 'light') {
                document.body.classList.add('light-mode');
            } else {
                document.body.classList.remove('light-mode');
            }
            requestAnimationFrame(() => {
                document.getElementById('theme-guard')?.remove();
            });
        }
        const unsub = theme.subscribe(applyTheme);
        const prefersReducedMotion = window.matchMedia(
            "(prefers-reduced-motion: reduce)",
        ).matches;

        // Service worker disabled — was causing stale JS cache issues
        // if ("serviceWorker" in navigator && import.meta.env.PROD) {
        //     navigator.serviceWorker.register(`${base}/service-worker.js`);
        // }

        if (!import.meta.env.PROD && "web-vital" in navigator === false && "PerformanceObserver" in window) {
            try {
                new PerformanceObserver((list) => {
                    for (const entry of list.getEntries()) {
                        const perfEntry = entry as PerformanceEntry & { hadRecentInput?: boolean; value?: number; processingStart?: number };
                        if (entry.entryType === "largest-contentful-paint") {
                            console.log("LCP:", entry.startTime);
                        }
                        if (entry.entryType === "layout-shift" && !perfEntry.hadRecentInput) {
                            console.log("CLS:", perfEntry.value);
                        }
                        if (entry.entryType === "first-input") {
                            console.log("FID:", (perfEntry.processingStart ?? 0) - entry.startTime);
                        }
                    }
                }).observe({ type: "largest-contentful-paint", buffered: true });
                new PerformanceObserver((list) => {
                    let cls = 0;
                    for (const entry of list.getEntries()) {
                        const perfEntry = entry as PerformanceEntry & { hadRecentInput?: boolean; value?: number };
                        if (!perfEntry.hadRecentInput) cls += (perfEntry.value ?? 0);
                    }
                    console.log("CLS total:", cls);
                }).observe({ type: "layout-shift", buffered: true });
            } catch {}
        }

        // F-P0-1: Activate non-blocking external CSS (icon font) after first paint.
        document.querySelectorAll('link[data-async-css]').forEach((el) => {
            (el as HTMLLinkElement).media = 'all';
        });

        const isTouchDevice = "ontouchstart" in window || navigator.maxTouchPoints > 0;

        // F-P0-1: gsap/lenis dynamically imported on idle, gated on
        // full-motion desktop, so they do not compete with hydration/LCP.
        if (!prefersReducedMotion && !isTouchDevice) {
            cancelMotionIdle = onIdle(() => {
                void (async () => {
                    if (cancelled) return;
                    try {
                        const [{ default: Lenis }, motion] = await Promise.all([
                            import("lenis"),
                            import("$lib/motion"),
                        ]);
                        const mods = await motion.ensureGsap();
                        if (cancelled) return;
                        if (mods) {
                            const { gsap, ScrollTrigger } = mods;
                            gsapInstance = gsap;
                            document.documentElement.classList.add("lenis-active");
                            lenis = new Lenis({
                                duration: 1.2,
                                easing: (t: number) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
                                orientation: "vertical",
                                gestureOrientation: "vertical",
                                smoothWheel: true,
                            });

                            lenis.on("scroll", ScrollTrigger.update);

                            tickerCb = (time: number) => {
                                lenis!.raf(time * 1000);
                                scrollY.set(lenis!.scroll);
                            };
                            gsapInstance.ticker.add(tickerCb);
                        }
                    } catch {}
                })();
            }, 2000);
        }

        const initialHash = window.location.hash.slice(1);
        if (initialHash && initialHash !== 'token') {
            requestAnimationFrame(() => {
                const el = document.getElementById(initialHash);
                if (el) {
                    if (lenis) {
                        lenis.scrollTo(getDocumentTop(el), { duration: 0 });
                    } else {
                        el.scrollIntoView();
                    }
                }
            });
        }

            function handleAnchorClick(e: Event) {
            if (prefersReducedMotion) return;
            const target = e.currentTarget as HTMLAnchorElement;
            const href = target.getAttribute("href");
            if (!href || !href.startsWith("#")) return;
            const id = href.slice(1);
            const el = document.getElementById(id);
            if (!el) return;
            e.preventDefault();
            if (lenis) {
                const targetY = getDocumentTop(el);
                lenis.scrollTo(targetY, { duration: 1.2 });
            } else {
                el.scrollIntoView({ behavior: "smooth" });
            }
        }

        document.querySelectorAll('a[href^="#"]').forEach((a) => {
            a.addEventListener("click", handleAnchorClick);
        });

        const cardListeners: Array<{ el: Element; handler: (e: Event) => void }> = [];
        const cards = document.querySelectorAll(
            ".aero-card, .btn, .terminal-wrapper, .nav-links a, .mobile-menu-btn",
        );
        cards.forEach((card) => {
            const handler = (e: Event) => {
                if (prefersReducedMotion) return;
                const rect = (e.currentTarget as HTMLElement).getBoundingClientRect();
                (card as HTMLElement).style.setProperty("--x", `${rect.width / 2}px`);
                (card as HTMLElement).style.setProperty("--y", `${rect.height / 2}px`);
            };
            card.addEventListener("mouseenter", handler);
            cardListeners.push({ el: card, handler });
        });

            cleanup = () => {
                unsub();
                document.querySelectorAll('a[href^="#"]').forEach((a) => {
                    a.removeEventListener("click", handleAnchorClick);
                });
                cardListeners.forEach(({ el, handler }) => {
                    el.removeEventListener("mouseenter", handler);
                });
                document.documentElement.classList.remove("lenis-active");
                lenis?.destroy();
                if (gsapInstance && tickerCb) gsapInstance.ticker.remove(tickerCb);
            };
        })();
        return () => {
            cancelled = true;
            cancelMotionIdle?.();
            cleanup?.();
        };
    });

    afterNavigate((navigation) => {
        const toUrl = navigation.to?.url;
        const fromUrl = navigation.from?.url;
        if (toUrl && fromUrl && toUrl.pathname !== fromUrl.pathname) {
            pageview(toUrl.pathname);
            trackVisit(toUrl.pathname);
        }
        const hash = (navigation.to as { hash?: string } | null)?.hash;
        if (!hash) return;
        const el = document.getElementById(hash);
        if (!el) return;
        if (lenis) {
            const targetY = getDocumentTop(el);
            requestAnimationFrame(() => {
                lenis!.scrollTo(targetY, { duration: 1.2 });
            });
        } else {
            el.scrollIntoView({ behavior: 'smooth' });
        }
    });
    const connectOrigins = [
        "'self'",
        "https://pranavportfolioapi-gza2e7a3ekb2accv.indiasouthcentral-01.azurewebsites.net",
        "https://agarkar.tech",
        "https://api.github.com",
        ...(API_BASE_URL ? [API_BASE_URL] : []),
        ...(dev ? ["http://localhost:8000", "http://127.0.0.1:8000"] : []),
    ];
    const connectSrc = [...new Set(connectOrigins)].join(" ");
    const imgSrc = dev
        ? "'self' data: https: http://localhost:8000 http://127.0.0.1:8000"
        : "'self' data: https:";
    const cspContent = `default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; font-src 'self' https: data:; img-src ${imgSrc}; connect-src ${connectSrc}; frame-src 'none'; object-src 'none'; base-uri 'self'`;
</script>

<svelte:head>
    <!-- Content Security Policy (static-site meta-tag variant) -->
    <meta http-equiv="content-security-policy" content={cspContent} />

    <meta name="theme-color" content="#030405" />
    <link rel="sitemap" type="application/xml" href="https://agarkar.tech/sitemap.xml" />

    <!-- JSON-LD Structured Data (Person Schema) -->
    {@html `<script type="application/ld+json">${JSON.stringify({
        "@context": "https://schema.org",
        "@type": "Person",
        "name": "Pranav Agarkar",
        "url": "https://agarkar.tech/",
        "jobTitle": "Fullstack Developer",
        "description": "B.Tech CSE student building production-grade systems with Go, Django, and modern frontend frameworks.",
        "knowsAbout": ["Django", "React", "Svelte", "SvelteKit", "Go", "Python", "JavaScript", "TypeScript", "PostgreSQL", "P2P Networking", "Machine Learning"],
        "sameAs": [
            "https://github.com/PranavAgarkar07",
            "https://www.linkedin.com/in/pranavagarkar",
            "https://x.com/PranavAgarkar18"
        ]
    }).replace(/</g, '\\u003c')}</script>`}

    <!-- Preconnects -->
    <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin="anonymous" />
    <!-- Runtime data/media origins (project telemetry + image CDN) -->
    <link rel="preconnect" href={new URL(API_BASE_URL).origin} crossorigin="anonymous" />
    <link rel="dns-prefetch" href="https://br-withered-term-bic6fi8a.storage.c-5.ap-southeast-1.aws.neon.tech" />

    <!-- Brand fonts are self-hosted (declared in styles.critical.css). Preload
         the two faces used above the fold so the h1/tagline paint with the
         final typeface instead of swapping after first paint. -->
    <link rel="preload" as="font" type="font/woff2" href="{base}/fonts/clash-display-700.woff2" crossorigin="anonymous" />
    <link rel="preload" as="font" type="font/woff2" href="{base}/fonts/space-grotesk-latin.woff2" crossorigin="anonymous" />

    <!-- Critical CSS (blocking, above-the-fold) -->
    <link rel="stylesheet" href="{base}/styles.critical.css?v={__CSS_BUILD__}" />

    <!-- Full CSS is fetched at high priority alongside the critical sheet, then
         applied via the inline flip in app.html once parsed. -->
    <link rel="preload" as="style" href="{base}/styles.css?v={__CSS_BUILD__}" />
    <link
        rel="stylesheet"
        href="{base}/styles.css?v={__CSS_BUILD__}"
        media="print"
        data-defer-css
    />
    <noscript>
        <link rel="stylesheet" href="{base}/styles.css?v={__CSS_BUILD__}" />
    </noscript>

    <!-- Light mode CSS (kept blocking so light-theme users never flash dark) -->
    <link rel="stylesheet" href="{base}/light-mode.css?v={__CSS_BUILD__}" />

    <!-- Icon CSS (below-the-fold icons, loaded non-blockingly) -->
    <link
        rel="stylesheet"
        href="https://cdn.jsdelivr.net/gh/devicons/devicon@v2.18.0/devicon.min.css"
        media="print"
        data-async-css
    />

    <!-- Prevent FOIT on icon fonts -->
    <style>
        @font-face { font-family: "devicon"; font-display: swap; }
    </style>
    <style>
        .lightbox3-overlay { --lb-image-border-radius: 0px; }
    </style>
</svelte:head>


<InteractiveBackdrop />

<svelte:body />

<a href="#main-content" class="skip-link">Skip to main content</a>

<Header {profile} />

{@render children()}


