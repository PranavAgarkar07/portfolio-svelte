<script lang="ts">
  import { resolveMediaUrl } from '$lib/api/portfolio';
  import { renderMarkdown, sanitizeRichHtml } from '$lib/utils/markdown';
  import { skeletonImage } from '$lib/actions/skeletonImage';
  import { Icon } from '$lib/components/ui';
  import type { ImageRenditionSummary, StreamFieldBlock } from '$lib/types';

  interface Props {
    blocks: StreamFieldBlock[];
    compact?: boolean;
  }

  let { blocks, compact = false }: Props = $props();
  let copiedKey = $state<string>('');

  interface MetricValue {
    label: string;
    value: string;
    context?: string;
  }

  interface CodeValue {
    language?: string;
    code: string;
    caption?: string;
  }

  interface CalloutValue {
    variant?: 'info' | 'tip' | 'warning';
    title?: string;
    body?: string;
  }

  interface LinkValue {
    label: string;
    url: string;
    icon?: string;
  }

  interface EvidenceValue {
    label: string;
    value: string;
  }

  type RenderGroup =
    | { kind: 'metric-grid'; key: string; items: MetricValue[] }
    | { kind: 'evidence-grid'; key: string; items: EvidenceValue[] }
    | { kind: 'single'; key: string; block: StreamFieldBlock };

  let grouped = $derived.by<RenderGroup[]>(() => {
    const out: RenderGroup[] = [];
    for (let i = 0; i < blocks.length; i++) {
      const b = blocks[i];
      if (!b || b.value == null) continue;
      if (b.type === 'metric' && typeof b.value === 'object') {
        const prev = out[out.length - 1];
        if (prev && prev.kind === 'metric-grid') {
          prev.items.push(b.value as MetricValue);
        } else {
          out.push({
            kind: 'metric-grid',
            key: b.id || `m-${i}`,
            items: [b.value as MetricValue],
          });
        }
        continue;
      }
      if (b.type === 'evidence' && typeof b.value === 'object') {
        const prev = out[out.length - 1];
        if (prev && prev.kind === 'evidence-grid') {
          prev.items.push(b.value as EvidenceValue);
        } else {
          out.push({
            kind: 'evidence-grid',
            key: b.id || `e-${i}`,
            items: [b.value as EvidenceValue],
          });
        }
        continue;
      }
      out.push({ kind: 'single', key: b.id || `b-${i}`, block: b });
    }
    return out;
  });

  function safeExternalUrl(url?: string): string {
    const raw = (url || '').trim();
    return /^https?:\/\//i.test(raw) ? raw : '#';
  }

  async function copyCode(key: string, code: string) {
    try {
      await navigator.clipboard.writeText(code);
      copiedKey = key;
      setTimeout(() => {
        if (copiedKey === key) copiedKey = '';
      }, 1500);
    } catch {
      /* ignore clipboard refusal */
    }
  }
</script>

