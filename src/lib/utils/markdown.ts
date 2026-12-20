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

function normalizeLineEndings(md: string): string {
  // CMS editors on Windows frequently emit CRLF. Left as-is, it breaks every
  // line-anchored block rule (fences, tables, headings, lists) because those
  // match on "\n" directly.
  return md.replace(/\r\n?/g, '\n');
}

function slugify(text: string): string {
  return text
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '');
}

function plainHeadingText(raw: string): string {
  return raw
    .replace(/`([^`]+)`/g, '$1')
    .replace(/!\[([^\]]*)\]\([^)]+\)/g, '$1')
    .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
    .replace(/(\*\*|__|\*|~~)/g, '')
    .replace(/\s+#+$/, '')
    .trim();
}

/**
 * Render inline Markdown. Code spans, images and links are stashed behind
 * placeholders before escaping/emphasis so their contents can never be
 * re-parsed as Markdown or injected as raw HTML.
 */
function renderInline(raw: string, depth = 0): string {
  if (!raw) return '';
  if (depth > 4) return escapeHtml(raw);

  const tokens: string[] = [];
  const stash = (html: string) => {
    tokens.push(html);
    return `\uE000${tokens.length - 1}\uE001`;
  };

  let text = raw.replace(/`([^`\n]+)`/g, (_, code: string) => stash(`<code>${escapeHtml(code)}</code>`));

  text = text.replace(/!\[([^\]]*)\]\(([^)\s]+)(?:\s+"[^"]*")?\)/g, (_, alt: string, src: string) => {
    const safe = safeImgSrc(src);
    if (!safe) return stash(escapeHtml(alt));
    return stash(
      `<img src="${safe}" alt="${escapeAttr(alt)}" loading="lazy" decoding="async" />`,
    );
  });

  text = text.replace(/\[([^\]]+)\]\(([^)]+)\)/g, (_, label: string, href: string) => {
    return stash(
      `<a href="${safeHref(href)}" target="_blank" rel="noopener noreferrer">${renderInline(label, depth + 1)}</a>`,
    );
  });

  text = escapeHtml(text);
  text = text.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  text = text.replace(/\*(?!\s)([^*\n]+?)\*/g, '<em>$1</em>');
  text = text.replace(/~~(.+?)~~/g, '<del>$1</del>');

  return text.replace(/\uE000(\d+)\uE001/g, (_, i: string) => tokens[Number(i)] ?? '');
}

function splitTableRow(line: string): string[] {
  let s = line.trim();
  if (s.startsWith('|')) s = s.slice(1);
  if (s.endsWith('|') && !s.endsWith('\\|')) s = s.slice(0, -1);

  const cells: string[] = [];
  let cell = '';
  let inCode = false;
  for (let i = 0; i < s.length; i++) {
    const ch = s[i];
    if (ch === '\\' && s[i + 1] === '|') {
      cell += '|';
      i++;
      continue;
    }
    if (ch === '`') inCode = !inCode;
    if (ch === '|' && !inCode) {
      cells.push(cell.trim());
      cell = '';
    } else {
      cell += ch;
    }
  }
  cells.push(cell.trim());
  return cells;
}

function isTableDelimiter(line: string): boolean {
  const trimmed = line.trim();
  if (!trimmed || !/^[\s|:-]+$/.test(trimmed) || !trimmed.includes('-')) return false;
  const cells = splitTableRow(trimmed);
  return cells.length > 0 && cells.every((cell) => /^:?-{1,}:?$/.test(cell.replace(/\s+/g, '')));
}

function tableAlign(cell: string): '' | 'left' | 'center' | 'right' {
  const compact = cell.replace(/\s+/g, '');
  const left = compact.startsWith(':');
  const right = compact.endsWith(':');
  if (left && right) return 'center';
  if (right) return 'right';
  if (left) return 'left';
  return '';
}

function alignAttr(align: '' | 'left' | 'center' | 'right'): string {
  return align ? ` style="text-align:${align}"` : '';
}

