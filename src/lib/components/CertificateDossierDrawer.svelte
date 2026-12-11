<script lang="ts">
  import { Lightbox } from 'lightbox3';
  import { resolveMediaUrl } from '$lib/api/portfolio';
  import StreamFieldRenderer from '$lib/components/cms/StreamFieldRenderer.svelte';
  import type { Certificate } from '$lib/types';

  interface Props {
    certificate: Certificate | null;
    list?: Certificate[];
    onClose: () => void;
    onSelect?: (cert: Certificate) => void;
  }

  let { certificate, list = [], onClose, onSelect }: Props = $props();
  let thumbError = $state(false);

  $effect(() => {
    certificate;
    thumbError = false;
  });

  $effect(() => {
    if (!certificate || typeof document === 'undefined') return;
    const prevBodyOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    return () => {
      document.body.style.overflow = prevBodyOverflow;
    };
  });

  function portal(node: HTMLElement) {
    if (typeof document === 'undefined') return {};
    document.body.appendChild(node);
    return {
      destroy() {
        node.remove();
      },
    };
  }

  let currentIndex = $derived(
    certificate && list.length > 0 ? list.findIndex((c) => c.id === certificate.id) : -1,
  );
  let hasPrev = $derived(currentIndex > 0);
  let hasNext = $derived(currentIndex >= 0 && currentIndex < list.length - 1);

  let fileUrl = $derived(resolveMediaUrl(certificate?.file_url));
  let imageUrl = $derived(resolveMediaUrl(certificate?.image_url));
  let isPdf = $derived(certificate?.kind === 'pdf');

  function goPrev() {
    if (hasPrev && onSelect) onSelect(list[currentIndex - 1]);
  }

  function goNext() {
    if (hasNext && onSelect) onSelect(list[currentIndex + 1]);
  }

  function onKeydown(e: KeyboardEvent) {
    if (!certificate) return;
    if (e.key === 'Escape') onClose();
    if (e.key === 'ArrowLeft') goPrev();
    if (e.key === 'ArrowRight') goNext();
  }

  function formatDate(d?: string): string {
    if (!d) return '';
    const parts = d.split('-');
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    if (parts.length < 2) return parts[0];
    const m = months[parseInt(parts[1], 10) - 1] || '';
    if (!m) return parts[0];
    if (parts.length >= 3 && parts[2]) {
      const day = parseInt(parts[2], 10);
      return Number.isNaN(day) ? `${m} ${parts[0]}` : `${m} ${day}, ${parts[0]}`;
    }
    return `${m} ${parts[0]}`;
  }
</script>

<svelte:window onkeydown={onKeydown} />

