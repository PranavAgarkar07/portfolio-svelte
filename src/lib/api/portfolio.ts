import { base } from '$app/paths';
import { API_BASE_URL } from '$lib/config';
import { staleWhileRevalidate } from '$lib/utils/cache';
import type {
  BlogImage,
  BlogPost,
  Certificate,
  ContactPayload,
  ImageRenditionSummary,
  PortfolioProject,
  ProjectLink,
  ProjectTelemetry,
  StreamFieldBlock,
} from '$lib/types';

// Show localStorage cache immediately (0ms), then always revalidate in background
// using HTTP cache-bypass so newly published Wagtail CMS edits show up on refresh.
const SWR_TTL_MS = 0;
const SWR_FETCH_INIT: RequestInit = { cache: 'no-cache' };

export function resolveMediaUrl(url?: string | null): string {
  const raw = (url || '').trim();
  if (!raw) return '';
  if (/^(https?:)?\/\//i.test(raw) || raw.startsWith('data:') || raw.startsWith('blob:')) {
    return raw;
  }
  if (raw.startsWith('/media/') || raw.startsWith('/documents/') || raw.startsWith('/api/')) {
    return `${API_BASE_URL}${raw}`;
  }
  const clean = raw.startsWith('/') ? raw : `/${raw}`;
  if (base && clean.startsWith(`${base}/`)) {
    return clean;
  }
  return `${base}${clean}`;
}

export function slugifyName(value: string): string {
  return value
    .toLowerCase()
    .trim()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
}

interface WagtailListResponse<T> {
  meta: { total_count: number };
  items: T[];
}

interface WagtailGalleryEntry {
  id: number;
  sort_order: number;
  alt: string;
  caption: string;
  image: ImageRenditionSummary | null;
}

interface WagtailProjectItem {
  id: number;
  meta: { slug: string; first_published_at?: string };
  title: string;
  description: string;
  featured: boolean;
  series_tag: string;
  github_stars_seed: number;
  is_live: boolean;
  live_url: string;
  live_label: string;
  repo_url: string;
  display_order: number;
  tags: string[];
  gallery_images: WagtailGalleryEntry[];
  details: StreamFieldBlock[];
}

interface WagtailCertItem {
  id: number;
  meta: { slug: string; first_published_at?: string };
  title: string;
  issuer: string;
  date: string;
  category: string;
  category_label: string;
  category_rank: number;
  kind: 'pdf' | 'image';
  file_url: string;
  image_url: string;
  document: { id: number; title: string; url: string } | null;
  thumbnail: ImageRenditionSummary | null;
  note: string;
  credential_url: string;
  tags: string[];
  is_verified: boolean;
  display_order: number;
  bundle_id: string;
  bundle_label: string;
  bundle_master: boolean;
  details: StreamFieldBlock[];
}

interface WagtailBlogItem {
  id: number;
  meta: {
    slug: string;
    first_published_at?: string;
    last_published_at?: string;
  };
  title: string;
  excerpt: string;
  author_name: string;
  cover_image: ImageRenditionSummary | null;
  published_date: string | null;
  tags: string[];
  body: StreamFieldBlock[];
}

function buildFallbackMap<T>(items: T[], keyFn: (item: T) => string): Map<string, T> {
  const map = new Map<string, T>();
  for (const item of items) {
    const key = keyFn(item);
    if (key) map.set(key, item);
  }
  return map;
}

export function normalizeProjects(
  raw: unknown,
  fallbackProjects: PortfolioProject[] = [],
): PortfolioProject[] {
  const payload = raw as WagtailListResponse<WagtailProjectItem>;
  if (!payload || !Array.isArray(payload.items)) return fallbackProjects;

  const fallbackBySlug = buildFallbackMap(fallbackProjects, (p) => p.slug || slugifyName(p.name));

  return payload.items.map((item) => {
    const slug = item.meta?.slug || slugifyName(item.title);
    const fallback = fallbackBySlug.get(slug) || fallbackBySlug.get(slugifyName(item.title));

    const links: ProjectLink[] = [];
    if (item.live_url) {
      links.push({
        label: item.live_label || 'Website',
        url: item.live_url,
        icon: 'external-link',
      });
    }
    if (item.repo_url) {
      links.push({
        label: 'GitHub',
        url: item.repo_url,
        icon: 'github',
      });
    }

    const mappedImages = (item.gallery_images || [])
      .map((entry) => {
        const img = entry.image;
        const src = img?.webp?.url || img?.url || '';
        if (!src) return null;
        return {
          src: resolveMediaUrl(src),
          fullSrc: resolveMediaUrl(img?.url || src),
          thumbSrc: resolveMediaUrl(img?.thumb?.url || src),
          alt: entry.alt || img?.alt || item.title,
          caption: entry.caption || '',
        };
      })
      .filter((img): img is NonNullable<typeof img> => img !== null);

    return {
      id: item.id,
      slug,
      name: item.title,
      description: item.description,
      tags: item.tags || [],
      isLive: item.is_live,
      featured: item.featured,
      seriesTag: item.series_tag || undefined,
      githubStars: item.github_stars_seed,
      images: mappedImages.length > 0 ? mappedImages : (fallback?.images ?? []),
      links: links.length > 0 ? links : (fallback?.links ?? []),
      details: item.details || [],
    };
  });
}

