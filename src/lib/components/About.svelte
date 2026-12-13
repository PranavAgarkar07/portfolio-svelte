<script lang="ts">
    import { base } from "$app/paths";
    import { fade } from "svelte/transition";
    import { getResumeUrl } from "$lib/config";
    import { skeletonImage } from "$lib/actions/skeletonImage";
    import Icon from "$lib/components/ui/Icon/Icon.svelte";
    import SectionHeader from "$lib/components/ui/SectionHeader/SectionHeader.svelte";
    import type { Badge } from "$lib/types";

    interface Props {
        profile: {
            name: string;
            role: string;
            status: string;
            avatar: string;
        };
        about: {
            bio: string;
            stats: Array<{ label: string; value: string }>;
        };
        badges?: Badge[];
        projectsCount?: number;
        certsCount?: number;
    }

    let {
        profile,
        about,
        badges = [],
        projectsCount = 0,
        certsCount = 0,
    }: Props = $props();

    let emailCopied = $state(false);
    async function copyEmail() {
        try {
            await navigator.clipboard.writeText("pranavagarkar8@gmail.com");
            emailCopied = true;
            setTimeout(() => {
                emailCopied = false;
            }, 2200);
        } catch {
            /* clipboard unavailable */
        }
    }

    // Playful magnetic 3D tilt + subtle spotlight on portrait hover
    let tiltX = $state(0);
    let tiltY = $state(0);
    let glareX = $state(50);
    let glareY = $state(50);
    let photoHovered = $state(false);

    function handlePhotoMove(e: MouseEvent) {
        if (typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
            return;
        }
        const el = e.currentTarget as HTMLElement;
        const rect = el.getBoundingClientRect();
        if (!rect.width || !rect.height) return;
        const px = (e.clientX - rect.left) / rect.width;
        const py = (e.clientY - rect.top) / rect.height;
        tiltY = (px - 0.5) * 10;
        tiltX = (0.5 - py) * 10;
        glareX = Math.round(px * 100);
        glareY = Math.round(py * 100);
        photoHovered = true;
    }

    function handlePhotoLeave() {
        tiltX = 0;
        tiltY = 0;
        photoHovered = false;
    }

    let metrics = $derived.by(() => {
        const list: Array<{ value: string; label: string; accent?: boolean }> = [];
        if (projectsCount > 0) {
            list.push({ value: `${projectsCount}+`, label: "Projects Shipped", accent: true });
        }
        if (certsCount > 0) {
            list.push({ value: `${certsCount}`, label: "Certifications" });
        }
        const grad = about.stats.find((s) => /grad/i.test(s.label));
        list.push({
            value: grad?.value || "May 2028",
            label: "B.Tech CSE · WIT Solapur",
        });
        return list.slice(0, 3);
    });

    // Optional Badges support
    let sortedBadges = $derived([...badges].sort((a, b) => a.display_order - b.display_order));
    let importantBadges = $derived(sortedBadges.filter((b) => b.important));
    let nonImportantBadges = $derived(sortedBadges.filter((b) => !b.important));
    let showAllBadges = $state(false);
    let displayBadges = $derived(showAllBadges ? sortedBadges : importantBadges);

    let badgeGroups = $derived.by(() => {
        const groups: Record<string, Badge[]> = {};
        for (const b of displayBadges) {
            const cat = b.category || "Achievements";
            if (!groups[cat]) groups[cat] = [];
            groups[cat].push(b);
        }
        return groups;
    });

    let previewBadge: Badge | null = $state(null);

    function badgeImgUrl(url: string): string {
        if (url.startsWith("http")) return url;
        return base + url.replace(/\.png$/, ".webp");
    }

    function togglePreview(badge: Badge) {
        previewBadge = previewBadge?.id === badge.id ? null : badge;
    }

    function closePreview() {
        previewBadge = null;
    }

    let allDisplayBadges = $derived.by(() => {
        const flat: Badge[] = [];
        for (const [, group] of Object.entries(badgeGroups)) {
            flat.push(...group);
        }
        return flat;
    });

    let currentIndex = $derived(
        previewBadge ? allDisplayBadges.findIndex((b) => b.id === previewBadge!.id) : -1,
    );

    function prevBadge() {
        if (currentIndex > 0) previewBadge = allDisplayBadges[currentIndex - 1];
    }

    function nextBadge() {
        if (currentIndex < allDisplayBadges.length - 1) previewBadge = allDisplayBadges[currentIndex + 1];
    }
</script>

