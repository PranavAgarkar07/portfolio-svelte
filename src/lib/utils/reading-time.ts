/**
 * Lightweight reading-time helpers. Kept separate from markdown.ts so pages
 * that only need an estimate (such as the blog listing cards) do not pull the
 * markdown renderer and DOMPurify into their JS chunk.
 */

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
