<script lang="ts">
    import { onMount, type Component } from "svelte";
    import { base } from "$app/paths";
    import { getResumeUrl } from "$lib/config";
    import { ensureGsap, motionAllowed } from "$lib/motion";
    import { onIdle } from "$lib/utils/idle";

    import { portfolioData } from "$lib/data";
    import { certsData } from '$data/certs';
    import {
        fetchCertificationsFromApi,
        fetchProjectTelemetry,
        fetchProjectsFromApi,
        slugifyName,
    } from "$lib/api/portfolio";
    import Hero from "$lib/components/Hero.svelte";
    import About from "$lib/components/About.svelte";
    import ProjectCard from "$lib/components/ProjectCard.svelte";
    import CertificateShowcase from "$lib/components/CertificateShowcase.svelte";

    import Skills from "$lib/components/Skills.svelte";
    import Footer from "$lib/components/Footer.svelte";
    import ContactForm from "$lib/components/ContactForm.svelte";
    // P1-6: direct imports — the ui barrel re-exports motion-heavy
    // components (Input/Select/DatePicker) that would join this chunk.
    import Icon from "$lib/components/ui/Icon/Icon.svelte";
    import SectionHeader from "$lib/components/ui/SectionHeader/SectionHeader.svelte";
    import Card from "$lib/components/ui/Card/Card.svelte";
    import type { IconName } from "$lib/components/ui/Icon/Icon.svelte";
    import type { Certificate, PortfolioProject, ProjectTelemetry } from "$lib/types";
    import { fetchRepoStats, repoFullNameFromUrl, type RepoStats } from "$lib/utils/gh-stats";

    const { profile, about, skills } = portfolioData;
    const fallbackProjects: PortfolioProject[] = portfolioData.projects.map((p) => ({
        ...p,
        slug: slugifyName(p.name),
    }));

    let projects = $state<PortfolioProject[]>(fallbackProjects);
    let certificates = $state<Certificate[]>(certsData);
    let telemetryBySlug = $state<Record<string, ProjectTelemetry>>({});
    let telemetryByRepo = $state<Record<string, ProjectTelemetry>>({});
    let selectedProject = $state<PortfolioProject | null>(null);
    let certShowcase: ReturnType<typeof CertificateShowcase> | undefined = $state();

    // Case-study modal is split into its own chunk: it pulls in the StreamField
    // renderer and DOMPurify, neither of which is needed for first paint.
    type CaseStudyModalComponent = Component<{
        project: PortfolioProject | null;
        telemetry: ProjectTelemetry | null;
        onClose: () => void;
    }>;
    let CaseStudyModal = $state<CaseStudyModalComponent | null>(null);
    let caseStudyModalPromise: Promise<CaseStudyModalComponent> | null = null;
    function loadCaseStudyModal(): Promise<CaseStudyModalComponent> {
        if (!caseStudyModalPromise) {
            caseStudyModalPromise = import("$lib/components/ProjectCaseStudyModal.svelte").then((mod) => {
                CaseStudyModal = mod.default as CaseStudyModalComponent;
                return CaseStudyModal;
            });
        }
        return caseStudyModalPromise;
    }
    let emailCopied = $state(false);
    async function copyEmail() {
        try {
            await navigator.clipboard.writeText('pranavagarkar8@gmail.com');
            emailCopied = true;
            setTimeout(() => { emailCopied = false; }, 2500);
        } catch { /* ignore */ }
    }

    // Fallback GitHub engagement synced client-side if cached backend telemetry is unavailable.
    let repoStats = $state<Record<string, RepoStats | null>>({});
    let telemetryLoading = $state(true);

    function telemetryFor(project: PortfolioProject): ProjectTelemetry | null {
        const slug = project.slug || slugifyName(project.name);
        if (slug && telemetryBySlug[slug]) return telemetryBySlug[slug];
        for (const link of project.links) {
            const repo = repoFullNameFromUrl(link.url)?.toLowerCase();
            if (repo && telemetryByRepo[repo]) return telemetryByRepo[repo];
        }
        return null;
    }

    function statsFor(project: PortfolioProject): RepoStats | null {
        for (const link of project.links) {
            const repo = repoFullNameFromUrl(link.url);
            if (repo && repo in repoStats) return repoStats[repo];
        }
        return null;
    }

    function openCaseStudy(project: PortfolioProject) {
        void loadCaseStudyModal();
        selectedProject = project;
        const slug = project.slug || slugifyName(project.name);
        if (typeof window !== "undefined" && slug) {
            history.replaceState(null, "", `#project=${encodeURIComponent(slug)}`);
        }
    }

    function closeCaseStudy() {
        selectedProject = null;
        if (typeof window !== "undefined" && window.location.hash.startsWith("#project=")) {
            history.replaceState(null, "", window.location.pathname + window.location.search);
        }
    }

    function openProjectByName(nameOrSlug: string) {
        const needle = slugifyName(nameOrSlug);
        const match = projects.find(
            (p) =>
                p.name.toLowerCase() === nameOrSlug.toLowerCase() ||
                (p.slug || slugifyName(p.name)) === needle,
        );
        if (match) openCaseStudy(match);
    }

    function openCertificateByTitle(title: string) {
        certShowcase?.openCertificateByTitle(title);
    }

    const siteUrl = "https://agarkar.tech/";
    const pageTitle = `${profile.name} | ${profile.role}`;
    const pageDescription = `${profile.tagline} Experienced in building secure, scalable applications with Django, React, Svelte, and Go.`;
    const pageKeywords =
        "Svelte, SvelteKit, Django, Go, Full Stack Developer, Portfolio, Pranav Agarkar, Web Development, TaskVault, BeamSync";
    const coverImage = `${siteUrl}og-image.png`;

    onMount(() => {
        const applyProjectHash = () => {
            if (!window.location.hash.startsWith("#project=")) return;
            const slug = decodeURIComponent(window.location.hash.slice("#project=".length));
            const match = projects.find((p) => (p.slug || slugifyName(p.name)) === slug);
            if (match) openCaseStudy(match);
        };
        applyProjectHash();

        // Background CMS revalidation stays out of the critical path; the
        // committed fallback data is already rendered above the fold.
        const cancelDataIdle = onIdle(() => {
            void fetchProjectsFromApi(fallbackProjects, (next) => {
                if (next.length > 0) {
                    projects = next;
                    applyProjectHash();
                }
            });

            void fetchProjectTelemetry((items) => {
                const bySlug: Record<string, ProjectTelemetry> = {};
                const byRepo: Record<string, ProjectTelemetry> = {};
                for (const item of items) {
                    if (item.project_slug) bySlug[item.project_slug] = item;
                    const repo = repoFullNameFromUrl(item.repo_url)?.toLowerCase();
                    if (repo) byRepo[repo] = item;
                }
                telemetryBySlug = bySlug;
                telemetryByRepo = byRepo;
            }).then((ok) => {
                if (ok) {
                    telemetryLoading = false;
                    return;
                }
                // Backend unreachable (e.g. offline local dev) — keep existing GitHub REST fallback.
                const repos = [
                    ...new Set(
                        projects.flatMap((p) =>
                            p.links
                                .map((l) => repoFullNameFromUrl(l.url))
                                .filter((r): r is string => !!r)
                        )
                    ),
                ];
                if (repos.length > 0) {
                    void fetchRepoStats(repos)
                        .then((stats) => { repoStats = stats; })
                        .finally(() => { telemetryLoading = false; });
                } else {
                    telemetryLoading = false;
                }
            });

            void fetchCertificationsFromApi(certsData, (next) => {
                if (next.length > 0) certificates = next;
            });
        }, 1500);

        // F-P0-1/F-P0-2: motion + reveals load dynamically and only when
        // allowed. Content is default-visible; gsap.from() is used so a
        // missing/failed animation can never leave content hidden.
        let destroyed = false;
        let resizeTimer: ReturnType<typeof setTimeout> | undefined;
        let progressBar: HTMLDivElement | null = null;
        let scrollTriggers: Array<{ kill: () => void }> = [];
        const onResize = (refresh: () => void) => () => {
            if (resizeTimer) clearTimeout(resizeTimer);
            resizeTimer = setTimeout(refresh, 200);
        };
        let handleResize: (() => void) | null = null;
        let cancelMotionIdle: (() => void) | null = null;

        // GSAP + ScrollTrigger are idle-loaded so their parse/registration
        // does not compete with hydration and first paint.
        if (motionAllowed()) {
            cancelMotionIdle = onIdle(() => {
                void (async () => {
                    const mods = await ensureGsap();
                    if (destroyed || !mods) return;
                    const { gsap, ScrollTrigger } = mods;

            handleResize = onResize(() => ScrollTrigger.refresh());
            window.addEventListener("resize", handleResize);

        // ──────────────────────────────────────────────
        // 1. READING PROGRESS BAR
        // ──────────────────────────────────────────────
        progressBar = document.createElement("div");
        Object.assign(progressBar.style, {
            position: "fixed", top: "0", left: "0", width: "0%", height: "2px",
            background: "linear-gradient(90deg, var(--accent), #ff8800, var(--accent))",
            zIndex: "9999", pointerEvents: "none", transformOrigin: "0 50%",
            transition: "transform 0.1s linear",
        });
        document.body.prepend(progressBar);
        scrollTriggers.push(ScrollTrigger.create({ trigger: "body", start: "top top", end: "bottom bottom", onUpdate: (self: { progress: number }) => {
                if (progressBar) progressBar.style.transform = `scaleX(${self.progress})`;
        }}));

        // ──────────────────────────────────────────────
        // 6. PROJECTS — STAGGER REVEAL (from: default-visible)
        // ──────────────────────────────────────────────
        scrollTriggers.push(ScrollTrigger.create({
            trigger: "#projects", start: "top 85%", once: true,
            onEnter: () => { gsap.fromTo(".project-card",
                { y: 40, opacity: 0 },
                { y: 0, opacity: 1,
                    stagger: 0.08,
                    ease: "power3.out", duration: 0.6,
                    overwrite: "auto",
                });}
        }));

        // About columns
        scrollTriggers.push(ScrollTrigger.create({
            trigger: "#about", start: "top 80%", once: true,
            onEnter: () => {
                gsap.fromTo(".about-visual-col",
                    { x: -30, opacity: 0 },
                    { x: 0, opacity: 1,
                        ease: "power3.out", duration: 0.6, overwrite: "auto",
                    });
                gsap.fromTo(".about-content-col",
                    { x: 30, opacity: 0 },
                    { x: 0, opacity: 1,
                        ease: "power3.out", duration: 0.6, delay: 0.08, overwrite: "auto",
                    });
                // Spec rows sweep up (batched: inside #about trigger)
                gsap.utils.toArray(".about-spec-row").forEach((row: HTMLElement) => {
                    gsap.fromTo(row as HTMLElement,
                        { y: 25, opacity: 0 },
                        { y: 0, opacity: 1, ease: "power3.out", duration: 0.5, overwrite: "auto" });
                });
            }
        }));

        // ──────────────────────────────────────────────
        // 11. ABOUT — METRICS COUNT-UP
        // ──────────────────────────────────────────────
        scrollTriggers.push(ScrollTrigger.create({
            trigger: "#about", start: "top 75%", once: true,
            onEnter: () => {
                // Count-up metrics (only animate pure numeric / trailing + or % values)
                (gsap.utils.toArray(".about-metric-value") as HTMLElement[]).forEach((el: HTMLElement) => {
                    const raw = (el.textContent || "").trim();
                    if (!/^\d+(?:\.\d+)?[+%]?$/.test(raw)) return;
                    const num = parseFloat(raw.replace(/[^0-9.]/g, ""));
                    if (isNaN(num)) return;
                    const suffix = raw.replace(/[0-9.]/g, "");
                    const obj = { val: 0 };
                    gsap.to(obj, {
                        val: num, duration: 1.5, ease: "power3.out",
                        onUpdate: () => { el.textContent = Math.round(obj.val) + suffix; },
                    });
                });
                // Metrics fade up
                gsap.fromTo(".about-metric",
                    { y: 20, opacity: 0 },
                    { y: 0, opacity: 1,
                        stagger: 0.08, ease: "power3.out", duration: 0.5, overwrite: "auto",
                    });
            }
        }));

        // ──────────────────────────────────────────────
        // 12-13. CONTACT — ALL (batched: 1 trigger instead of 7)
        // ──────────────────────────────────────────────

        // Contact section single trigger
        scrollTriggers.push(ScrollTrigger.create({
            trigger: "#contact", start: "top 85%", once: true,
            onEnter: () => {
                // Simple fade up
                gsap.fromTo(".contact-info",
                    { y: 15, opacity: 0 },
                    { y: 0, opacity: 1, ease: "power3.out", duration: 0.5, overwrite: "auto" });
                gsap.fromTo(".contact-form-container",
                    { y: 15, opacity: 0 },
                    { y: 0, opacity: 1, ease: "power3.out", duration: 0.5, delay: 0.1, overwrite: "auto" });
                gsap.fromTo(".info-item",
                    { y: 10, opacity: 0 },
                    { y: 0, opacity: 1, ease: "power3.out", duration: 0.4,
                        stagger: 0.05, overwrite: "auto",
                    });
                gsap.fromTo(".social-link",
                    { y: 10, opacity: 0 },
                    { y: 0, opacity: 1, ease: "power3.out", duration: 0.4,
                        stagger: 0.04, overwrite: "auto",
                    });
            }
        }));

        // ──────────────────────────────────────────────
        // 14. SAFETY — 1s only: refresh triggers so stuck reveals recover.
        // No clipPath/opacity forcing (content is default-visible).
        // ──────────────────────────────────────────────
                    setTimeout(() => {
                        if (destroyed) return;
                        try { ScrollTrigger.refresh(); } catch {}
                    }, 1000);
                })();
            }, 1500);
        }

        return () => {
            destroyed = true;
            cancelDataIdle();
            cancelMotionIdle?.();
            if (handleResize) window.removeEventListener("resize", handleResize);
            if (resizeTimer) clearTimeout(resizeTimer);
            scrollTriggers.forEach((t) => { try { t.kill(); } catch {} });
            progressBar?.remove();
        };
    });