export function normalizeCertifications(
  raw: unknown,
  fallbackCerts: Certificate[] = [],
): Certificate[] {
  const payload = raw as WagtailListResponse<WagtailCertItem>;
  if (!payload || !Array.isArray(payload.items)) return fallbackCerts;

  const fallbackBySlug = buildFallbackMap(fallbackCerts, (c) => c.slug || slugifyName(c.title));

  const mapped: Certificate[] = payload.items.map((item) => {
    const slug = item.meta?.slug || slugifyName(item.title);
    const fallback = fallbackBySlug.get(slug) || fallbackBySlug.get(slugifyName(item.title));

    const rawFile = item.document?.url || item.file_url || fallback?.file_url || '';
    const rawThumb =
      item.thumbnail?.thumb?.url ||
      item.thumbnail?.webp?.url ||
      item.image_url ||
      fallback?.image_url ||
      '';

    return {
      id: item.id,
      slug,
      title: item.title,
      issuer: item.issuer,
      date: item.date,
      category: item.category,
      category_label: item.category_label,
      category_rank: item.category_rank,
      kind: item.kind,
      file_url: rawFile,
      note: item.note,
      credential_url: item.credential_url,
      image_url: rawThumb,
      tags: item.tags || [],
      is_verified: item.is_verified,
      display_order: item.display_order,
      created_at: item.meta?.first_published_at || fallback?.created_at || '',
      bundle_id: item.bundle_id,
      bundle_label: item.bundle_label,
      bundle_master: item.bundle_master,
      details: item.details || [],
    };
  });

  if (fallbackCerts.length > 0) {
    const seen = new Set<string>();
    for (const c of mapped) {
      if (c.slug) seen.add(c.slug);
      seen.add(slugifyName(c.title));
    }
    for (const fc of fallbackCerts) {
      const fSlug = fc.slug || slugifyName(fc.title);
      if (!seen.has(fSlug)) {
        mapped.push(fc);
      }
    }
    mapped.sort((a, b) => a.category_rank - b.category_rank || a.display_order - b.display_order);
  }

  return mapped;
}

export function normalizeBlogPosts(
  raw: unknown,
  fallbackPosts: BlogPost[] = [],
): BlogPost[] {
  const payload = raw as WagtailListResponse<WagtailBlogItem>;
  if (!payload || !Array.isArray(payload.items)) return fallbackPosts;

  const fallbackBySlug = buildFallbackMap(fallbackPosts, (p) => p.slug);

  return payload.items.map((item) => {
    const slug = item.meta?.slug || slugifyName(item.title);
    const fallback = fallbackBySlug.get(slug);
    const bodyBlocks = Array.isArray(item.body) ? item.body : [];

    const markdownParts = bodyBlocks
      .filter((b) => b.type === 'markdown' && typeof b.value === 'string')
      .map((b) => String(b.value));

    const imagesFromBlocks: BlogImage[] = bodyBlocks
      .filter((b) => b.type === 'image' && b.value && typeof b.value === 'object')
      .map((b) => {
        const img = b.value as ImageRenditionSummary;
        return {
          url: resolveMediaUrl(img.webp?.url || img.url),
          alt: img.alt || img.title || '',
        };
      })
      .filter((img) => Boolean(img.url));

    const coverRaw =
      item.cover_image?.webp?.url || item.cover_image?.url || fallback?.cover_image || '';
    const publishedAt =
      item.published_date || item.meta?.first_published_at || fallback?.published_at || '';

    return {
      id: String(item.id),
      slug,
      title: item.title,
      content_md:
        markdownParts.length > 0 ? markdownParts.join('\n\n') : (fallback?.content_md ?? ''),
      body_blocks: bodyBlocks.length > 0 ? bodyBlocks : undefined,
      excerpt: item.excerpt || fallback?.excerpt || '',
      cover_image: coverRaw,
      images: imagesFromBlocks.length > 0 ? imagesFromBlocks : fallback?.images,
      tags: item.tags?.length ? item.tags : (fallback?.tags ?? []),
      published: true,
      published_at: publishedAt,
      author_name: item.author_name || fallback?.author_name || '',
      created_at: item.meta?.first_published_at || publishedAt,
      updated_at: item.meta?.last_published_at || item.meta?.first_published_at || publishedAt,
    };
  });
}

