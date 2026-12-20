<script lang="ts">
  import { onMount } from 'svelte';
  import { SITE } from '$lib/config';

  let { slug, title }: { slug: string; title: string } = $props();

  type ShareNavigator = Navigator & {
    share?: (data: { title?: string; text?: string; url?: string }) => Promise<void>;
  };

  const ICONS = {
    whatsapp:
      'M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z',
    instagram:
      'M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zm0-2.163c-3.259 0-3.667.014-4.947.072-4.358.2-6.78 2.618-6.98 6.98-.059 1.281-.073 1.689-.073 4.948 0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98 1.281.058 1.689.072 4.948.072 3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98-1.281-.059-1.69-.073-4.949-.073zm0 5.838c-3.403 0-6.162 2.759-6.162 6.162s2.759 6.163 6.162 6.163 6.162-2.759 6.162-6.163c0-3.403-2.759-6.162-6.162-6.162zm0 10.162c-2.209 0-4-1.79-4-4 0-2.209 1.791-4 4-4s4 1.791 4 4c0 2.21-1.791 4-4 4zm6.406-11.845c-.796 0-1.441.645-1.441 1.44s.645 1.44 1.441 1.44c.795 0 1.439-.645 1.439-1.44s-.644-1.44-1.439-1.44z',
    linkedin:
      'M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z',
    x: 'M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z',
    telegram:
      'M11.944 0A12 12 0 000 12a12 12 0 0012 12 12 12 0 0012-12A12 12 0 0012 0a12 12 0 00-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 01.171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z',
    copy: 'M16 1H4c-1.1 0-2 .9-2 2v14h2V3h12V1zm3 4H8c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h11c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2zm0 16H8V7h11v14z',
    share:
      'M18 16.08c-.76 0-1.44.3-1.96.77L8.91 12.7c.05-.23.09-.46.09-.7s-.04-.47-.09-.7l7.05-4.11c.54.5 1.25.81 2.04.81 1.66 0 3-1.34 3-3s-1.34-3-3-3-3 1.34-3 3c0 .24.04.47.09.7L8.04 9.81C7.5 9.31 6.79 9 6 9c-1.66 0-3 1.34-3 3s1.34 3 3 3c.79 0 1.5-.31 2.04-.81l7.12 4.16c-.05.21-.08.43-.08.65 0 1.61 1.31 2.92 2.92 2.92 1.61 0 2.92-1.31 2.92-2.92s-1.31-2.92-2.92-2.92z',
  } as const;

  let canNativeShare = $state(false);
  let copied = $state<'' | 'copy' | 'instagram'>('');
  let copyTimer: ReturnType<typeof setTimeout> | undefined;

  const baseUrl = $derived(`${SITE.url}/blog/${slug}`);

  function urlFor(platform: string): string {
    return `${baseUrl}?utm_source=${encodeURIComponent(platform)}`;
  }

  const links = $derived([
    {
      platform: 'whatsapp',
      label: 'WhatsApp',
      icon: ICONS.whatsapp,
      href: `https://wa.me/?text=${encodeURIComponent(`${title} ${urlFor('whatsapp')}`)}`,
    },
    {
      platform: 'linkedin',
      label: 'LinkedIn',
      icon: ICONS.linkedin,
      href: `https://www.linkedin.com/sharing/share-offsite/?url=${encodeURIComponent(urlFor('linkedin'))}`,
    },
    {
      platform: 'x',
      label: 'X',
      icon: ICONS.x,
      href: `https://twitter.com/intent/tweet?text=${encodeURIComponent(title)}&url=${encodeURIComponent(urlFor('x'))}`,
    },
    {
      platform: 'telegram',
      label: 'Telegram',
      icon: ICONS.telegram,
      href: `https://t.me/share/url?url=${encodeURIComponent(urlFor('telegram'))}&text=${encodeURIComponent(title)}`,
    },
  ]);

  onMount(() => {
    canNativeShare = typeof (navigator as ShareNavigator).share === 'function';
    return () => {
      if (copyTimer) clearTimeout(copyTimer);
    };
  });

  async function writeClipboard(text: string): Promise<boolean> {
    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(text);
      } else {
        const textarea = document.createElement('textarea');
        textarea.value = text;
        textarea.setAttribute('readonly', '');
        textarea.style.position = 'absolute';
        textarea.style.left = '-9999px';
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand('copy');
        textarea.remove();
      }
      return true;
    } catch {
      return false;
    }
  }

  function copyPlatformLink(platform: 'copy' | 'instagram') {
    void writeClipboard(urlFor(platform)).then((ok) => {
      if (!ok) return;
      copied = platform;
      if (copyTimer) clearTimeout(copyTimer);
      copyTimer = setTimeout(() => (copied = ''), 2000);
    });
  }

  async function nativeShare() {
    const nav = navigator as ShareNavigator;
    if (typeof nav.share !== 'function') return;
    try {
      await nav.share({ title, url: urlFor('share') });
    } catch {
      // User cancelled or sharing failed; nothing else to do.
    }
  }