<section id="about" class="section-container snap-section-content">
    <SectionHeader title="About" animate />

    <div class="about-grid about-editorial">
        <div class="about-visual-col">
            <div
                class="about-photo-card"
                class:is-tilting={photoHovered}
                role="presentation"
                onmousemove={handlePhotoMove}
                onmouseleave={handlePhotoLeave}
                style="transform: perspective(700px) rotateX({tiltX}deg) rotateY({tiltY}deg){photoHovered ? ' translate(-2px, -2px)' : ''};"
            >
                <img
                    use:skeletonImage
                    src={profile.avatar}
                    alt={profile.name}
                    class="about-photo"
                    loading="lazy"
                    decoding="async"
                    width="360"
                    height="360"
                />
                <span
                    class="about-photo-glare"
                    style="background: radial-gradient(circle at {glareX}% {glareY}%, rgba(255, 255, 255, 0.2), transparent 58%);"
                    aria-hidden="true"
                ></span>
                <span class="about-hello-pill" aria-hidden="true">Hey 👋</span>
            </div>

            <div class="about-caption">
                <span class="about-status-line">
                    <span class="about-status-dot" aria-hidden="true"></span>
                    <span>{profile.status}</span>
                </span>
                <span class="about-location-line">Solapur, India · Remote</span>
            </div>
        </div>

        <div class="about-content-col about-body">
            <p class="about-lead">
                3rd Year B.Tech CSE student at
                <span class="about-kw" data-tip="Walchand Institute of Technology">WIT Solapur</span>
                building secure backends, P2P networking tools, and modern web interfaces.
            </p>
            <p class="about-sub">
                From <span class="about-kw about-kw--sub" data-tip="BeamSync LAN Transfer">Go &amp; AES-256-GCM</span>
                and zero-knowledge Django APIs to an <span class="about-kw about-kw--sub" data-tip="2026 Internship">AICTE GenAI &amp; Agentic Systems</span> build.
            </p>

            <div class="about-actions">
                <a
                    href={getResumeUrl("about")}
                    target="_blank"
                    rel="noopener"
                    class="about-btn about-btn-primary"
                >
                    <Icon name="file" size={14} />
                    <span>Resume PDF</span>
                    <Icon name="arrow-up-right" size={12} />
                </a>
                <button type="button" class="about-btn" onclick={copyEmail}>
                    <Icon name={emailCopied ? "check" : "envelope"} size={14} />
                    <span>{emailCopied ? "Copied!" : "pranavagarkar8@gmail.com"}</span>
                </button>
            </div>

            {#if badges.length > 0}
                {#each Object.entries(badgeGroups) as [category, groupBadges]}
                    <div class="about-badges">
                        <div class="about-badges-category">
                            <div class="about-badges-header">
                                <span class="about-badges-label">{category.toUpperCase()}</span>
                                <span class="about-badges-count">{groupBadges.length}</span>
                            </div>
                            <div class="about-badges-grid">
                                {#each groupBadges as badge, i}
                                    <button
                                        class="badge-cell"
                                        onclick={() => togglePreview(badge)}
                                        style="--i: {i}"
                                    >
                                        <span class="badge-cell-frame">
                                            <img
                                                use:skeletonImage
                                                src={badgeImgUrl(badge.image_url)}
                                                alt={badge.name}
                                                loading="lazy"
                                                decoding="async"
                                            />
                                            <span
                                                class="badge-cell-dot"
                                                class:uncommon={badge.rarity === "uncommon"}
                                                class:rare={badge.rarity === "rare"}
                                            ></span>
                                        </span>
                                        <span class="badge-cell-name">{badge.name}</span>
                                    </button>
                                {/each}
                            </div>
                        </div>
                    </div>
                {/each}
                {#if nonImportantBadges.length > 0 && !showAllBadges}
                    <button class="about-badges-more" onclick={() => (showAllBadges = true)}>
                        <span class="more-text">SHOW MORE BADGES</span>
                        <span class="more-count">+{nonImportantBadges.length}</span>
                    </button>
                {/if}
                {#if showAllBadges && nonImportantBadges.length > 0}
                    <button class="about-badges-more about-badges-less" onclick={() => (showAllBadges = false)}>
                        <span class="more-text">SHOW LESS</span>
                    </button>
                {/if}
            {/if}

            <div class="about-metrics about-stats-bar">
                {#each metrics as item (item.label)}
                    <div class="about-metric about-stat">
                        <span class="about-metric-value" class:is-accent={item.accent}>{item.value}</span>
                        <span class="about-metric-label">{item.label}</span>
                    </div>
                {/each}
            </div>
        </div>
    </div>
</section>

{#if previewBadge}
    <div class="badge-preview-backdrop" onclick={closePreview} transition:fade={{ duration: 150 }}>
        <div class="badge-preview-card" onclick={(e) => e.stopPropagation()}>
            <button class="badge-preview-close" onclick={closePreview}>×</button>
            <div class="badge-preview-nav">
                <button class="badge-prev" onclick={prevBadge} disabled={currentIndex <= 0} aria-label="Previous badge">‹</button>
                <div class="badge-preview-image">
                    {#key previewBadge.id}
                        <img src={badgeImgUrl(previewBadge.image_url)} alt={previewBadge.name} />
                    {/key}
                </div>
                <button class="badge-next" onclick={nextBadge} disabled={currentIndex >= allDisplayBadges.length - 1} aria-label="Next badge">›</button>
            </div>
            <div class="badge-preview-name">{previewBadge.name}</div>
            <div class="badge-preview-meta">
                <span
                    class="badge-preview-rarity"
                    class:uncommon={previewBadge.rarity === "uncommon"}
                    class:rare={previewBadge.rarity === "rare"}
                >
                    {previewBadge.rarity}
                </span>
                {#if previewBadge.credential_url}
                    <span class="badge-preview-dot"></span>
                    <a href={previewBadge.credential_url} target="_blank" rel="noopener noreferrer">credential</a>
                {/if}
            </div>
            <div class="badge-preview-counter">{currentIndex + 1} / {allDisplayBadges.length}</div>
        </div>
    </div>
{/if}

<svelte:window
    onkeydown={(e) => {
        if (e.key === "Escape") closePreview();
        if (e.key === "ArrowLeft") prevBadge();
        if (e.key === "ArrowRight") nextBadge();
    }}
/>

<style>
    .about-editorial {
        grid-template-columns: 260px 1fr;
        gap: 3rem;
        padding: 1.5rem 0 0.5rem;
        align-items: start;
    }

    .about-photo-card {
        position: relative;
        aspect-ratio: 1;
        border: 1px solid rgba(255, 255, 255, 0.14);
        background: var(--surface-dark);
        overflow: hidden;
        transform-style: preserve-3d;
        transition: border-color 0.25s ease, box-shadow 0.25s ease, transform 0.22s ease-out;
        will-change: transform;
    }

    .about-photo-card.is-tilting {
        transition: border-color 0.2s ease, box-shadow 0.2s ease, transform 0.06s linear;
    }

    .about-photo-card:hover {
        border-color: var(--accent);
        box-shadow: 7px 7px 0 var(--accent);
    }

    .about-photo {
        width: 100%;
        height: 100%;
        object-fit: cover;
        display: block;
        filter: grayscale(18%);
        transition: filter 0.35s ease, transform 0.35s ease;
    }

    .about-photo-card:hover .about-photo {
        filter: grayscale(0%);
        transform: scale(1.03);
    }

    .about-photo-glare {
        position: absolute;
        inset: 0;
        pointer-events: none;
        opacity: 0;
        mix-blend-mode: overlay;
        transition: opacity 0.25s ease;
        z-index: 2;
    }

    .about-photo-card:hover .about-photo-glare {
        opacity: 1;
    }

    .about-hello-pill {
        position: absolute;
        top: 10px;
        right: 10px;
        z-index: 3;
        padding: 0.25rem 0.55rem;
        background: rgba(5, 5, 5, 0.84);
        border: 1px solid var(--accent);
        color: #ffffff;
        font-family: "SF Mono", "Fira Code", "JetBrains Mono", monospace;
        font-size: 0.68rem;
        font-weight: 600;
        opacity: 0;
        transform: translateY(-6px) rotate(-3deg);
        transition: opacity 0.22s ease, transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
        pointer-events: none;
    }

    .about-photo-card:hover .about-hello-pill {
        opacity: 1;
        transform: translateY(0) rotate(0deg);
    }

    .about-caption {
        display: flex;
        flex-direction: column;
        gap: 0.35rem;
        padding-top: 0.85rem;
    }

    .about-status-line {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        font-size: 0.8rem;
        font-weight: 500;
        color: var(--text-primary);
    }

    .about-status-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: #00cc88;
        flex-shrink: 0;
    }

    .about-location-line {
        font-family: "SF Mono", "Fira Code", "JetBrains Mono", monospace;
        font-size: 0.7rem;
        color: var(--text-secondary);
        letter-spacing: 0.04em;
    }

    .about-body {
        gap: 1.25rem;
        max-width: 680px;
    }

    .about-lead {
        font-family: var(--font-heading);
        font-size: clamp(1.2rem, 2.1vw, 1.5rem);
        font-weight: 600;
        line-height: 1.4;
        color: var(--text-primary);
        margin: 0;
    }

    .about-kw {
        position: relative;
        display: inline-block;
        color: var(--accent);
        font-weight: 700;
        padding: 0 2px;
        border-bottom: 1.5px dashed rgba(255, 68, 0, 0.45);
        cursor: default;
        transition: color 0.2s ease, background-size 0.25s cubic-bezier(0.22, 1, 0.36, 1);
        background-image: linear-gradient(var(--accent), var(--accent));
        background-repeat: no-repeat;
        background-position: 0 100%;
        background-size: 100% 0%;
    }

    .about-kw--sub {
        color: var(--text-primary);
        font-weight: 500;
    }

    .about-kw:hover {
        color: #050505;
        background-size: 100% 100%;
        border-bottom-color: transparent;
    }

    .about-kw::after {
        content: attr(data-tip);
        position: absolute;
        left: 50%;
        bottom: calc(100% + 6px);
        transform: translateX(-50%) translateY(4px);
        padding: 0.22rem 0.5rem;
        background: #0e1116;
        border: 1px solid var(--accent);
        color: #f0f2f5;
        font-family: "SF Mono", "Fira Code", "JetBrains Mono", monospace;
        font-size: 0.64rem;
        font-weight: 600;
        white-space: nowrap;
        opacity: 0;
        pointer-events: none;
        transition: opacity 0.18s ease, transform 0.2s ease;
        z-index: 20;
    }

    .about-kw:hover::after {
        opacity: 1;
        transform: translateX(-50%) translateY(0);
    }

    .about-sub {
        font-family: var(--font-body);
        font-size: 0.96rem;
        line-height: 1.7;
        color: var(--text-secondary);
        margin: 0;
    }

    .about-actions {
        display: flex;
        flex-wrap: wrap;
        gap: 0.65rem;
        margin-top: 0.25rem;
    }

    .about-btn {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        padding: 0.55rem 0.95rem;
        border: 1px solid rgba(255, 255, 255, 0.16);
        background: rgba(255, 255, 255, 0.03);
        color: var(--text-primary);
        font-family: "SF Mono", "Fira Code", "JetBrains Mono", monospace;
        font-size: 0.72rem;
        font-weight: 500;
        letter-spacing: 0.04em;
        text-decoration: none;
        cursor: pointer;
        transition: border-color 0.18s ease, background 0.18s ease, color 0.18s ease, transform 0.18s ease, box-shadow 0.18s ease;
    }

    .about-btn:hover {
        border-color: var(--accent);
        color: var(--accent);
        transform: translate(-2px, -2px);
        box-shadow: 3px 3px 0 var(--accent);
    }

    .about-btn:active {
        transform: translate(0, 0);
        box-shadow: none;
    }

    .about-btn-primary {
        border-color: var(--accent);
        background: rgba(255, 68, 0, 0.12);
        color: var(--accent);
        text-transform: uppercase;
        font-weight: 600;
    }

    .about-btn-primary:hover {
        background: var(--accent);
        color: #050505;
    }

    .about-stats-bar {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 1.25rem;
        margin-top: 0.75rem;
        padding-top: 1.5rem;
        border-top: 1px solid rgba(255, 255, 255, 0.12);
    }

    .about-stat {
        position: relative;
        padding-top: 0.35rem;
    }

    .about-stat::before {
        content: "";
        position: absolute;
        top: -1.5rem;
        left: 0;
        width: 20px;
        height: 2px;
        background: var(--accent);
        transition: width 0.28s cubic-bezier(0.22, 1, 0.36, 1);
    }

    .about-stat:hover::before {
        width: 100%;
    }

    .about-stat .about-metric-value {
        font-size: 1.6rem;
        color: var(--text-primary);
        transition: transform 0.22s ease, color 0.22s ease;
    }

    .about-stat:hover .about-metric-value {
        transform: translateY(-2px);
        color: var(--accent);
    }

    .about-stat .about-metric-value.is-accent {
        color: var(--accent);
    }

    /* ─── LIGHT MODE ─── */
    :global(body.light-mode) .about-kw:hover {
        color: #ffffff;
    }

    :global(body.light-mode) .about-kw::after {
        background: #ffffff;
        color: #18181b;
    }
    :global(body.light-mode) .about-photo-card {
        border-color: rgba(0, 0, 0, 0.16);
        background: #ffffff;
    }

    :global(body.light-mode) .about-photo-card:hover {
        border-color: var(--accent);
    }

    :global(body.light-mode) .about-btn {
        border-color: rgba(0, 0, 0, 0.18);
        background: #ffffff;
        color: #18181b;
    }

    :global(body.light-mode) .about-btn-primary {
        border-color: var(--accent);
        background: rgba(217, 65, 0, 0.08);
        color: #b33600;
    }

    :global(body.light-mode) .about-btn-primary:hover {
        background: var(--accent);
        color: #ffffff;
    }

    :global(body.light-mode) .about-stats-bar {
        border-top-color: rgba(0, 0, 0, 0.12);
    }

    /* ─── BADGE PREVIEW MODAL ─── */
    .badge-preview-backdrop {
        position: fixed;
        inset: 0;
        z-index: 9999;
        background: rgba(0, 0, 0, 0.8);
        display: flex;
        align-items: center;
        justify-content: center;
        backdrop-filter: blur(4px);
    }

    .badge-preview-card {
        background: #0d1117;
        border: 1px solid rgba(255, 255, 255, 0.08);
        padding: 2rem;
        max-width: 480px;
        width: 90vw;
        position: relative;
    }

    .badge-preview-close {
        position: absolute;
        top: 8px;
        right: 8px;
        width: 32px;
        height: 32px;
        border-radius: 50%;
        border: none;
        background: rgba(255, 255, 255, 0.06);
        color: rgba(255, 255, 255, 0.5);
        font-size: 1.2rem;
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 1;
    }

    .badge-preview-close:hover {
        background: rgba(255, 68, 0, 0.15);
        color: var(--accent);
    }

    .badge-preview-nav {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        margin-bottom: 1rem;
    }

    .badge-prev,
    .badge-next {
        flex-shrink: 0;
        width: 40px;
        height: 40px;
        border-radius: 50%;
        border: 1px solid rgba(255, 255, 255, 0.1);
        background: rgba(255, 255, 255, 0.04);
        color: rgba(255, 255, 255, 0.6);
        font-size: 1.4rem;
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
    }

    .badge-prev:disabled,
    .badge-next:disabled {
        opacity: 0.25;
        cursor: not-allowed;
    }

    .badge-preview-image {
        flex: 1;
        display: flex;
        align-items: center;
        justify-content: center;
        aspect-ratio: 1;
        background: #070a0f;
        border-radius: 8px;
        overflow: hidden;
    }

    .badge-preview-image img {
        max-width: 100%;
        max-height: 100%;
        object-fit: contain;
        display: block;
    }

    .badge-preview-name {
        font-family: var(--font-heading);
        font-size: 0.85rem;
        font-weight: 600;
        color: var(--text-primary);
        text-transform: uppercase;
        letter-spacing: 0.04em;
        text-align: center;
        margin-bottom: 0.4rem;
    }

    .badge-preview-meta {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.5rem;
        margin-bottom: 0.5rem;
    }

    .badge-preview-rarity {
        font-size: 0.55rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        padding: 2px 8px;
        border-radius: 4px;
        background: rgba(255, 255, 255, 0.04);
        color: rgba(255, 255, 255, 0.4);
        border: 1px solid rgba(255, 255, 255, 0.06);
    }

    .badge-preview-rarity.uncommon {
        color: #60a5fa;
        border-color: rgba(96, 165, 250, 0.2);
    }

    .badge-preview-rarity.rare {
        color: #f59e0b;
        border-color: rgba(245, 158, 11, 0.2);
    }

    .badge-preview-dot {
        width: 4px;
        height: 4px;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.2);
    }

    .badge-preview-meta a {
        font-size: 0.55rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        color: var(--accent);
        text-decoration: none;
    }

    .badge-preview-counter {
        font-size: 0.5rem;
        color: rgba(255, 255, 255, 0.25);
        text-align: center;
        letter-spacing: 0.15em;
    }

    :global(body.light-mode) .badge-preview-card {
        background: #fff;
        border-color: rgba(0, 0, 0, 0.08);
    }

    :global(body.light-mode) .badge-preview-image {
        background: #f4f4f5;
    }

    :global(body.light-mode) .badge-preview-name {
        color: #18181b;
    }

    @media (max-width: 820px) {
        .about-editorial {
            grid-template-columns: 1fr;
            gap: 2rem;
        }
        .about-photo-card {
            max-width: 240px;
        }
    }

    @media (max-width: 560px) {
        .about-stats-bar {
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 1rem;
        }
    }

    @media (prefers-reduced-motion: reduce) {
        .about-photo-card,
        .about-photo,
        .about-hello-pill,
        .about-btn,
        .about-stat::before,
        .about-stat .about-metric-value {
            transition: none;
            transform: none;
        }
    }
</style>