</script>

<svelte:head>
    <!-- Primary Meta Tags -->
    <title>{pageTitle}</title>
    <meta name="title" content={pageTitle} />
    <meta name="description" content={pageDescription} />
    <meta name="keywords" content={pageKeywords} />
    <meta name="author" content={profile.name} />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="robots" content="index, follow" />

    <!-- Open Graph / Facebook -->
    <meta property="og:type" content="website" />
    <meta property="og:url" content={siteUrl} />
    <meta property="og:title" content={pageTitle} />
    <meta property="og:description" content={pageDescription} />
    <meta property="og:image" content={coverImage} />
    <meta property="og:image:width" content="1200" />
    <meta property="og:image:height" content="630" />
    <meta property="og:image:type" content="image/png" />
    <meta property="og:image:alt" content="Pranav Agarkar | Fullstack Developer Portfolio" />
    <meta property="og:site_name" content="Pranav Agarkar Portfolio" />
    <meta property="og:locale" content="en_US" />

    <!-- Twitter -->
    <meta property="twitter:card" content="summary_large_image" />
    <meta property="twitter:url" content={siteUrl} />
    <meta property="twitter:title" content={pageTitle} />
    <meta property="twitter:description" content={pageDescription} />
    <meta property="twitter:image" content={coverImage} />

    <!-- Structured Data (JSON-LD) is handled in +layout.svelte -->
    {@html `<noscript><style>.blur-segment,.hero-name-text,.hero-tagline-wrap,.cta-group,.tech-marquee,.hero-scroll,.project-card,.about-visual-col,.about-content-col,.about-spec-row,.about-metric,.contact-info,.contact-form-container,.info-item,.social-link,.skill-category-card,.skill-card{opacity:1!important;transform:none!important;filter:none!important;clip-path:none!important}</style></noscript>`}