<div class="streamfield" class:compact>
  {#each grouped as entry (entry.key)}
    {#if entry.kind === 'metric-grid'}
      <div class="sf-metrics">
        {#each entry.items as m}
          <div class="sf-metric-card">
            <span class="sf-metric-value">{m.value}</span>
            <span class="sf-metric-label">{m.label}</span>
            {#if m.context}
              <span class="sf-metric-context">{m.context}</span>
            {/if}
          </div>
        {/each}
      </div>
    {:else if entry.kind === 'evidence-grid'}
      <dl class="sf-evidence">
        {#each entry.items as row}
          <div class="sf-evidence-row">
            <dt>{row.label}</dt>
            <dd>{row.value}</dd>
          </div>
        {/each}
      </dl>
    {:else}
      {@const block = entry.block}
      {#if block.type === 'prose' && typeof block.value === 'string'}
        <div class="sf-prose">{@html sanitizeRichHtml(block.value)}</div>
      {:else if block.type === 'markdown' && typeof block.value === 'string'}
        <div class="sf-prose">{@html renderMarkdown(block.value)}</div>
      {:else if block.type === 'code' && block.value && typeof block.value === 'object'}
        {@const cv = block.value as CodeValue}
        <figure class="sf-code-wrap">
          <div class="sf-code-head">
            <span class="sf-code-lang">{cv.language || 'code'}</span>
            <button
              type="button"
              class="sf-code-copy"
              onclick={() => copyCode(entry.key, cv.code || '')}
              aria-label="Copy code snippet"
            >
              {copiedKey === entry.key ? 'COPIED' : 'COPY'}
            </button>
          </div>
          <pre class="sf-pre"><code>{cv.code}</code></pre>
          {#if cv.caption}
            <figcaption class="sf-caption">{cv.caption}</figcaption>
          {/if}
        </figure>
      {:else if block.type === 'image' && block.value && typeof block.value === 'object'}
        {@const iv = block.value as ImageRenditionSummary}
        {@const imgUrl = resolveMediaUrl(iv.webp?.url || iv.url)}
        {#if imgUrl}
          <figure class="sf-figure">
            <img
              use:skeletonImage
              src={imgUrl}
              alt={iv.alt || iv.title || ''}
              width={iv.webp?.width || iv.width || undefined}
              height={iv.webp?.height || iv.height || undefined}
              loading="lazy"
              decoding="async"
            />
            {#if iv.alt || iv.title}
              <figcaption class="sf-caption">{iv.alt || iv.title}</figcaption>
            {/if}
          </figure>
        {/if}
      {:else if block.type === 'callout' && block.value && typeof block.value === 'object'}
        {@const cov = block.value as CalloutValue}
        <aside class="sf-callout sf-callout-{cov.variant || 'info'}">
          {#if cov.title}
            <strong class="sf-callout-title">{cov.title}</strong>
          {/if}
          {#if cov.body}
            <div class="sf-callout-body">{@html sanitizeRichHtml(cov.body)}</div>
          {/if}
        </aside>
      {:else if block.type === 'link' && block.value && typeof block.value === 'object'}
        {@const lv = block.value as LinkValue}
        <a
          href={safeExternalUrl(lv.url)}
          target="_blank"
          rel="noopener noreferrer"
          class="sf-ext-link"
        >
          <span>{lv.label}</span>
          <Icon name="arrow-up-right" size={14} />
        </a>
      {/if}
    {/if}
  {/each}
</div>

<style>
  .streamfield {
    display: flex;
    flex-direction: column;
    gap: 1.25rem;
  }
  .streamfield.compact {
    gap: 1rem;
  }

  .sf-metrics {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 0.75rem;
  }
  .sf-metric-card {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-left: 3px solid var(--accent);
    padding: 0.85rem 1rem;
    display: flex;
    flex-direction: column;
    gap: 0.2rem;
  }
  .sf-metric-value {
    font-family: var(--font-heading);
    font-size: 1.35rem;
    font-weight: 700;
    color: var(--text-primary);
    line-height: 1.15;
  }
  .sf-metric-label {
    font-size: 0.72rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--accent);
    font-weight: 600;
  }
  .sf-metric-context {
    font-size: 0.78rem;
    color: var(--text-secondary);
    line-height: 1.35;
  }

  .sf-evidence {
    margin: 0;
    border: 1px solid var(--border-color);
    background: rgba(255, 255, 255, 0.02);
  }
  .sf-evidence-row {
    display: grid;
    grid-template-columns: minmax(120px, 34%) 1fr;
    gap: 0.75rem;
    padding: 0.65rem 0.9rem;
    border-bottom: 1px solid var(--border-color);
    font-size: 0.85rem;
  }
  .sf-evidence-row:last-child {
    border-bottom: none;
  }
  .sf-evidence-row dt {
    color: var(--text-muted);
    font-weight: 600;
    text-transform: uppercase;
    font-size: 0.72rem;
    letter-spacing: 0.06em;
  }
  .sf-evidence-row dd {
    margin: 0;
    color: var(--text-primary);
  }

  .sf-prose {
    color: var(--text-secondary);
    line-height: 1.75;
    font-size: 0.95rem;
  }
  .sf-prose :global(h1),
  .sf-prose :global(h2),
  .sf-prose :global(h3) {
    font-family: var(--font-heading);
    color: var(--text-primary);
    margin: 1.4rem 0 0.6rem;
    line-height: 1.25;
  }
  .sf-prose :global(p) {
    margin: 0 0 0.9rem;
  }
  .sf-prose :global(p:last-child) {
    margin-bottom: 0;
  }
  .sf-prose :global(a) {
    color: var(--accent);
    text-decoration: underline;
    text-underline-offset: 2px;
  }
  .sf-prose :global(ul),
  .sf-prose :global(ol) {
    padding-left: 1.35rem;
    margin: 0 0 0.9rem;
  }
  .sf-prose :global(code) {
    background: rgba(255, 255, 255, 0.06);
    padding: 0.12rem 0.35rem;
    font-size: 0.85em;
  }
  /* Markdown tables fill the prose column; the wrapper handles narrow screens. */
  .sf-prose :global(.md-table-wrap) {
    width: 100%;
    max-width: 100%;
    margin: 0.9rem 0;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
  }
  .sf-prose :global(.md-table-wrap table) {
    width: 100%;
    min-width: 100%;
    border-collapse: collapse;
    margin: 0;
  }

  .sf-code-wrap {
    margin: 0;
    border: 1px solid var(--border-color);
    background: #080b10;
  }
  .sf-code-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.45rem 0.75rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    background: rgba(255, 255, 255, 0.03);
  }
  .sf-code-lang {
    font-size: 0.68rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--text-muted);
  }
  .sf-code-copy {
    border: 1px solid rgba(255, 255, 255, 0.16);
    background: transparent;
    color: var(--text-secondary);
    font-size: 0.62rem;
    letter-spacing: 0.1em;
    padding: 0.2rem 0.5rem;
    cursor: pointer;
    transition: border-color 0.15s, color 0.15s;
  }
  .sf-code-copy:hover {
    border-color: var(--accent);
    color: var(--accent);
  }
  .sf-pre {
    margin: 0;
    padding: 0.9rem 1rem;
    overflow-x: auto;
    font-size: 0.84rem;
    line-height: 1.55;
    color: #e2e8f0;
  }

  .sf-figure {
    margin: 0;
    border: 1px solid var(--border-color);
    background: var(--surface-dark);
  }
  .sf-figure img {
    display: block;
    width: 100%;
    height: auto;
  }
  .sf-caption {
    padding: 0.45rem 0.75rem;
    font-size: 0.75rem;
    color: var(--text-muted);
    border-top: 1px solid var(--border-color);
  }

  .sf-callout {
    padding: 0.9rem 1rem;
    border: 1px solid var(--border-color);
    border-left: 3px solid var(--accent);
    background: rgba(255, 68, 0, 0.06);
  }
  .sf-callout-tip {
    border-left-color: #22c55e;
    background: rgba(34, 197, 94, 0.06);
  }
  .sf-callout-warning {
    border-left-color: #f59e0b;
    background: rgba(245, 158, 11, 0.08);
  }
  .sf-callout-title {
    display: block;
    font-size: 0.85rem;
    color: var(--text-primary);
    margin-bottom: 0.35rem;
  }
  .sf-callout-body {
    font-size: 0.88rem;
    color: var(--text-secondary);
    line-height: 1.6;
  }

  .sf-ext-link {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    align-self: flex-start;
    padding: 0.45rem 0.85rem;
    border: 1px solid var(--border-color);
    color: var(--text-primary);
    text-decoration: none;
    font-size: 0.8rem;
    font-weight: 600;
    transition: border-color 0.15s, color 0.15s;
  }
  .sf-ext-link:hover {
    border-color: var(--accent);
    color: var(--accent);
  }

  :global(body.light-mode) .sf-metric-card {
    background: #ffffff;
    border-color: rgba(0, 0, 0, 0.12);
  }
  :global(body.light-mode) .sf-code-wrap {
    background: #f4f4f6;
  }
  :global(body.light-mode) .sf-code-head {
    background: rgba(0, 0, 0, 0.04);
    border-bottom-color: rgba(0, 0, 0, 0.08);
  }
  :global(body.light-mode) .sf-pre {
    color: #18181b;
  }
  :global(body.light-mode) .sf-code-copy {
    border-color: rgba(0, 0, 0, 0.2);
  }
</style>
