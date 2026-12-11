<script lang="ts">
    import { dev } from "$app/environment";
    import { base } from "$app/paths";
    import { API_BASE_URL } from "$lib/config";
    import { theme } from "$lib/stores/theme";
    import { scrollY } from "$lib/stores/scroll";
    import { onMount } from "svelte";
    import { afterNavigate, goto } from "$app/navigation";
    import { initAnalytics, pageview } from "$lib/analytics";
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
        (async () => {
            let gsapInstance: any = null;
            let tickerCb: ((time: number) => void) | null = null;
            const hash = window.location.hash.slice(1);
            initAnalytics();
            pageview(window.location.pathname);

        function applyTheme(value: 'dark' | 'light') {
            document.getElementById('theme-guard')?.remove();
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

        // F-P0-1: lightbox3 is dynamically imported only when lightbox
        // targets exist on the page (keeps it out of /admin + touch paths).
        if (document.querySelector("[data-lightbox]")) {
            try {
                const [{ Lightbox }] = await Promise.all([
                    import("lightbox3"),
                    import("lightbox3/style.css"),
                ]);
                Lightbox.init({
                    springOpen: { stiffness: 500, damping: 40, mass: 0.8 },
                    springClose: { stiffness: 400, damping: 35, mass: 0.8 },
                });
            } catch {}
        }

        const isTouchDevice = "ontouchstart" in window || navigator.maxTouchPoints > 0;

        // F-P0-1: gsap/lenis dynamically imported, gated on full-motion desktop.
        if (!prefersReducedMotion && !isTouchDevice) {
            try {
                const [{ default: Lenis }, motion] = await Promise.all([
                    import("lenis"),
                    import("$lib/motion"),
                ]);
                const mods = await motion.ensureGsap();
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
        return () => cleanup?.();
    });

    afterNavigate((navigation) => {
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
    const cspContent = `default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdn.jsdelivr.net; font-src 'self' https: data:; img-src ${imgSrc}; connect-src ${connectSrc}; frame-src 'none'; object-src 'none'; base-uri 'self'`;
</script>

<svelte:head>
    <!-- Content Security Policy (static-site meta-tag variant) -->
    <meta http-equiv="content-security-policy" content={cspContent} />

    <!-- Primary Meta -->
    <title>Pranav Agarkar | Fullstack Developer</title>
    <meta name="description" content="Portfolio of Pranav Agarkar | Fullstack Developer specializing in Django, React, Svelte, and Go. Building fast, modern web apps." />
    <meta name="keywords" content="Pranav Agarkar, Fullstack Developer, Django, React, Svelte, Go, SvelteKit, portfolio, web developer, India" />
    <meta name="author" content="Pranav Agarkar" />
    <meta name="robots" content="index, follow" />
    <meta name="theme-color" content="#030405" />
    <link rel="canonical" href="https://agarkar.tech/" />
    <link rel="sitemap" type="application/xml" href="https://agarkar.tech/sitemap.xml" />

    <!-- Open Graph (Facebook, LinkedIn, WhatsApp previews) -->
    <meta property="og:type" content="website" />
    <meta property="og:url" content="https://agarkar.tech/" />
    <meta property="og:title" content="Pranav Agarkar | Fullstack Developer" />
    <meta property="og:description" content="Fullstack Developer specializing in Django, React, Svelte, and Go. Explore my projects, skills, and contact info." />
    <meta property="og:image" content="https://agarkar.tech/og-image.png" />
    <meta property="og:image:width" content="1200" />
    <meta property="og:image:height" content="630" />
    <meta property="og:image:type" content="image/png" />
    <meta property="og:image:alt" content="Pranav Agarkar | Fullstack Developer Portfolio" />
    <meta property="og:site_name" content="Pranav Agarkar Portfolio" />
    <meta property="og:locale" content="en_US" />

    <!-- Twitter / X Card -->
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:url" content="https://agarkar.tech/" />
    <meta name="twitter:title" content="Pranav Agarkar | Fullstack Developer" />
    <meta name="twitter:description" content="Fullstack Developer specializing in Django, React, Svelte, and Go. Explore my projects, skills, and contact info." />
    <meta name="twitter:image" content="https://agarkar.tech/og-image.png" />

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
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="anonymous" />
    <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin="anonymous" />

    <!-- Fonts (Google Fonts, single provider) -->
    <link
        href="https://fonts.googleapis.com/css2?family=Clash+Display:wght@400;500;600;700&family=Space+Grotesk:wght@300;400;500;600;700&display=swap"
        rel="stylesheet"
    />

    <!-- Critical CSS (blocking, above-the-fold) -->
    <link rel="stylesheet" href="{base}/styles.critical.css?v={__CSS_BUILD__}" />

    <!-- Full CSS (deferred via media=print onload) — ?v busts the browser
         cache on every build so an edited static sheet is never served stale -->
    <link rel="stylesheet" href="{base}/styles.css?v={__CSS_BUILD__}" media="print" onload={(e) => (e.target as HTMLLinkElement).media = "all"} />
    <noscript><link rel="stylesheet" href="{base}/styles.css?v={__CSS_BUILD__}" /></noscript>

    <!-- Light mode CSS (deferred) -->
    <link rel="stylesheet" href="{base}/light-mode.css?v={__CSS_BUILD__}" media="print" onload={(e) => (e.target as HTMLLinkElement).media = "all"} />
    <noscript><link rel="stylesheet" href="{base}/light-mode.css?v={__CSS_BUILD__}" /></noscript>

    <!-- Icon CDNs -->
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/devicons/devicon@latest/devicon.min.css" />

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


