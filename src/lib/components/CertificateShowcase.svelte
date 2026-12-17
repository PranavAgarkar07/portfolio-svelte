<script lang="ts">
    import type { Component } from "svelte";
    import { resolveMediaUrl } from "$lib/api/portfolio";
    import { skeletonImage } from "$lib/actions/skeletonImage";
    import type { Certificate } from "$lib/types";
    import CertificateCard from "$lib/components/CertificateCard.svelte";

    let { certificates }: { certificates: Certificate[] } = $props();

    // Dossier drawer is split into its own chunk (StreamField renderer +
    // sanitizer) and loaded when opened or during idle.
    type DossierDrawerComponent = Component<{
        certificate: Certificate | null;
        list?: Certificate[];
        onClose: () => void;
        onSelect?: (cert: Certificate) => void;
    }>;
    let DossierDrawer = $state<DossierDrawerComponent | null>(null);
    let dossierDrawerPromise: Promise<DossierDrawerComponent> | null = null;
    function loadDossierDrawer(): Promise<DossierDrawerComponent> {
        if (!dossierDrawerPromise) {
            dossierDrawerPromise = import("$lib/components/CertificateDossierDrawer.svelte").then((mod) => {
                DossierDrawer = mod.default as DossierDrawerComponent;
                return DossierDrawer;
            });
        }
        return dossierDrawerPromise;
    }

    type Category = { key: string; label: string; rank: number; count: number };

    const categories: Category[] = $derived.by(() => {
        const map = new Map<string, Category>();
        for (const c of certificates) {
            const existing = map.get(c.category);
            if (existing) {
                existing.count += 1;
            } else {
                map.set(c.category, {
                    key: c.category,
                    label: c.category_label,
                    rank: c.category_rank,
                    count: 1,
                });
            }
        }
        return [...map.values()].sort((a, b) => a.rank - b.rank);
    });

    let activeCategory = $state<string>("all");
    let viewMode = $state<"dossier" | "grid">("dossier");
    let expandedBundles = $state<string[]>([]);
    let inspectCert = $state<Certificate | null>(null);
    let revealKey = $state(0);

    // Cursor floating thumbnail peek for ledger rows
    let peekCert = $state<Certificate | null>(null);
    let peekX = $state(0);
    let peekY = $state(0);
    let peekTransform = $derived.by(() => {
        const maxX = typeof window !== "undefined" ? Math.max(16, window.innerWidth - 236) : peekX + 20;
        const x = Math.min(peekX + 20, maxX);
        const y = Math.max(16, peekY - 90);
        return `translate3d(${x}px, ${y}px, 0)`;
    });

    function setCategory(key: string) {
        if (activeCategory === key) return;
        activeCategory = key;
        expandedBundles = [];
        peekCert = null;
        revealKey += 1;
    }

    function toggleBundle(id: string) {
        if (expandedBundles.includes(id)) {
            expandedBundles = expandedBundles.filter((b) => b !== id);
        } else {
            expandedBundles = [...expandedBundles, id];
        }
    }

    function isBundleExpanded(id: string): boolean {
        return id !== "" && expandedBundles.includes(id);
    }

    const shown = $derived(
        activeCategory === "all"
            ? certificates
            : certificates.filter((c) => c.category === activeCategory),
    );

    interface BundleGroup {
        bundle_id: string;
        label: string;
        master: Certificate;
        members: Certificate[];
    }

    // Separate top Anchor Passes (up to 3 flagship standalone credentials),
    // Track Bundles, and Verification Ledger entries.
    const anchorCerts = $derived.by<Certificate[]>(() => {
        const standalone = shown.filter((c) => !c.bundle_id);
        if (standalone.length > 0) {
            return standalone.slice(0, 3);
        }
        return shown.slice(0, 3);
    });

    const anchorIds = $derived(new Set(anchorCerts.map((c) => c.id)));

    const bundleGroups = $derived.by<BundleGroup[]>(() => {
        const groups = new Map<string, Certificate[]>();
        for (const c of shown) {
            if (!c.bundle_id || anchorIds.has(c.id)) continue;
            const list = groups.get(c.bundle_id);
            if (list) list.push(c);
            else groups.set(c.bundle_id, [c]);
        }
        const out: BundleGroup[] = [];
        for (const [bundle_id, members] of groups.entries()) {
            if (members.length <= 1) continue;
            const master = members.find((m) => m.bundle_master) ?? members[0];
            out.push({
                bundle_id,
                label: master.bundle_label || master.category_label,
                master,
                members: [master, ...members.filter((m) => m.id !== master.id)],
            });
        }
        return out;
    });

    const collapsedBundleIds = $derived(
        new Set(
            bundleGroups
                .filter((g) => !isBundleExpanded(g.bundle_id))
                .map((g) => g.bundle_id),
        ),
    );

    const ledgerCerts = $derived(
        shown.filter(
            (c) => !anchorIds.has(c.id) && !collapsedBundleIds.has(c.bundle_id),
        ),
    );

    const inspectOrder = $derived([...anchorCerts, ...shown.filter((c) => !anchorIds.has(c.id))]);

    function openDossier(cert: Certificate) {
        void loadDossierDrawer();
        peekCert = null;
        inspectCert = cert;
    }

    export function openCertificateByTitle(title: string) {
        const needle = title.trim().toLowerCase();
        const match =
            certificates.find((c) => c.title.trim().toLowerCase() === needle) ??
            certificates.find((c) => c.title.toLowerCase().includes(needle));
        if (match) {
            openDossier(match);
        }
    }

    function updatePeek(cert: Certificate, e: MouseEvent) {
        peekCert = cert;
        peekX = e.clientX;
        peekY = e.clientY;
    }

    function formatShortDate(d?: string): string {
        if (!d) return "—";
        const parts = d.split("-");
        const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
        if (parts.length < 2) return parts[0];
        const m = months[parseInt(parts[1], 10) - 1] || "";
        return m ? `${m} ${parts[0]}` : parts[0];
    }