</svelte:head>


<main id="main-content">
    <Hero {profile} {skills} {about} />

    <section id="projects" class="section-container snap-section">
        <SectionHeader title="Featured Projects" count={projects.length} animate />
        <div class="projects-grid" style="margin-top: 1.5rem">
            {#each projects as project, i (project.slug || project.name)}
                <ProjectCard
                    {project}
                    index={i}
                    telemetry={telemetryFor(project)}
                    {telemetryLoading}
                    stats={statsFor(project)}
                    onOpenDetails={openCaseStudy}
                    onPrefetchDetails={() => { void loadCaseStudyModal(); }}
                />
            {/each}
        </div>
    </section>

    <Skills
        {skills}
        {projects}
        {certificates}
        onOpenProject={openProjectByName}
        onOpenCertificate={openCertificateByTitle}
    />

    <About
        {profile}
        {about}
        projectsCount={projects.length}
        certsCount={certificates.length}
    />

    <section id="certifications" class="section-container snap-section">
        <SectionHeader title="Certifications" count={certificates.length} animate />
        <CertificateShowcase bind:this={certShowcase} certificates={certificates} />
    </section>

    <section id="contact" class="contact-section snap-section">
        <div class="contact-container">
            <div class="contact-header">
                <span class="contact-label">Get in Touch</span>
                <h2>Let's Work Together</h2>
                <p class="contact-description">Have a project in mind? I'd love to hear about it. Send me a message and I'll get back to you within 24 hours.</p>
            </div>

            <div class="contact-grid">
                <div class="contact-info">
                    <Card>
                        <div class="contact-email-row">
                            <a href="mailto:pranavagarkar8@gmail.com?subject=Opportunity%20from%20your%20portfolio" class="contact-email-cta" target="_blank" rel="noopener">
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                                    <rect x="2" y="4" width="20" height="16" rx="2"></rect>
                                    <path d="M22 4L12 13 2 4"></path>
                                </svg>
                                <div class="contact-email-content">
                                    <span class="contact-email-label">Email me directly</span>
                                    <span class="contact-email-addr">pranavagarkar8@gmail.com</span>
                                </div>
                                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="contact-email-arrow">
                                    <line x1="7" y1="17" x2="17" y2="7"></line>
                                    <polyline points="7 7 17 7 17 17"></polyline>
                                </svg>
                            </a>
                            <button class="copy-email-btn" onclick={copyEmail} aria-label="Copy email address" title="Copy email">
                                {#if emailCopied}
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                                        <polyline points="20 6 9 17 4 12"></polyline>
                                    </svg>
                                    <span>Copied!</span>
                                {:else}
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                                        <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
                                        <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
                                    </svg>
                                    <span>Copy</span>
                                {/if}
                            </button>
                        </div>
                        <div class="info-item">
                            <div class="info-icon">
                                <Icon name="clock" size={20} />
                            </div>
                            <div class="info-content">
                                <span class="info-title">Response Time</span>
                                <span class="info-text">Within 24 hours</span>
                            </div>
                        </div>
                    </Card>

                    <div class="social-section">
                        <span class="social-label">Connect</span>
                        <div class="social-links">
                            {#each profile.socials as social}
                                <a
                                    href={social.name === "Resume"
                                        ? getResumeUrl("social")
                                        : social.url.startsWith("/")
                                          ? `${base}${social.url}`
                                          : social.url}
                                    target={social.url.startsWith("mailto") ? undefined : "_blank"}
                                    rel="noopener"
                                    class="social-link"
                                    aria-label={social.label}
                                >
                                    <Icon name={social.icon as IconName} size={18} />
                                </a>
                            {/each}
                        </div>
                    </div>
                </div>

                <div class="contact-form-container">
                    <ContactForm />
                </div>
            </div>
        </div>
    </section>
</main>

{#if selectedProject && CaseStudyModal}
    <CaseStudyModal
        project={selectedProject}
        telemetry={telemetryFor(selectedProject)}
        onClose={closeCaseStudy}
    />
{/if}

<Footer {profile} />

<style>
    /* Contact email row + copy button styles live in the global stylesheet
       (static/styles.css) so the card renders correctly even if this
       page's scoped stylesheet chunk fails to load. */
</style>