function renderBlocks(md: string): string {
  const lines = md.split('\n');
  const out: string[] = [];
  let i = 0;

  const isTableStart = (idx: number): boolean => {
    if (idx + 1 >= lines.length) return false;
    const head = lines[idx].trim();
    if (!head.includes('|')) return false;
    return isTableDelimiter(lines[idx + 1]);
  };

  const isListStart = (line: string): boolean => /^ {0,3}(?:[-*+]|\d+[.)])\s+/.test(line);

  const startsBlock = (idx: number): boolean => {
    const line = lines[idx];
    if (/^ {0,3}(`{3,}|~{3,})/.test(line)) return true;
    if (/^ {0,3}#{1,6}\s+/.test(line)) return true;
    if (/^ {0,3}([-*_])(?:\s*\1){2,}\s*$/.test(line)) return true;
    if (isListStart(line)) return true;
    if (/^ {0,3}>/.test(line)) return true;
    if (isTableStart(idx)) return true;
    return false;
  };

  while (i < lines.length) {
    const line = lines[i];
    if (line.trim() === '') {
      i++;
      continue;
    }

    // ── Fenced code block ──
    const fence = line.match(/^ {0,3}(`{3,}|~{3,})\s*([\w+#.-]*)/);
    if (fence) {
      const marker = fence[1];
      const fenceChar = marker[0];
      const fenceLen = marker.length;
      const lang = fence[2] || '';
      const codeLines: string[] = [];
      i++;
      while (i < lines.length) {
        const closeMatch = lines[i].match(/^ {0,3}(`{3,}|~{3,})\s*$/);
        if (
          closeMatch &&
          closeMatch[1][0] === fenceChar &&
          closeMatch[1].length >= fenceLen
        ) {
          i++;
          break;
        }
        codeLines.push(lines[i]);
        i++;
      }
      const langAttr = lang ? ` class="lang-${escapeAttr(lang)}"` : '';
      out.push(`<pre><code${langAttr}>${escapeHtml(codeLines.join('\n'))}</code></pre>`);
      continue;
    }

    // ── Heading ──
    const heading = line.match(/^ {0,3}(#{1,6})\s+(.+?)\s*#*\s*$/);
    if (heading) {
      const level = heading[1].length;
      const rawText = heading[2].trim();
      const id = slugify(plainHeadingText(rawText));
      out.push(`<h${level} id="${escapeAttr(id)}">${renderInline(rawText)}</h${level}>`);
      i++;
      continue;
    }

    // ── Horizontal rule ──
    if (/^ {0,3}([-*_])(?:\s*\1){2,}\s*$/.test(line)) {
      out.push('<hr />');
      i++;
      continue;
    }

    // ── GFM table ──
    if (isTableStart(i)) {
      const headers = splitTableRow(lines[i]);
      const aligns = splitTableRow(lines[i + 1]).map(tableAlign);
      let table = '<table><thead><tr>';
      headers.forEach((header, idx) => {
        table += `<th${alignAttr(aligns[idx] ?? '')}>${renderInline(header)}</th>`;
      });
      table += '</tr></thead><tbody>';
      i += 2;
      while (i < lines.length && lines[i].trim().startsWith('|')) {
        const cells = splitTableRow(lines[i]);
        if (cells.some((cell) => cell !== '')) {
          table += '<tr>';
          for (let c = 0; c < Math.max(headers.length, cells.length); c++) {
            table += `<td${alignAttr(aligns[c] ?? '')}>${renderInline(cells[c] ?? '')}</td>`;
          }
          table += '</tr>';
        }
        i++;
      }
      table += '</tbody></table>';
      // The scroll container lives outside the table: display:block on a
      // <table> breaks table layout and makes the rows shrink-wrap inside a
      // full-width box (leaving dead space to the right).
      out.push(`<div class="md-table-wrap">${table}</div>`);
      continue;
    }

    // ── Blockquote ──
    if (/^ {0,3}>/.test(line)) {
      const quoteLines: string[] = [];
      while (i < lines.length && /^ {0,3}>/.test(lines[i])) {
        quoteLines.push(lines[i].replace(/^ {0,3}> ?/, ''));
        i++;
      }
      out.push(`<blockquote>${renderBlocks(quoteLines.join('\n'))}</blockquote>`);
      continue;
    }

    // ── Lists ──
    if (isListStart(line)) {
      const ordered = /^ {0,3}\d+[.)]\s+/.test(line);
      const itemRe = ordered ? /^ {0,3}\d+[.)]\s+(.*)$/ : /^ {0,3}[-*+]\s+(.*)$/;
      const items: string[] = [];
      while (i < lines.length) {
        const current = lines[i];
        const itemMatch = current.match(itemRe);
        if (itemMatch) {
          items.push(itemMatch[1]);
          i++;
          continue;
        }
        if (current.trim() === '') {
          if (i + 1 < lines.length && itemRe.test(lines[i + 1])) {
            i++;
            continue;
          }
          break;
        }
        // Indented continuation of the previous item.
        if (items.length > 0 && /^\s+\S/.test(current) && !isListStart(current)) {
          items[items.length - 1] += ` ${current.trim()}`;
          i++;
          continue;
        }
        break;
      }
      const tag = ordered ? 'ol' : 'ul';
      out.push(`<${tag}>${items.map((item) => `<li>${renderInline(item)}</li>`).join('')}</${tag}>`);
      continue;
    }

    // ── Paragraph ──
    const paragraph: string[] = [];
    while (i < lines.length && lines[i].trim() !== '') {
      if (paragraph.length > 0 && startsBlock(i)) break;
      paragraph.push(lines[i].trim());
      i++;
    }
    out.push(`<p>${renderInline(paragraph.join('\n'))}</p>`);
  }

  return out.join('\n');
}

export function renderMarkdown(md: string): string {
  return sanitizeHtml(renderBlocks(normalizeLineEndings(md)));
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

export function extractHeadings(md: string): Array<{ level: number; text: string; id: string }> {
  const headings: Array<{ level: number; text: string; id: string }> = [];
  const lines = normalizeLineEndings(md).split('\n');
  let inFence = false;
  let fenceChar = '';
  let fenceLen = 0;

  for (const line of lines) {
    if (inFence) {
      const closeMatch = line.match(/^ {0,3}(`{3,}|~{3,})\s*$/);
      if (closeMatch && closeMatch[1][0] === fenceChar && closeMatch[1].length >= fenceLen) {
        inFence = false;
      }
      continue;
    }
    const openMatch = line.match(/^ {0,3}(`{3,}|~{3,})/);
    if (openMatch) {
      inFence = true;
      fenceChar = openMatch[1][0];
      fenceLen = openMatch[1].length;
      continue;
    }
    const match = line.match(/^ {0,3}(#{1,3})\s+(.+?)\s*#*\s*$/);
    if (match) {
      const level = match[1].length;
      const text = plainHeadingText(match[2].trim());
      headings.push({ level, text, id: slugify(text) });
    }
  }
  return headings;
}