</script>

<div class="share-bar" aria-label="Share this post">
  <span class="share-label">Share:</span>
  <div class="share-actions">
    {#each links as link (link.platform)}
      <a
        class="share-btn"
        href={link.href}
        target="_blank"
        rel="noopener noreferrer"
        aria-label={`Share on ${link.label}`}
      >
        <svg class="share-icon" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
          <path d={link.icon} />
        </svg>
        <span>{link.label}</span>
      </a>
    {/each}

    <a
      class="share-btn"
      href="https://www.instagram.com/direct/inbox/"
      target="_blank"
      rel="noopener noreferrer"
      onclick={() => copyPlatformLink('instagram')}
      aria-label="Share via Instagram DM (copies the link and opens Instagram Direct)"
      title="Copies the link and opens Instagram Direct"
    >
      <svg class="share-icon" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
        <path d={ICONS.instagram} />
      </svg>
      <span>{copied === 'instagram' ? 'Copied!' : 'Instagram DM'}</span>
    </a>

    <button type="button" class="share-btn" onclick={() => copyPlatformLink('copy')} aria-label="Copy link">
      <svg class="share-icon" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
        <path d={ICONS.copy} />
      </svg>
      <span>{copied === 'copy' ? 'Copied!' : 'Copy Link'}</span>
    </button>

    {#if canNativeShare}
      <button type="button" class="share-btn" onclick={nativeShare} aria-label="Share">
        <svg class="share-icon" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
          <path d={ICONS.share} />
        </svg>
        <span>Share</span>
      </button>
    {/if}
  </div>
</div>

<style>
  .share-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.5rem;
    font-family: var(--font-heading);
    font-size: 0.7rem;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.1em;
  }
  .share-label {
    margin-right: 0.25rem;
  }
  .share-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
  }
  .share-btn {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    font-family: inherit;
    font-size: inherit;
    letter-spacing: inherit;
    text-transform: inherit;
    line-height: 1;
    color: var(--text-secondary);
    background: transparent;
    border: 1px solid var(--border-color);
    padding: 0.55rem 0.7rem;
    text-decoration: none;
    cursor: pointer;
    transition:
      color 0.2s ease,
      border-color 0.2s ease,
      background 0.2s ease;
  }
  .share-icon {
    width: 15px;
    height: 15px;
    flex-shrink: 0;
  }
  .share-btn:hover {
    color: var(--accent);
    border-color: var(--accent);
    background: rgba(255, 68, 0, 0.06);
  }
  .share-btn:focus-visible {
    outline: 2px solid var(--accent);
    outline-offset: 2px;
  }
  @media (prefers-reduced-motion: reduce) {
    .share-btn {
      transition: none;
    }
  }
</style>