export async function fetchProjectsFromApi(
  fallbackProjects: PortfolioProject[],
  onData: (projects: PortfolioProject[]) => void,
): Promise<boolean> {
  return staleWhileRevalidate<PortfolioProject[]>(
    'wagtail_projects_v1',
    `${API_BASE_URL}/api/v2/projects/?limit=50`,
    SWR_TTL_MS,
    onData,
    (raw) => normalizeProjects(raw, fallbackProjects),
    SWR_FETCH_INIT,
  );
}

export async function fetchProjectTelemetry(
  onData: (items: ProjectTelemetry[]) => void,
): Promise<boolean> {
  return staleWhileRevalidate<ProjectTelemetry[]>(
    'projects_telemetry_v1',
    `${API_BASE_URL}/api/v1/projects-telemetry/`,
    SWR_TTL_MS,
    onData,
    (raw) => (Array.isArray(raw) ? (raw as ProjectTelemetry[]) : []),
    SWR_FETCH_INIT,
  );
}

export async function fetchCertificationsFromApi(
  fallbackCerts: Certificate[],
  onData: (certs: Certificate[]) => void,
): Promise<boolean> {
  return staleWhileRevalidate<Certificate[]>(
    'wagtail_certs_v2',
    `${API_BASE_URL}/api/v2/certifications/?limit=100`,
    SWR_TTL_MS,
    onData,
    (raw) => normalizeCertifications(raw, fallbackCerts),
    SWR_FETCH_INIT,
  );
}

export async function fetchBlogPostsFromApi(
  fallbackPosts: BlogPost[],
  onData: (posts: BlogPost[]) => void,
): Promise<boolean> {
  return staleWhileRevalidate<BlogPost[]>(
    'wagtail_blog_v1',
    `${API_BASE_URL}/api/v2/blog/?limit=50`,
    SWR_TTL_MS,
    onData,
    (raw) => normalizeBlogPosts(raw, fallbackPosts),
    SWR_FETCH_INIT,
  );
}

export type ContactSubmitResult =
  | { ok: true; status: 'queued' | 'accepted'; id?: number }
  | {
      ok: false;
      kind: 'validation' | 'throttled' | 'network' | 'server';
      message: string;
      fieldErrors?: Partial<Record<'name' | 'email' | 'subject' | 'message', string>>;
    };

export async function submitContactInquiry(payload: ContactPayload): Promise<ContactSubmitResult> {
  try {
    const res = await fetch(`${API_BASE_URL}/api/v1/contact/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Accept: 'application/json',
      },
      body: JSON.stringify({
        name: payload.name,
        email: payload.email,
        subject: payload.subject,
        message: payload.message,
        website: payload.website ?? '',
      }),
    });

    if (res.status === 201 || res.status === 202) {
      const data = (await res.json().catch(() => ({}))) as { id?: number; status?: string };
      return {
        ok: true,
        status: data.status === 'accepted' ? 'accepted' : 'queued',
        id: data.id,
      };
    }

    if (res.status === 429) {
      const retryAfter = res.headers.get('Retry-After');
      const hint = retryAfter ? ` Please wait ~${retryAfter}s or email directly.` : ' Please wait a bit or email directly.';
      return {
        ok: false,
        kind: 'throttled',
        message: `Rate limit reached.${hint}`,
      };
    }

    if (res.status === 400) {
      const body = (await res.json().catch(() => ({}))) as Record<string, string[] | string>;
      const fieldErrors: Partial<Record<'name' | 'email' | 'subject' | 'message', string>> = {};
      for (const field of ['name', 'email', 'subject', 'message'] as const) {
        const val = body[field];
        if (Array.isArray(val) && val.length > 0) fieldErrors[field] = String(val[0]);
        else if (typeof val === 'string' && val) fieldErrors[field] = val;
      }
      const firstErr =
        Object.values(fieldErrors)[0] ||
        (Array.isArray(body.non_field_errors) ? body.non_field_errors[0] : '') ||
        'Please check the form fields and try again.';
      return {
        ok: false,
        kind: 'validation',
        message: firstErr,
        fieldErrors,
      };
    }

    return {
      ok: false,
      kind: 'server',
      message: 'Backend returned an unexpected response. You can send via your email app below.',
    };
  } catch {
    return {
      ok: false,
      kind: 'network',
      message: `Could not reach ${API_BASE_URL} right now. You can open your email app directly below.`,
    };
  }
}
