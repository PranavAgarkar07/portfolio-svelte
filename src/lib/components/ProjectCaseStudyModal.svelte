<script lang="ts">
  import { Lightbox } from 'lightbox3';
  import { Badge, Icon, Tag, type IconName } from '$lib/components/ui';
  import { skeletonImage } from '$lib/actions/skeletonImage';
  import StreamFieldRenderer from '$lib/components/cms/StreamFieldRenderer.svelte';
  import type { PortfolioProject, ProjectTelemetry } from '$lib/types';

  interface Props {
    project: PortfolioProject | null;
    telemetry?: ProjectTelemetry | null;
    onClose: () => void;
  }

  let { project, telemetry = null, onClose }: Props = $props();
  let activeSlide = $state(0);

  $effect(() => {
    project;
    activeSlide = 0;
  });

  $effect(() => {
    if (!project || typeof document === 'undefined') return;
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

  function onKeydown(e: KeyboardEvent) {
    if (!project) return;
    if (e.key === 'Escape') onClose();
    if (e.key === 'ArrowRight' && project.images && project.images.length > 1) {
      activeSlide = (activeSlide + 1) % project.images.length;
    }
    if (e.key === 'ArrowLeft' && project.images && project.images.length > 1) {
      activeSlide = (activeSlide - 1 + project.images.length) % project.images.length;
    }
  }

  function formatCommitAge(iso?: string | null): string {
    if (!iso) return '';
    const diffMs = Date.now() - new Date(iso).getTime();
    if (Number.isNaN(diffMs) || diffMs < 0) return '';
    const mins = Math.floor(diffMs / 60000);
    if (mins < 60) return `${mins}m ago`;
    const hours = Math.floor(mins / 60);
    if (hours < 48) return `${hours}h ago`;
    const days = Math.floor(hours / 24);
    return `${days}d ago`;
  }

  let stars = $derived(telemetry?.github_stars ?? project?.githubStars ?? null);
  let forks = $derived(
    typeof telemetry?.extra?.forks_count === 'number' ? telemetry.extra.forks_count : null,
  );
  let latency = $derived(telemetry?.demo_latency_ms ?? null);
  let statusCode = $derived(telemetry?.demo_status_code ?? null);
  let demoHealthy = $derived(
    statusCode !== null ? statusCode >= 200 && statusCode < 400 : Boolean(project?.isLive),
  );
</script>

<svelte:window onkeydown={onKeydown} />

{#if project}
  <div use:portal class="case-portal" data-lenis-prevent>
    <div class="case-backdrop" onclick={onClose} role="presentation"></div>
    <div
      class="case-modal"
      role="dialog"
      aria-modal="true"
      aria-labelledby="case-study-title"
      data-lenis-prevent
    >
    <header class="case-header">
      <div class="case-title-block">
        <div class="case-badges">
          {#if project.seriesTag}
            <span class="case-series">{project.seriesTag}</span>
          {/if}
          <Badge variant={demoHealthy ? 'live' : 'offline'}>
            {#if demoHealthy && latency !== null}
              LIVE · {latency}ms
            {:else if demoHealthy}
              LIVE
            {:else if statusCode}
              HTTP {statusCode}
            {:else}
              OFFLINE
            {/if}
          </Badge>
        </div>
        <h2 id="case-study-title" class="case-title">{project.name}</h2>
      </div>

      <button
        type="button"
        class="case-close"
        onclick={onClose}
        aria-label="Close case study"
      >
        &times;
      </button>
    </header>

    <div class="case-scroll" data-lenis-prevent>
      {#if project.images && project.images.length > 0}
        {@const current = project.images[activeSlide] || project.images[0]}
        <div class="case-gallery">
          <a
            href={current.fullSrc || current.src}
            class="case-hero-img-wrap"
            data-lightbox={`case-${project.slug || 'project'}`}
            data-caption={current.caption || current.alt}
            onclick={(e) => {
              e.preventDefault();
              try {
                (Lightbox as any).instance.open(current.fullSrc || current.src, e.currentTarget);
              } catch {
                window.open(current.fullSrc || current.src, '_blank');
              }
            }}
          >
            <img use:skeletonImage src={current.src} alt={current.alt} class="case-hero-img" />
            <span class="case-zoom-hint">Click to zoom</span>
          </a>
          {#if current.caption || current.alt}
            <p class="case-img-caption">{current.caption || current.alt}</p>
          {/if}

          {#if project.images.length > 1}
            <div class="case-thumbs">
              {#each project.images as img, idx}
                <button
                  type="button"
                  class="case-thumb"
                  class:active={idx === activeSlide}
                  onclick={() => (activeSlide = idx)}
                  aria-label={`Screenshot ${idx + 1}: ${img.alt}`}
                >
                  <img use:skeletonImage src={img.thumbSrc || img.src} alt="" loading="lazy" />
                </button>
              {/each}
            </div>
          {/if}
        </div>
      {/if}

      <p class="case-description">{project.description}</p>

      {#if telemetry || stars !== null}
        <div class="case-telemetry" aria-label="Live project telemetry">
          {#if stars !== null}
            <div class="tel-pill">
              <span class="tel-label">STARS</span>
              <span class="tel-val">{stars}</span>
            </div>
          {/if}
          {#if forks !== null}
            <div class="tel-pill">
              <span class="tel-label">FORKS</span>
              <span class="tel-val">{forks}</span>
            </div>
          {/if}
          {#if latency !== null}
            <div class="tel-pill">
              <span class="tel-label">PING</span>
              <span class="tel-val">{latency} ms</span>
            </div>
          {/if}
          {#if telemetry?.latest_commit_sha}
            <a
              href={telemetry.latest_commit_url || '#'}
              target="_blank"
              rel="noopener noreferrer"
              class="tel-commit"
              title={telemetry.latest_commit_message}
            >
              <span class="tel-label">COMMIT</span>
              <span class="tel-sha">{telemetry.latest_commit_sha.slice(0, 7)}</span>
              <span class="tel-msg">{telemetry.latest_commit_message}</span>
              {#if telemetry.latest_commit_at}
                <span class="tel-age">{formatCommitAge(telemetry.latest_commit_at)}</span>
              {/if}
            </a>
          {/if}
        </div>
      {/if}

      {#if project.details && project.details.length > 0}
        <section class="case-details">
          <h3 class="case-section-label">Architecture &amp; Benchmarks</h3>
          <StreamFieldRenderer blocks={project.details} compact />
        </section>
      {/if}

      <div class="case-tags">
        {#each project.tags as tag}
          <Tag>{tag}</Tag>
        {/each}
      </div>
    </div>

    <footer class="case-footer">
      <div class="case-links">
        {#each project.links as link}
          <a href={link.url} target="_blank" rel="noopener noreferrer" class="case-link">
            <Icon name={link.icon as IconName} size={15} />
            <span>{link.label}</span>
            <Icon name="arrow-up-right" size={13} />
          </a>
        {/each}
      </div>
      <button type="button" class="case-done-btn" onclick={onClose}>Close</button>
    </footer>
    </div>
  </div>
{/if}

<style>
  .case-portal {
    position: fixed;
    inset: 0;
    z-index: 1600;
  }

  .case-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(3, 4, 5, 0.82);
    backdrop-filter: blur(4px);
    z-index: 1600;
  }
  .case-modal {
    position: fixed;
    inset: 50% auto auto 50%;
    transform: translate(-50%, -50%);
    width: min(880px, calc(100vw - 2rem));
    max-height: min(88vh, 900px);
    max-height: min(88dvh, 900px);
    background: #0d131c;
    border: 1.5px solid rgba(255, 255, 255, 0.14);
    border-left: 4px solid var(--accent);
    box-shadow: 10px 10px 0 rgba(0, 0, 0, 0.7);
    z-index: 1601;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }

  .case-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 1rem;
    padding: 1.25rem 1.5rem 1rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  }
  .case-badges {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    margin-bottom: 0.4rem;
    flex-wrap: wrap;
  }
  .case-series {
    font-size: 0.65rem;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: var(--accent);
    border: 1px solid rgba(255, 68, 0, 0.45);
    padding: 0.15rem 0.5rem;
  }
  .case-title {
    margin: 0;
    font-family: var(--font-heading);
    font-size: clamp(1.35rem, 2.5vw, 1.85rem);
    color: var(--text-primary);
    line-height: 1.15;
  }
  .case-close {
    background: transparent;
    border: 1px solid rgba(255, 255, 255, 0.18);
    color: var(--text-secondary);
    width: 34px;
    height: 34px;
    font-size: 1.35rem;
    line-height: 1;
    cursor: pointer;
    flex-shrink: 0;
    transition: border-color 0.15s, color 0.15s;
  }
  .case-close:hover {
    border-color: var(--accent);
    color: var(--accent);
  }

  .case-scroll {
    flex: 1 1 auto;
    min-height: 0;
    overflow-y: auto;
    overscroll-behavior: contain;
    -webkit-overflow-scrolling: touch;
    padding: 1.25rem 1.5rem;
    display: flex;
    flex-direction: column;
    gap: 1.25rem;
  }

  .case-gallery {
    display: flex;
    flex-direction: column;
    gap: 0.6rem;
  }
  .case-hero-img-wrap {
    position: relative;
    display: block;
    background: #06090e;
    border: 1px solid rgba(255, 255, 255, 0.1);
    overflow: hidden;
  }
  .case-hero-img {
    display: block;
    width: 100%;
    max-height: 360px;
    object-fit: cover;
  }
  .case-zoom-hint {
    position: absolute;
    right: 0.6rem;
    bottom: 0.6rem;
    font-size: 0.65rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 0.2rem 0.5rem;
    background: rgba(3, 4, 5, 0.8);
    color: rgba(255, 255, 255, 0.85);
    border: 1px solid rgba(255, 255, 255, 0.15);
  }
  .case-img-caption {
    margin: 0;
    font-size: 0.8rem;
    color: var(--text-muted);
  }
  .case-thumbs {
    display: flex;
    gap: 0.5rem;
    overflow-x: auto;
    padding-bottom: 0.25rem;
  }
  .case-thumb {
    padding: 0;
    border: 2px solid rgba(255, 255, 255, 0.12);
    background: #06090e;
    width: 84px;
    height: 54px;
    cursor: pointer;
    flex-shrink: 0;
    overflow: hidden;
    opacity: 0.7;
    transition: opacity 0.15s, border-color 0.15s;
  }
  .case-thumb.active,
  .case-thumb:hover {
    opacity: 1;
    border-color: var(--accent);
  }
  .case-thumb img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }

  .case-description {
    margin: 0;
    color: var(--text-secondary);
    line-height: 1.7;
    font-size: 0.98rem;
  }

  .case-telemetry {
    display: flex;
    flex-wrap: wrap;
    gap: 0.6rem;
    align-items: center;
  }
  .tel-pill,
  .tel-commit {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.4rem 0.7rem;
    border: 1px solid rgba(255, 255, 255, 0.12);
    background: rgba(255, 255, 255, 0.03);
    font-size: 0.75rem;
    text-decoration: none;
    color: var(--text-primary);
  }
  .tel-commit:hover {
    border-color: var(--accent);
  }
  .tel-label {
    font-size: 0.62rem;
    letter-spacing: 0.1em;
    color: var(--accent);
    font-weight: 700;
  }
  .tel-val,
  .tel-sha {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-weight: 600;
  }
  .tel-msg {
    max-width: 240px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    color: var(--text-secondary);
  }
  .tel-age {
    color: var(--text-muted);
    font-size: 0.7rem;
  }

  .case-section-label {
    font-family: var(--font-heading);
    font-size: 0.78rem;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: var(--text-muted);
    margin: 0 0 0.75rem;
  }

  .case-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
  }

  .case-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    padding: 0.9rem 1.5rem;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    background: rgba(0, 0, 0, 0.25);
    flex-wrap: wrap;
  }
  .case-links {
    display: flex;
    gap: 0.6rem;
    flex-wrap: wrap;
  }
  .case-link,
  .case-done-btn {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.45rem 0.9rem;
    border: 1.5px solid rgba(255, 255, 255, 0.18);
    color: var(--text-primary);
    background: transparent;
    text-decoration: none;
    font-size: 0.76rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    cursor: pointer;
    transition: border-color 0.15s, color 0.15s, background 0.15s;
  }
  .case-link:hover,
  .case-done-btn:hover {
    border-color: var(--accent);
    color: var(--accent);
    background: rgba(255, 68, 0, 0.08);
  }

  :global(body.light-mode) .case-modal {
    background: #f5f5f0;
    border-color: rgba(0, 0, 0, 0.2);
    box-shadow: 10px 10px 0 rgba(0, 0, 0, 0.18);
  }
  :global(body.light-mode) .case-header,
  :global(body.light-mode) .case-footer {
    border-color: rgba(0, 0, 0, 0.1);
  }
  :global(body.light-mode) .case-footer {
    background: rgba(0, 0, 0, 0.04);
  }
  :global(body.light-mode) .tel-pill,
  :global(body.light-mode) .tel-commit,
  :global(body.light-mode) .case-link,
  :global(body.light-mode) .case-done-btn,
  :global(body.light-mode) .case-close {
    border-color: rgba(0, 0, 0, 0.2);
  }

  @media (max-width: 640px) {
    .case-modal {
      width: calc(100vw - 1rem);
      max-height: 92vh;
    }
    .case-header,
    .case-scroll,
    .case-footer {
      padding-left: 1rem;
      padding-right: 1rem;
    }
  }
</style>