{#if certificate}
  <div use:portal class="dossier-portal" data-lenis-prevent>
    <div class="dossier-backdrop" onclick={onClose} role="presentation"></div>
    <div
      class="dossier-drawer"
      role="dialog"
      aria-modal="true"
      aria-labelledby="dossier-title"
      data-lenis-prevent
    >
      <header class="dossier-header">
      <div class="dossier-kicker-row">
        <span class="dossier-cat">{certificate.category_label}</span>
        {#if certificate.is_verified}
          <span class="dossier-verified">
            <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M20 6 9 17l-5-5" />
            </svg>
            Verified
          </span>
        {/if}
        {#if currentIndex >= 0}
          <span class="dossier-counter">
            {String(currentIndex + 1).padStart(2, '0')} / {String(list.length).padStart(2, '0')}
          </span>
        {/if}
      </div>
      <div class="dossier-head-main">
        <h3 id="dossier-title" class="dossier-title">{certificate.title}</h3>
        <button
          type="button"
          class="dossier-close"
          onclick={onClose}
          aria-label="Close credential dossier"
        >
          &times;
        </button>
      </div>
      <p class="dossier-issuer">{certificate.issuer}</p>
    </header>

    <div class="dossier-body" data-lenis-prevent>
      {#if imageUrl && !thumbError}
        <div class="dossier-stage">
          <a
            href={isPdf ? fileUrl : imageUrl}
            class="dossier-preview-link"
            onclick={(e) => {
              e.preventDefault();
              try {
                (Lightbox as any).instance.open(imageUrl, e.currentTarget);
              } catch {
                window.open(isPdf ? fileUrl : imageUrl, '_blank');
              }
            }}
          >
            <img
              src={imageUrl}
              alt="{certificate.title} certificate preview"
              class="dossier-preview-img"
              onerror={() => (thumbError = true)}
            />
            <span class="dossier-zoom-pill">
              {isPdf ? 'Zoom Preview' : 'Inspect Full Size'}
            </span>
          </a>
        </div>
      {/if}

      <dl class="dossier-meta-grid">
        <div class="dossier-meta-cell">
          <dt>Issued</dt>
          <dd>{formatDate(certificate.date) || 'Recorded'}</dd>
        </div>
        <div class="dossier-meta-cell">
          <dt>Format</dt>
          <dd>{isPdf ? 'Verified PDF Document' : 'Digital Certificate'}</dd>
        </div>
        {#if certificate.bundle_label}
          <div class="dossier-meta-cell">
            <dt>Track</dt>
            <dd>{certificate.bundle_label}</dd>
          </div>
        {/if}
        {#if certificate.note}
          <div class="dossier-meta-cell dossier-meta-wide">
            <dt>Credential Evidence</dt>
            <dd>{certificate.note}</dd>
          </div>
        {/if}
      </dl>

      {#if certificate.details && certificate.details.length > 0}
        <div class="dossier-details">
          <h4 class="dossier-subhead">Verified Record</h4>
          <StreamFieldRenderer blocks={certificate.details} compact />
        </div>
      {/if}

      {#if certificate.tags && certificate.tags.length > 0}
        <div class="dossier-tags-wrap">
          <h4 class="dossier-subhead">Competencies</h4>
          <div class="dossier-tags">
            {#each certificate.tags as tag}
              <span class="dossier-tag">{tag}</span>
            {/each}
          </div>
        </div>
      {/if}
    </div>

    <footer class="dossier-footer">
      <div class="dossier-steppers">
        <button
          type="button"
          class="dossier-nav-btn"
          disabled={!hasPrev}
          onclick={goPrev}
          aria-label="Previous certificate"
        >
          &larr; Prev
        </button>
        <button
          type="button"
          class="dossier-nav-btn"
          disabled={!hasNext}
          onclick={goNext}
          aria-label="Next certificate"
        >
          Next &rarr;
        </button>
      </div>

      <div class="dossier-actions">
        {#if fileUrl}
          <a
            href={fileUrl}
            target="_blank"
            rel="noopener noreferrer"
            class="dossier-action-btn"
          >
            {isPdf ? 'Open PDF' : 'Open File'} &#8599;
          </a>
        {/if}
        {#if certificate.credential_url}
          <a
            href={certificate.credential_url}
            target="_blank"
            rel="noopener noreferrer"
            class="dossier-action-btn primary"
          >
            Verify Online &#8599;
          </a>
        {/if}
      </div>
    </footer>
    </div>
  </div>
{/if}

<style>
  .dossier-portal {
    position: fixed;
    inset: 0;
    z-index: 1600;
  }

  .dossier-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(3, 4, 5, 0.78);
    backdrop-filter: blur(4px);
    z-index: 1600;
    animation: fadeIn 0.2s ease both;
  }

  .dossier-drawer {
    position: fixed;
    top: 0;
    right: 0;
    bottom: 0;
    height: 100vh;
    height: 100dvh;
    max-height: 100dvh;
    width: min(540px, 100vw);
    background: #0b1018;
    border-left: 3px solid var(--accent, #ff4400);
    box-shadow: -12px 0 40px rgba(0, 0, 0, 0.65);
    z-index: 1601;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    animation: slideInRight 0.26s cubic-bezier(0.16, 1, 0.3, 1) both;
  }

  @keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
  }
  @keyframes slideInRight {
    from { transform: translateX(32px); opacity: 0; }
    to { transform: translateX(0); opacity: 1; }
  }

  .dossier-header {
    padding: 1.25rem 1.4rem 1rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    background: rgba(255, 255, 255, 0.02);
  }
  .dossier-kicker-row {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.55rem;
    flex-wrap: wrap;
  }
  .dossier-cat {
    font-family: var(--font-heading);
    font-size: 0.62rem;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--accent, #ff4400);
  }
  .dossier-verified {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    font-size: 0.62rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #34d399;
    border: 1px solid rgba(52, 211, 153, 0.35);
    background: rgba(52, 211, 153, 0.08);
    padding: 2px 7px;
  }
  .dossier-counter {
    margin-left: auto;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 0.68rem;
    color: var(--text-muted);
  }
  .dossier-head-main {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 0.75rem;
  }
  .dossier-title {
    margin: 0;
    font-family: var(--font-heading);
    font-size: 1.25rem;
    line-height: 1.2;
    color: var(--text-primary);
  }
  .dossier-issuer {
    margin: 0.35rem 0 0;
    font-size: 0.85rem;
    color: var(--text-secondary);
  }
  .dossier-close {
    width: 34px;
    height: 34px;
    flex-shrink: 0;
    border: 1px solid rgba(255, 255, 255, 0.18);
    background: transparent;
    color: var(--text-secondary);
    font-size: 1.35rem;
    line-height: 1;
    cursor: pointer;
    transition: border-color 0.15s, color 0.15s;
  }
  .dossier-close:hover {
    border-color: var(--accent);
    color: var(--accent);
  }

  .dossier-body {
    flex: 1 1 auto;
    min-height: 0;
    overflow-y: auto;
    overscroll-behavior: contain;
    -webkit-overflow-scrolling: touch;
    padding: 1.25rem 1.4rem;
    display: flex;
    flex-direction: column;
    gap: 1.2rem;
  }

  .dossier-stage {
    border: 1px solid rgba(255, 255, 255, 0.1);
    background: #06090e;
    position: relative;
  }
  .dossier-preview-link {
    display: block;
    position: relative;
    aspect-ratio: 4 / 3;
    overflow: hidden;
  }
  .dossier-preview-img {
    width: 100%;
    height: 100%;
    object-fit: contain;
    display: block;
    transition: transform 0.35s ease;
  }
  .dossier-preview-link:hover .dossier-preview-img {
    transform: scale(1.02);
  }
  .dossier-zoom-pill {
    position: absolute;
    right: 0.65rem;
    bottom: 0.65rem;
    font-size: 0.64rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    padding: 0.3rem 0.6rem;
    background: rgba(3, 4, 5, 0.86);
    color: #fff;
    border: 1px solid rgba(255, 255, 255, 0.2);
  }

  .dossier-meta-grid {
    margin: 0;
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    border: 1px solid rgba(255, 255, 255, 0.08);
    background: rgba(255, 255, 255, 0.02);
  }
  .dossier-meta-cell {
    padding: 0.7rem 0.85rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.07);
    border-right: 1px solid rgba(255, 255, 255, 0.07);
  }
  .dossier-meta-cell:nth-child(2n) {
    border-right: none;
  }
  .dossier-meta-wide {
    grid-column: 1 / -1;
    border-right: none;
  }
  .dossier-meta-cell dt {
    font-size: 0.62rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--text-muted);
    margin-bottom: 0.2rem;
  }
  .dossier-meta-cell dd {
    margin: 0;
    font-size: 0.84rem;
    color: var(--text-primary);
    font-weight: 500;
  }

  .dossier-subhead {
    margin: 0 0 0.55rem;
    font-family: var(--font-heading);
    font-size: 0.68rem;
    text-transform: uppercase;
    letter-spacing: 0.14em;
    color: var(--text-muted);
  }
  .dossier-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
  }
  .dossier-tag {
    font-size: 0.7rem;
    padding: 0.25rem 0.55rem;
    border: 1px solid rgba(255, 255, 255, 0.14);
    color: var(--text-secondary);
    background: rgba(255, 255, 255, 0.03);
  }

  .dossier-footer {
    padding: 0.9rem 1.4rem;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    background: rgba(0, 0, 0, 0.25);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    flex-wrap: wrap;
  }
  .dossier-steppers,
  .dossier-actions {
    display: flex;
    gap: 0.5rem;
    align-items: center;
  }
  .dossier-nav-btn,
  .dossier-action-btn {
    border: 1px solid rgba(255, 255, 255, 0.18);
    background: transparent;
    color: var(--text-primary);
    padding: 0.45rem 0.8rem;
    font-family: var(--font-heading);
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    text-decoration: none;
    cursor: pointer;
    transition: border-color 0.15s, color 0.15s, background 0.15s;
  }
  .dossier-nav-btn:disabled {
    opacity: 0.35;
    cursor: not-allowed;
  }
  .dossier-nav-btn:not(:disabled):hover,
  .dossier-action-btn:hover {
    border-color: var(--accent);
    color: var(--accent);
  }
  .dossier-action-btn.primary {
    background: var(--accent, #ff4400);
    border-color: var(--accent, #ff4400);
    color: #000;
  }
  .dossier-action-btn.primary:hover {
    opacity: 0.9;
    color: #000;
  }

  :global(body.light-mode) .dossier-drawer {
    background: #f5f5f0;
    box-shadow: -12px 0 40px rgba(0, 0, 0, 0.18);
  }
  :global(body.light-mode) .dossier-header,
  :global(body.light-mode) .dossier-footer {
    background: rgba(0, 0, 0, 0.03);
    border-color: rgba(0, 0, 0, 0.1);
  }
  :global(body.light-mode) .dossier-stage {
    background: #ffffff;
    border-color: rgba(0, 0, 0, 0.12);
  }
  :global(body.light-mode) .dossier-meta-grid,
  :global(body.light-mode) .dossier-meta-cell,
  :global(body.light-mode) .dossier-tag,
  :global(body.light-mode) .dossier-nav-btn,
  :global(body.light-mode) .dossier-action-btn:not(.primary),
  :global(body.light-mode) .dossier-close {
    border-color: rgba(0, 0, 0, 0.16);
  }
  :global(body.light-mode) .dossier-verified {
    color: #047857;
    background: rgba(4, 120, 87, 0.08);
    border-color: rgba(4, 120, 87, 0.25);
  }

  @media (max-width: 640px) {
    .dossier-drawer {
      top: auto;
      height: 90vh;
      height: 90dvh;
      max-height: 90dvh;
      border-left: none;
      border-top: 3px solid var(--accent, #ff4400);
    }
    .dossier-header,
    .dossier-body,
    .dossier-footer {
      padding-left: 1rem;
      padding-right: 1rem;
    }
  }
</style>