</script>

<div class="cs-shell" onpointerenter={() => { void loadDossierDrawer(); }}>
    {#if certificates.length > 0}
        <!-- ── Toolbar: Category filters + Dossier / Grid toggle ── -->
        <div class="cs-toolbar">
            <div class="cs-group" role="group" aria-label="Filter certificates by category">
                <span class="cs-group-label" aria-hidden="true">Archive</span>
                <button
                    type="button"
                    class="cs-pill"
                    aria-pressed={activeCategory === "all"}
                    onclick={() => setCategory("all")}
                >
                    All <span class="cs-pill-count">{certificates.length}</span>
                </button>
                {#each categories as cat (cat.key)}
                    <button
                        type="button"
                        class="cs-pill"
                        aria-pressed={activeCategory === cat.key}
                        onclick={() => setCategory(cat.key)}
                    >
                        {cat.label} <span class="cs-pill-count">{cat.count}</span>
                    </button>
                {/each}
            </div>

            <div class="cs-right-controls">
                <div class="cs-view-switch" role="group" aria-label="Certificate layout mode">
                    <button
                        type="button"
                        class="cs-view-btn"
                        class:active={viewMode === "dossier"}
                        aria-pressed={viewMode === "dossier"}
                        onclick={() => (viewMode = "dossier")}
                    >
                        Dossier
                    </button>
                    <button
                        type="button"
                        class="cs-view-btn"
                        class:active={viewMode === "grid"}
                        aria-pressed={viewMode === "grid"}
                        onclick={() => (viewMode = "grid")}
                    >
                        Grid
                    </button>
                </div>
            </div>
        </div>

        {#key revealKey}
            {#if viewMode === "dossier"}
                <!-- ── TIER 1: Flagship Anchor Passes (3D tilt + holographic foil) ── -->
                {#if anchorCerts.length > 0}
                    <div class="cs-tier-head">
                        <span class="cs-tier-kicker">01 // Flagship Credentials</span>
                        <span class="cs-tier-hint">Move cursor for foil · click to inspect dossier</span>
                    </div>
                    <div class="cs-anchor-grid">
                        {#each anchorCerts as cert, i (cert.id)}
                            <div class="cs-item" style="--idx: {i + 1}">
                                <CertificateCard
                                    certificate={cert}
                                    index={i}
                                    anchor={true}
                                    onInspect={openDossier}
                                />
                            </div>
                        {/each}
                    </div>
                {/if}

                <!-- ── TIER 2: Fanned Bundle Stack Deck (e.g. DataCamp Track) ── -->
                {#if bundleGroups.length > 0}
                    <div class="cs-tier-head">
                        <span class="cs-tier-kicker">02 // Track Collections</span>
                    </div>
                    <div class="cs-bundles">
                        {#each bundleGroups as bundle (bundle.bundle_id)}
                            {@const isOpen = isBundleExpanded(bundle.bundle_id)}
                            {@const stackPreviews = bundle.members.slice(0, 3)}
                            <div class="bundle-deck-card" class:is-open={isOpen}>
                                <div class="bundle-fan" aria-hidden="true">
                                    {#each stackPreviews.slice().reverse() as preview, layerIdx}
                                        {@const previewUrl = resolveMediaUrl(preview.image_url)}
                                        <div class="fan-layer layer-{stackPreviews.length - 1 - layerIdx}">
                                            {#if previewUrl}
                                                <img use:skeletonImage src={previewUrl} alt="" loading="lazy" />
                                            {/if}
                                        </div>
                                    {/each}
                                </div>

                                <div class="bundle-info">
                                    <div class="bundle-meta-top">
                                        <span class="bundle-badge">
                                            {bundle.members.length} CREDENTIALS IN TRACK
                                        </span>
                                        <span class="bundle-issuer">{bundle.master.issuer}</span>
                                    </div>
                                    <h3 class="bundle-title">{bundle.label}</h3>
                                    <p class="bundle-sub">
                                        Lead credential: <strong>{bundle.master.title}</strong>
                                        {#if bundle.members.length > 1}
                                            + {bundle.members.length - 1} supporting modules
                                        {/if}
                                    </p>

                                    <div class="bundle-actions">
                                        <button
                                            type="button"
                                            class="bundle-btn primary"
                                            onclick={() => openDossier(bundle.master)}
                                        >
                                            Inspect Lead Pass
                                        </button>
                                        <button
                                            type="button"
                                            class="bundle-btn"
                                            onclick={() => toggleBundle(bundle.bundle_id)}
                                        >
                                            {isOpen
                                                ? `Collapse ${bundle.members.length} items`
                                                : `Fan Out All ${bundle.members.length} in Ledger`}
                                        </button>
                                    </div>
                                </div>
                            </div>
                        {/each}
                    </div>
                {/if}

                <!-- ── TIER 3: Swiss Verification Ledger (with floating thumbnail peek) ── -->
                {#if ledgerCerts.length > 0}
                    <div class="cs-tier-head">
                        <span class="cs-tier-kicker">
                            {bundleGroups.length > 0 ? "03" : "02"} // Verification Ledger
                        </span>
                        <span class="cs-tier-hint">
                            {ledgerCerts.length} {ledgerCerts.length === 1 ? "entry" : "entries"} · click row to verify
                        </span>
                    </div>

                    <div class="ledger-table">
                        {#each ledgerCerts as cert, i (cert.id)}
                            <button
                                type="button"
                                class="ledger-row"
                                onclick={() => openDossier(cert)}
                                onmouseenter={(e) => updatePeek(cert, e)}
                                onmousemove={(e) => updatePeek(cert, e)}
                                onmouseleave={() => (peekCert = null)}
                            >
                                <span class="ledger-idx">{String(anchorCerts.length + i + 1).padStart(2, "0")}</span>
                                <span class="ledger-main">
                                    <span class="ledger-title">{cert.title}</span>
                                    {#if cert.note}
                                        <span class="ledger-note">{cert.note}</span>
                                    {/if}
                                </span>
                                <span class="ledger-issuer">{cert.issuer}</span>
                                <span class="ledger-cat">{cert.category_label}</span>
                                <span class="ledger-date">{formatShortDate(cert.date)}</span>
                                <span class="ledger-status">
                                    {#if cert.is_verified}
                                        <span class="status-verified">VERIFIED</span>
                                    {/if}
                                    <span class="status-kind">{cert.kind.toUpperCase()}</span>
                                    <span class="status-arrow" aria-hidden="true">&#8599;</span>
                                </span>
                            </button>
                        {/each}
                    </div>
                {/if}
            {:else}
                <!-- ── Classic Responsive Foil Grid Mode ── -->
                <div class="cs-grid">
                    {#each shown as cert, i (cert.id)}
                        <div class="cs-item" style="--idx: {i + 1}">
                            <CertificateCard
                                certificate={cert}
                                index={i}
                                anchor={i < 3}
                                onInspect={openDossier}
                            />
                        </div>
                    {/each}
                </div>
            {/if}
        {/key}
    {:else}
        <div class="cs-empty">No certificates yet.</div>
    {/if}
</div>

<!-- Cursor-attached floating preview thumbnail for ledger rows -->
{#if peekCert && peekCert.image_url}
    {@const peekImg = resolveMediaUrl(peekCert.image_url)}
    {#if peekImg}
        <div
            class="ledger-peek"
            style="transform: {peekTransform};"
            aria-hidden="true"
        >
            <img src={peekImg} alt="" />
            <span class="ledger-peek-cap">{peekCert.issuer}</span>
        </div>
    {/if}
{/if}

{#if inspectCert && DossierDrawer}
    <DossierDrawer
        certificate={inspectCert}
        list={inspectOrder}
        onClose={() => (inspectCert = null)}
        onSelect={(next) => (inspectCert = next)}
    />
{/if}

<style>
    .cs-shell {
        margin-top: 1.5rem;
        width: 100%;
    }

    /* ── Toolbar ── */
    .cs-toolbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 0.75rem;
        margin-bottom: 1.4rem;
        padding-bottom: 0.9rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    }

    .cs-group {
        display: inline-flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.4rem;
    }

    .cs-group-label {
        font-family: var(--font-heading);
        font-size: 0.58rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.18em;
        color: var(--text-muted);
        margin-right: 0.35rem;
    }

    .cs-pill {
        appearance: none;
        cursor: pointer;
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        font-family: var(--font-heading);
        font-size: 0.62rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: rgba(255, 255, 255, 0.55);
        background: transparent;
        border: 1px solid rgba(255, 255, 255, 0.1);
        padding: 0.42rem 0.8rem;
        transition: color 0.2s ease, border-color 0.2s ease, background 0.2s ease;
    }

    .cs-pill:hover {
        color: var(--text-primary);
        border-color: rgba(255, 255, 255, 0.28);
    }

    .cs-pill[aria-pressed="true"] {
        color: var(--accent, #ff4400);
        border-color: var(--accent, #ff4400);
        background: rgba(255, 68, 0, 0.08);
    }

    .cs-pill-count {
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 0.58rem;
        opacity: 0.65;
    }

    .cs-view-switch {
        display: inline-flex;
        border: 1px solid rgba(255, 255, 255, 0.12);
    }

    .cs-view-btn {
        appearance: none;
        background: transparent;
        border: none;
        color: var(--text-muted);
        font-family: var(--font-heading);
        font-size: 0.6rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        padding: 0.42rem 0.85rem;
        cursor: pointer;
        transition: background 0.15s, color 0.15s;
    }

    .cs-view-btn.active {
        background: var(--accent, #ff4400);
        color: #000;
    }

    /* ── Tier Headers ── */
    .cs-tier-head {
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        gap: 0.75rem;
        margin: 1.5rem 0 0.85rem;
        flex-wrap: wrap;
    }

    .cs-tier-kicker {
        font-family: var(--font-heading);
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: var(--accent, #ff4400);
    }

    .cs-tier-hint {
        font-size: 0.7rem;
        color: var(--text-muted);
        letter-spacing: 0.04em;
    }

    /* ── Anchor Foil Cards Grid ── */
    .cs-anchor-grid,
    .cs-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 1.25rem;
    }

    .cs-item {
        min-width: 0;
    }

    /* ── Fanned Bundle Deck ── */
    .cs-bundles {
        display: flex;
        flex-direction: column;
        gap: 1rem;
    }

    .bundle-deck-card {
        display: grid;
        grid-template-columns: 240px 1fr;
        gap: 1.5rem;
        align-items: center;
        padding: 1.35rem 1.5rem;
        background: rgba(14, 17, 22, 0.92);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-left: 4px solid var(--accent, #ff4400);
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }

    .bundle-deck-card:hover {
        border-color: rgba(255, 68, 0, 0.4);
        box-shadow: 5px 5px 0 rgba(0, 0, 0, 0.5);
    }

    .bundle-fan {
        position: relative;
        height: 150px;
        width: 220px;
        margin: 0 auto;
    }

    .fan-layer {
        position: absolute;
        inset: 10px 14px;
        background: #070a0f;
        border: 1px solid rgba(255, 255, 255, 0.18);
        overflow: hidden;
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.45);
        transition: transform 0.35s cubic-bezier(0.16, 1, 0.3, 1);
    }

    .fan-layer img {
        width: 100%;
        height: 100%;
        object-fit: cover;
        display: block;
    }

    .fan-layer.layer-0 {
        z-index: 3;
        transform: rotate(0deg);
    }
    .fan-layer.layer-1 {
        z-index: 2;
        transform: translate(-10px, 4px) rotate(-4deg);
        opacity: 0.85;
    }
    .fan-layer.layer-2 {
        z-index: 1;
        transform: translate(12px, 6px) rotate(4.5deg);
        opacity: 0.7;
    }

    .bundle-deck-card:hover .fan-layer.layer-0 {
        transform: translateY(-4px) scale(1.02);
    }
    .bundle-deck-card:hover .fan-layer.layer-1 {
        transform: translate(-22px, 2px) rotate(-7deg);
    }
    .bundle-deck-card:hover .fan-layer.layer-2 {
        transform: translate(24px, 4px) rotate(7deg);
    }

    .bundle-meta-top {
        display: flex;
        align-items: center;
        gap: 0.65rem;
        flex-wrap: wrap;
        margin-bottom: 0.4rem;
    }

    .bundle-badge {
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 0.64rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        color: var(--accent, #ff4400);
        border: 1px solid rgba(255, 68, 0, 0.45);
        background: rgba(255, 68, 0, 0.08);
        padding: 0.18rem 0.5rem;
    }

    .bundle-issuer {
        font-size: 0.75rem;
        color: var(--text-muted);
    }

    .bundle-title {
        margin: 0 0 0.35rem;
        font-family: var(--font-heading);
        font-size: 1.2rem;
        color: var(--text-primary);
    }

    .bundle-sub {
        margin: 0 0 1rem;
        font-size: 0.86rem;
        color: var(--text-secondary);
        line-height: 1.5;
    }

    .bundle-actions {
        display: flex;
        gap: 0.6rem;
        flex-wrap: wrap;
    }

    .bundle-btn {
        appearance: none;
        cursor: pointer;
        border: 1px solid rgba(255, 255, 255, 0.2);
        background: transparent;
        color: var(--text-primary);
        font-family: var(--font-heading);
        font-size: 0.64rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.09em;
        padding: 0.48rem 0.9rem;
        transition: border-color 0.15s, color 0.15s, background 0.15s;
    }

    .bundle-btn:hover {
        border-color: var(--accent, #ff4400);
        color: var(--accent, #ff4400);
    }

    .bundle-btn.primary {
        background: var(--accent, #ff4400);
        border-color: var(--accent, #ff4400);
        color: #000;
    }

    .bundle-btn.primary:hover {
        opacity: 0.9;
        color: #000;
    }

    /* ── Swiss Verification Ledger ── */
    .ledger-table {
        border: 1px solid rgba(255, 255, 255, 0.1);
        background: rgba(11, 16, 24, 0.86);
        display: flex;
        flex-direction: column;
    }

    .ledger-row {
        appearance: none;
        width: 100%;
        text-align: left;
        background: transparent;
        border: none;
        border-bottom: 1px solid rgba(255, 255, 255, 0.06);
        padding: 0.8rem 1rem;
        display: grid;
        grid-template-columns: 36px minmax(0, 2.2fr) minmax(0, 1.2fr) minmax(0, 0.95fr) 78px auto;
        gap: 0.75rem;
        align-items: center;
        cursor: pointer;
        color: inherit;
        transition: background 0.15s ease, border-left-color 0.15s ease;
        border-left: 3px solid transparent;
    }

    .ledger-row:last-child {
        border-bottom: none;
    }

    .ledger-row:hover,
    .ledger-row:focus-visible {
        background: rgba(255, 68, 0, 0.06);
        border-left-color: var(--accent, #ff4400);
        outline: none;
    }

    .ledger-idx {
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 0.72rem;
        color: var(--text-muted);
    }

    .ledger-main {
        display: flex;
        flex-direction: column;
        min-width: 0;
        gap: 0.15rem;
    }

    .ledger-title {
        font-size: 0.9rem;
        font-weight: 600;
        color: var(--text-primary);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    .ledger-note {
        font-size: 0.72rem;
        color: var(--text-muted);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    .ledger-issuer,
    .ledger-cat,
    .ledger-date {
        font-size: 0.78rem;
        color: var(--text-secondary);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    .ledger-date {
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 0.72rem;
        color: var(--text-muted);
    }

    .ledger-status {
        display: inline-flex;
        align-items: center;
        justify-content: flex-end;
        gap: 0.4rem;
    }

    .status-verified {
        font-size: 0.58rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        color: #34d399;
        border: 1px solid rgba(52, 211, 153, 0.35);
        padding: 2px 5px;
    }

    .status-kind {
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 0.6rem;
        color: var(--text-muted);
        border: 1px solid rgba(255, 255, 255, 0.12);
        padding: 2px 5px;
    }

    .status-arrow {
        color: var(--accent, #ff4400);
        font-size: 0.85rem;
        opacity: 0.65;
        transition: transform 0.15s, opacity 0.15s;
    }

    .ledger-row:hover .status-arrow {
        opacity: 1;
        transform: translate(2px, -2px);
    }

    /* ── Cursor Floating Peek ── */
    .ledger-peek {
        position: fixed;
        top: 0;
        left: 0;
        width: 220px;
        background: #090d14;
        border: 1.5px solid var(--accent, #ff4400);
        box-shadow: 6px 6px 0 rgba(0, 0, 0, 0.6);
        z-index: 90;
        pointer-events: none;
        padding: 4px;
    }

    .ledger-peek img {
        width: 100%;
        aspect-ratio: 4 / 3;
        object-fit: cover;
        display: block;
    }

    .ledger-peek-cap {
        display: block;
        font-size: 0.64rem;
        color: var(--text-secondary);
        padding: 4px 4px 2px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    .cs-empty {
        padding: 3rem 1rem;
        text-align: center;
        color: var(--text-muted);
        border: 1px dashed rgba(255, 255, 255, 0.15);
    }

    /* ── Light Mode ── */
    :where(:global(body.light-mode)) .cs-toolbar {
        border-bottom-color: rgba(0, 0, 0, 0.1);
    }
    :where(:global(body.light-mode)) .cs-pill {
        color: rgba(0, 0, 0, 0.72);
        border-color: rgba(0, 0, 0, 0.2);
    }
    :where(:global(body.light-mode)) .cs-pill:hover {
        color: #111;
        border-color: rgba(0, 0, 0, 0.4);
    }
    :where(:global(body.light-mode)) .cs-pill[aria-pressed="true"] {
        color: #b33600;
        border-color: #b33600;
        background: #ffffff;
    }
    :where(:global(body.light-mode)) .cs-view-switch {
        border-color: rgba(0, 0, 0, 0.2);
    }
    :where(:global(body.light-mode)) .cs-view-btn.active {
        background: #b33600;
        color: #ffffff;
    }
    :where(:global(body.light-mode)) .bundle-deck-card,
    :where(:global(body.light-mode)) .ledger-table {
        background: rgba(245, 245, 240, 0.94);
        border-color: rgba(0, 0, 0, 0.16);
    }
    :where(:global(body.light-mode)) .ledger-row {
        border-bottom-color: rgba(0, 0, 0, 0.08);
    }
    :where(:global(body.light-mode)) .bundle-btn:not(.primary),
    :where(:global(body.light-mode)) .status-kind {
        border-color: rgba(0, 0, 0, 0.22);
    }
    :where(:global(body.light-mode)) .bundle-btn.primary {
        background: #b33600;
        border-color: #b33600;
        color: #ffffff;
    }
    :where(:global(body.light-mode)) .status-verified {
        color: #065f46;
        border-color: rgba(6, 95, 70, 0.35);
    }
    :where(:global(body.light-mode)) .status-arrow {
        color: #b33600;
        opacity: 0.9;
    }
    :where(:global(body.light-mode)) .ledger-peek {
        background: #ffffff;
        box-shadow: 6px 6px 0 rgba(0, 0, 0, 0.16);
    }

    /* ── Responsive ── */
    @media (max-width: 1024px) {
        .cs-anchor-grid,
        .cs-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
        .ledger-row {
            grid-template-columns: 32px minmax(0, 1.8fr) minmax(0, 1fr) 72px auto;
        }
        .ledger-cat {
            display: none;
        }
    }

    @media (max-width: 768px) {
        .cs-anchor-grid,
        .cs-grid {
            grid-template-columns: 1fr;
        }
        .bundle-deck-card {
            grid-template-columns: 1fr;
            gap: 1rem;
            padding: 1.1rem;
        }
        .ledger-row {
            grid-template-columns: 28px minmax(0, 1fr) auto;
            gap: 0.5rem;
            padding: 0.75rem;
        }
        .ledger-issuer,
        .ledger-date {
            display: none;
        }
        .ledger-peek {
            display: none;
        }
        .cs-group {
            width: 100%;
            overflow-x: auto;
            flex-wrap: nowrap;
            scrollbar-width: none;
        }
        .cs-group::-webkit-scrollbar {
            display: none;
        }
        .cs-pill {
            flex: 0 0 auto;
        }
    }

    @media (prefers-reduced-motion: reduce) {
        .fan-layer,
        .status-arrow,
        .cs-pill,
        .bundle-deck-card {
            transition: none;
        }
    }
</style>
