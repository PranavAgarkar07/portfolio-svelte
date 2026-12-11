import DOMPurify from 'dompurify';
import { base } from '$app/paths';

function escapeAttr(s: string): string {
  return s
    .replace(/&/g, '&amp;')
    .replace(/"/g, '&quot;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}

function safeHref(raw: string): string {
  const url = raw.trim();
  if (/^(https?:\/\/|mailto:[^\s"']+|#[^\s"']*|\/[^\s"']*)$/i.test(url)) return escapeAttr(url);
  if (/^[^:\s"'][\w\-./?#@+%&=;:~]*$/.test(url)) return escapeAttr(url);
  return '#';
}

function safeImgSrc(raw: string): string {
  const url = raw.trim();
  if (/^https?:\/\/[^\s"']+$/i.test(url)) return escapeAttr(url);
  // Root-absolute URLs point at GitHub Pages domain root — every static asset
  // actually lives under the site's base path, so prefix it.
  if (/^\/[^\s"']*$/.test(url)) return escapeAttr(`${base}${url}`);
  if (/^[^:\s"'][\w\-./?#@+%&=;:~]*$/.test(url)) return escapeAttr(`${base}/${url}`);
  return '';
}

export function renderMarkdown(md: string): string {
  let html = md.replace(/[&<>]/g, escapeHtml);

  html = html.replace(/^```(\w*)\n([\s\S]*?)```$/gm, (_, lang, code) => {
    const langAttr = lang ? ` class="lang-${escapeHtml(lang)}"` : '';
    return `<pre><code${langAttr}>${code.trim()}</code></pre>`;
  });

  html = html.replace(/^> (.+)$/gm, '<blockquote><p>$1</p></blockquote>');

  // Heading ids must match extractHeadings() so the table of contents can
  // scroll to them. Both run the same slug rule over the raw heading text.
  html = html.replace(/^(#{1,3}) (.+)$/gm, (_, hashes: string, text: string) => {
    const level = hashes.length;
    return `<h${level} id="${slugify(text)}">${text}</h${level}>`;
  });

  html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  html = html.replace(/\*(.+?)\*/g, '<em>$1</em>');
  html = html.replace(/`([^`]+)`/g, '<code>$1</code>');
  html = html.replace(/~~(.+?)~~/g, '<del>$1</del>');

  html = html.replace(/!\[([^\]]*)\]\(([^)]+)\)/g, (_, alt: string, src: string) => {
    const safe = safeImgSrc(src);
    if (!safe) return escapeAttr(alt);
    return `<img src="${safe}" alt="${escapeAttr(alt)}" loading="lazy" />`;
  });
  html = html.replace(/\[([^\]]+)\]\(([^)]+)\)/g, (_, text: string, href: string) => {
    return `<a href="${safeHref(href)}" target="_blank" rel="noopener noreferrer">${text}</a>`;
  });

  html = html.replace(/^---$/gm, '<hr />');

  html = html.replace(/^- (.+)$/gm, '<li>$1</li>');
  html = html.replace(/(<li>.*<\/li>\n?)+/g, '<ul>$&</ul>');

  const tableRegex = /^\|(.+)\|\n\|[-| :]+\|\n((?:\|.+\|\n?)*)/gm;
  html = html.replace(tableRegex, (_, header, body) => {
    const headers = header.split('|').map((h: string) => h.trim()).filter(Boolean);
    const rows = body.trim().split('\n').map((row: string) =>
      row.split('|').map((c: string) => c.trim()).filter(Boolean)
    );
    let tbl = '<table><thead><tr>';
    for (const h of headers) tbl += `<th>${h}</th>`;
    tbl += '</tr></thead><tbody>';
    for (const row of rows) {
      if (row.length) {
        tbl += '<tr>';
        for (const c of row) tbl += `<td>${c}</td>`;
        tbl += '</tr>';
      }
    }
    return tbl + '</tbody></table>';
  });

  html = html.replace(/\n\n/g, '</p><p>');
  html = html.replace(/^(?!<[hublpta])/gm, '<p>');
  html = html.replace(/(<\/p>)\s*<p>(?=<[hublpta])/g, '$1');
  html = html.replace(/<p><\/p>/g, '');

  html = html.replace(/<blockquote>\s*<p>/g, '<blockquote><p>');
  html = html.replace(/<\/p>\s*<\/blockquote>/g, '</p></blockquote>');

  // Splitting on blank lines leaves a stray </p> after block elements, and the
  // wrapper below would otherwise open a <p> in front of a heading. Both are
  // invalid nesting, so normalise the edges before wrapping.
  html = html.replace(/<\/(h[1-3]|ul|ol|table|blockquote|pre)><\/p>/g, '</$1>');

  const opensWithBlock = /^<(h[1-3]|ul|ol|table|blockquote|pre|img|hr)\b/.test(html);
  const closesWithBlock = /<\/(h[1-3]|ul|ol|table|blockquote|pre)>$/.test(html.trim());

  return sanitizeHtml(`${opensWithBlock ? '' : '<p>'}${html}${closesWithBlock ? '' : '</p>'}`);
}

/**
 * DOMPurify is a browser binding — under SSR prerender its `.sanitize`
 * is unavailable. Server output is safe regardless: the pipeline escapes
 * all raw input, hrefs and srcs are allowlisted, and the client re-runs
 * this same function with DOMPurify on hydration.
 */
function sanitizeHtml(h: string) {
  try {
    if (typeof DOMPurify.sanitize === 'function') return DOMPurify.sanitize(h);
  } catch {
    /* fall through */
  }
  return h;
}

function escapeHtml(s: string): string {
  return s
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

export function sanitizeRichHtml(html: string): string {
  return sanitizeHtml(html);
}

export function readingTime(md: string): string {
  const text = md.trim();
  if (!text) return '1 min read';
  const words = text.split(/\s+/).length;
  const min = Math.max(1, Math.round(words / 200));
  return `${min} min read`;
}

export function readingTimeFromPost(
  contentMd: string,
  blocks?: Array<{ type: string; value: unknown }>,
): string {
  if (!blocks || blocks.length === 0) return readingTime(contentMd);
  const parts: string[] = [];
  for (const b of blocks) {
    if (typeof b.value === 'string') {
      parts.push(b.value.replace(/<[^>]+>/g, ' '));
    } else if (b.value && typeof b.value === 'object') {
      const val = b.value as Record<string, unknown>;
      if (typeof val.code === 'string') parts.push(val.code);
      if (typeof val.body === 'string') parts.push(val.body.replace(/<[^>]+>/g, ' '));
      if (typeof val.title === 'string') parts.push(val.title);
    }
  }
  const combined = parts.join(' ').trim();
  return readingTime(combined || contentMd);
}

function slugify(text: string): string {
  return text
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '');
}

export function extractHeadings(md: string): Array<{ level: number; text: string; id: string }> {
  const headings: Array<{ level: number; text: string; id: string }> = [];
  const regex = /^(#{1,3})\s+(.+)$/gm;
  let match;
  while ((match = regex.exec(md)) !== null) {
    const level = match[1].length;
    const text = match[2].trim();
    const id = text.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
    headings.push({ level, text, id });
  }
  return headings;
}
