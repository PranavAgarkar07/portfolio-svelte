<script lang="ts">
    import { onMount } from "svelte";
    import { Icon, type IconName } from "$lib/components/ui";

    interface Props {
        profile: {
            socials: Array<{ name: string; url: string; label: string }>;
        };
    }

    let { profile }: Props = $props();
    let showBackToTop = $state(false);
    const currentYear = new Date().getFullYear();

    onMount(() => {
        const onScroll = () => {
            showBackToTop = window.scrollY > 400;
        };
        window.addEventListener("scroll", onScroll, { passive: true });
        return () => window.removeEventListener("scroll", onScroll);
    });

    function iconFor(name: string) {
        const map: Record<string, string> = {
            GitHub: "github",
            LinkedIn: "linkedin",
            Email: "envelope",
        };
        return map[name] || "envelope";
    }
</script>

<footer class="aero-footer">
    <div class="footer-content">
        <div class="footer-section brand">
            <h3>Pranav<span class="text-accent">.</span></h3>
            <p>Full-stack developer building secure, high-performance applications with Django, Go, and modern frontends.</p>
            <div class="footer-social-row">
                {#each profile.socials as social}
                    {#if social.label !== "RESUME"}
                        <a
                            href={social.url}
                            target="_blank"
                            aria-label={social.name}
                            rel="noopener"
                            class="footer-social-icon"
                        >
                            <Icon name={iconFor(social.name) as IconName} size={18} />
                        </a>
                    {/if}
                {/each}
            </div>
        </div>
        <div class="footer-section links">
            <h4>Navigation</h4>
            <div class="footer-nav-list">
                <a href="#projects">Projects</a>
                <a href="#skills">Skills</a>
                <a href="#about">About</a>
                <a href="#certifications">Certifications</a>
                <a href="#contact">Contact</a>
            </div>
        </div>
        <div class="footer-section info">
            <h4>Contact</h4>
            <p>pranavagarkar8@gmail.com</p>
            <p>Solapur, India</p>
            <p class="footer-status">Seeking Internships & SDE Roles</p>
        </div>
    </div>

    <div class="footer-cta">
        <a href="#contact" class="footer-cta-link">
            <span>Get In Touch</span>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                <line x1="5" y1="12" x2="19" y2="12"></line>
                <polyline points="12 5 19 12 12 19"></polyline>
            </svg>
        </a>
    </div>
    <div class="footer-bottom">
        <p class="footer-colophon">
            <span>&copy; {currentYear} Pranav Agarkar</span>
            <span class="footer-sep" aria-hidden="true">&middot;</span>
            <span class="footer-built-label">Built with</span>
            <a href="https://svelte.dev" target="_blank" rel="noopener" class="footer-tech-item">
                <i class="devicon-svelte-plain colored" aria-hidden="true"></i>
                <span>SvelteKit</span>
            </a>
            <span class="footer-sep" aria-hidden="true">,</span>
            <a href="https://www.djangoproject.com" target="_blank" rel="noopener" class="footer-tech-item">
                <i class="devicon-django-plain colored" aria-hidden="true"></i>
                <span>Django</span>
            </a>
            <span class="footer-sep" aria-hidden="true">+</span>
            <a href="https://wagtail.org" target="_blank" rel="noopener" class="footer-tech-item">
                <svg
                    class="footer-wagtail-svg"
                    width="14"
                    height="14"
                    viewBox="0 0 24 24"
                    fill="currentColor"
                    aria-hidden="true"
                >
                    <path d="M16.181 0c-2.64 0-4.11 1.969-4.732 3.313l-7.431 13.66l2.097-.392L2.263 24l2.688-.482l2.043-5.838c5.815 0 13.279-2.088 12.238-9.906c0 0-.634-3.151-4.743-2.302c-.417-1.42-.342-2.475.566-3.434c1.248-1.32 3.182-.596 3.182-.596l.002-1.087C17.559.057 16.906 0 16.181 0m2.417 2.523a.496.496 0 1 0 0 .99a.496.496 0 0 0 0-.99M20.1 3.552l-1.292 1.574h2.93zm-3.726 4.79l.303.01l-.04.55l-.038.29c-.014.104-.025.218-.05.338l-.075.383l-.106.42c-.042.144-.094.293-.143.448a14 14 0 0 1-.186.468l-.113.237l-.058.12l-.066.12l-.134.24l-.152.235l-.077.119l-.085.114q-.085.116-.174.23c-.126.148-.25.3-.39.438c-.134.146-.285.276-.432.41l-.23.19c-.077.065-.16.12-.24.18a8 8 0 0 1-1.01.626c-.347.181-.697.344-1.044.477q-.521.204-1.013.351c-.325.1-.636.183-.924.255c-.576.142-1.06.24-1.4.307L7.963 16l.531-.115c.338-.076.82-.184 1.391-.34c.286-.078.594-.168.915-.276c.322-.105.657-.23.997-.373c.341-.14.683-.31 1.022-.496a8 8 0 0 0 .978-.64c.076-.06.157-.116.23-.181l.221-.191c.14-.135.284-.265.41-.41c.134-.137.25-.288.369-.433q.084-.114.163-.228l.08-.112l.072-.117l.141-.231l.124-.235l.061-.115l.053-.118l.103-.232q.091-.233.17-.455c.043-.151.09-.296.126-.436l.094-.408l.062-.372c.022-.116.03-.227.042-.329l.03-.28z" />
                </svg>
                <span>Wagtail</span>
            </a>
            <span class="footer-sep" aria-hidden="true">&amp;</span>
            <a href="https://neon.tech" target="_blank" rel="noopener" class="footer-tech-item">
                <svg
                    class="footer-neon-svg"
                    width="13"
                    height="13"
                    viewBox="0 0 24 24"
                    fill="none"
                    aria-hidden="true"
                >
                    <path
                        d="M3.5 5.5A2 2 0 0 1 5.5 3.5h13a2 2 0 0 1 2 2v13.2a1.3 1.3 0 0 1-2.26.87l-4.24-4.57v3.5a2 2 0 0 1-2 2H5.5a2 2 0 0 1-2-2v-13Z"
                        stroke="currentColor"
                        stroke-width="2"
                        stroke-linejoin="round"
                    />
                    <path
                        d="M8.5 15.5v-7l6 6.2V8.5"
                        stroke="currentColor"
                        stroke-width="2"
                        stroke-linecap="round"
                        stroke-linejoin="round"
                    />
                </svg>
                <span>Neon</span>
            </a>
            <a href="https://www.postgresql.org" target="_blank" rel="noopener" class="footer-tech-item">
                <i class="devicon-postgresql-plain colored" aria-hidden="true"></i>
                <span>Postgres</span>
            </a>
            <span class="footer-sep" aria-hidden="true">&middot;</span>
            <span class="footer-built-label">Deployed with</span>
            <a href="https://azure.microsoft.com" target="_blank" rel="noopener" class="footer-tech-item">
                <i class="devicon-azure-plain colored" aria-hidden="true"></i>
                <span>Azure</span>
            </a>
            <span class="footer-sep" aria-hidden="true">&amp;</span>
            <a href="https://pages.github.com" target="_blank" rel="noopener" class="footer-tech-item">
                <Icon name="github" size={13} />
                <span>GitHub Pages</span>
            </a>
            <span class="footer-sep" aria-hidden="true">&middot;</span>
            <a
                href="https://github.com/PranavAgarkar07/portfolio-svelte"
                target="_blank"
                rel="noopener"
                class="footer-tech-item footer-source-link"
            >
                <Icon name="github" size={13} />
                <span>View Source</span>
            </a>
        </p>
    </div>
    <button
        class="back-to-top"
        class:visible={showBackToTop}
        onclick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
        aria-label="Back to top"
        tabindex={showBackToTop ? 0 : -1}
    >
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
            <polyline points="18 15 12 9 6 15"></polyline>
        </svg>
    </button>
</footer>

<style>
    .aero-footer {
        background: var(--surface-dark);
        margin-top: 4rem;
        border-top: 2px solid var(--accent);
        padding-top: 3rem;
        padding-bottom: 2rem;
        position: relative;
        z-index: 10;
    }

    .footer-content {
        display: grid;
        grid-template-columns: 1.5fr 1fr 1fr;
        gap: 3rem;
        max-width: 1400px;
        margin: 0 auto;
        padding: 0 2rem;
    }

    .footer-section h3 {
        font-family: 'Clash Display', sans-serif;
        font-size: 1.4rem;
        font-weight: 600;
        margin-bottom: 0.75rem;
    }

    .footer-section h4 {
        font-family: var(--font-heading);
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        color: var(--accent);
        margin-bottom: 1rem;
    }

    .footer-section p {
        font-size: 0.85rem;
        color: var(--text-secondary);
        line-height: 1.6;
    }

    .footer-section.brand p {
        max-width: 320px;
    }

    .footer-nav-list {
        display: flex;
        flex-direction: column;
        gap: 0.6rem;
    }

    .footer-nav-list a {
        font-size: 0.85rem;
        color: var(--text-secondary);
        text-decoration: none;
        transition: color 0.2s ease;
        width: fit-content;
    }

    .footer-nav-list a:hover {
        color: var(--accent);
    }

    .footer-social-row {
        display: flex;
        gap: 0.5rem;
        margin-top: 1rem;
    }

    .footer-social-icon {
        width: 36px;
        height: 36px;
        display: flex;
        align-items: center;
        justify-content: center;
        border: 1px solid var(--grid-line);
        color: var(--text-secondary);
        transition: all 0.2s ease;
    }

    .footer-social-icon:hover {
        border-color: var(--accent);
        color: var(--accent);
        background: rgba(255, 68, 0, 0.06);
    }

    .footer-section.info p {
        margin-bottom: 0.4rem;
    }

    .footer-status {
        font-size: 0.75rem;
        color: #00cc88;
        margin-top: 0.25rem;
    }

    .footer-bottom {
        text-align: center;
        border-top: 1px solid var(--grid-line);
        padding-top: 2rem;
        margin-top: 3rem;
        font-size: 0.78rem;
        color: var(--text-secondary);
        max-width: 1400px;
        margin-left: auto;
        margin-right: auto;
        padding-left: 2rem;
        padding-right: 2rem;
    }

    .footer-colophon {
        display: inline-flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: center;
        gap: 0.35rem 0.45rem;
        line-height: 1.7;
    }

    .footer-sep {
        opacity: 0.5;
    }

    .footer-tech-item {
        display: inline-flex;
        align-items: center;
        gap: 0.3rem;
        color: var(--text-secondary);
        text-decoration: none;
        transition: color 0.2s ease;
    }

    .footer-tech-item:hover {
        color: var(--text-primary);
    }

    .footer-tech-item i {
        font-size: 0.92rem;
        line-height: 1;
    }

    .footer-wagtail-svg {
        color: #43b1b0;
        flex-shrink: 0;
    }

    .footer-neon-svg {
        color: #00e599;
        flex-shrink: 0;
    }

    .footer-source-link {
        text-decoration: underline;
        text-underline-offset: 3px;
        text-decoration-color: rgba(255, 255, 255, 0.22);
    }

    .footer-source-link:hover {
        color: var(--accent);
        text-decoration-color: var(--accent);
    }

    :global(body.light-mode) .footer-tech-item {
        color: #3f3f46;
    }

    :global(body.light-mode) .footer-tech-item:hover {
        color: #09090b;
    }

    :global(body.light-mode) .footer-wagtail-svg {
        color: #2b8584;
    }

    :global(body.light-mode) .footer-neon-svg {
        color: #059669;
    }

    :global(body.light-mode) .footer-source-link {
        text-decoration-color: rgba(0, 0, 0, 0.25);
    }

    :global(body.light-mode) .footer-source-link:hover {
        color: #b33600;
        text-decoration-color: #b33600;
    }

    .back-to-top {
        position: fixed;
        bottom: 2rem;
        right: 2rem;
        width: 44px;
        height: 44px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: var(--surface-dark);
        border: 1px solid var(--grid-line);
        color: var(--text-secondary);
        cursor: pointer;
        z-index: 999;
        opacity: 0;
        transform: translateY(12px);
        pointer-events: none;
        transition: opacity 0.25s ease, transform 0.25s ease, border-color 0.2s ease, color 0.2s ease;
    }
    .back-to-top.visible {
        opacity: 1;
        transform: translateY(0);
        pointer-events: auto;
    }
    .back-to-top:hover {
        border-color: var(--accent);
        color: var(--accent);
        background: rgba(255,68,0,0.08);
    }
    .back-to-top:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    :global(body.light-mode) .footer-social-icon {
        color: #27272a;
        border-color: rgba(0, 0, 0, 0.18);
        background: #ffffff;
    }
    :global(body.light-mode) .footer-social-icon:hover {
        color: #b33600;
        border-color: #b33600;
    }
    :global(body.light-mode) .footer-nav-list a {
        color: #27272a;
    }
    :global(body.light-mode) .footer-cta-link {
        color: #b33600;
        border-color: #b33600;
        background: #ffffff;
    }
    :global(body.light-mode) .back-to-top {
        background: var(--surface-dark);
        border-color: var(--wire-color);
    }
    :global(body.light-mode) .back-to-top:hover {
        border-color: var(--accent);
    }

    @media (max-width: 768px) {
        .footer-content {
            grid-template-columns: 1fr;
            gap: 2rem;
            text-align: center;
        }
        .footer-section.brand p {
            max-width: none;
        }
        .footer-social-row {
            justify-content: center;
        }
        .footer-nav-list {
            align-items: center;
        }
    .footer-cta {
        text-align: center;
        padding: 2rem 2rem 0;
        max-width: 1400px;
        margin: 0 auto;
    }
    .footer-cta-link {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        font-family: var(--font-heading);
        font-size: 0.8rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        color: var(--accent);
        text-decoration: none;
        border: 2px solid var(--accent);
        padding: 0.75rem 1.5rem;
        transition: background 0.2s ease, color 0.2s ease;
    }
    .footer-cta-link:hover {
        background: var(--accent);
        color: #050505;
    }
    :global(body.light-mode) .footer-cta-link:hover {
        color: #fff;
    }
    .footer-cta-link svg {
        transition: transform 0.2s ease;
    }
    .footer-cta-link:hover svg {
        transform: translateX(4px);
    }
    .footer-bottom {
            padding-left: 1rem;
            padding-right: 1rem;
        }
        .footer-content {
            padding: 0 1rem;
        }
    }

    @media (prefers-reduced-motion: reduce) {
        .back-to-top {
            transition: none;
        }
    }
</style>
