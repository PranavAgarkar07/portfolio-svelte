export interface ImageRenditionVariant {
  url: string;
  width: number;
  height: number;
}

export interface ImageRenditionSummary {
  id: number;
  title: string;
  url: string;
  width: number;
  height: number;
  alt: string;
  webp?: ImageRenditionVariant;
  thumb?: ImageRenditionVariant;
}

export interface StreamFieldBlock {
  id?: string;
  type: 'prose' | 'markdown' | 'code' | 'image' | 'metric' | 'link' | 'callout' | 'evidence' | string;
  value: unknown;
}

export interface ProjectImage {
  src: string;
  fullSrc?: string;
  thumbSrc?: string;
  alt: string;
  caption?: string;
}

export interface ProjectLink {
  label: string;
  url: string;
  icon: string;
}

export interface PortfolioProject {
  id?: number;
  slug?: string;
  name: string;
  description: string;
  tags: string[];
  isLive: boolean;
  featured?: boolean;
  seriesTag?: string;
  githubStars?: number;
  images?: ProjectImage[];
  links: ProjectLink[];
  details?: StreamFieldBlock[];
}

export interface ProjectTelemetry {
  project_id: number;
  project_slug: string;
  project_title: string;
  repo_url: string;
  live_url: string;
  is_live: boolean;
  github_stars_seed: number;
  github_stars: number | null;
  latest_commit_sha: string;
  latest_commit_message: string;
  latest_commit_at: string | null;
  latest_commit_url: string;
  demo_status_code: number | null;
  demo_latency_ms: number | null;
  demo_checked_at: string | null;
  extra: {
    forks_count?: number;
    open_issues_count?: number;
    default_branch?: string;
    [key: string]: unknown;
  };
  updated_at: string;
}

export interface ContactPayload {
  name: string;
  email: string;
  subject: string;
  message: string;
  website?: string;
}

export interface Certificate {
  id: number;
  slug?: string;
  title: string;
  issuer: string;
  date: string;
  /** Source folder, e.g. "01_Internships" (mirrors the documents directory). */
  category: string;
  /** Human-readable category name. */
  category_label: string;
  /** Folder-order rank (01 → 1) used for the default showcase sorting. */
  category_rank: number;
  /** Document type: "pdf" opens in a new tab; "image" opens in the lightbox. */
  kind: "pdf" | "image";
  /** Static path or Neon Object Storage URL of the actual document. */
  file_url: string;
  /** Small evidence line, e.g. "AICTE ID 2335036 · 6 weeks". */
  note: string;
  credential_url: string;
  /** Display thumbnail URL. */
  image_url: string;
  tags: string[];
  is_verified: boolean;
  display_order: number;
  created_at: string;
  /** Shared bundle/track id. Empty string when the certificate is standalone. */
  bundle_id: string;
  /** Human-readable bundle label shown on the collapsed "View more" tile. */
  bundle_label: string;
  /** True for the one certificate that represents the collapsed bundle. */
  bundle_master: boolean;
  details?: StreamFieldBlock[];
}

export interface Badge {
  id: number;
  name: string;
  image_url: string;
  credential_url: string;
  rarity: "common" | "uncommon" | "rare";
  category: string;
  important: boolean;
  display_order: number;
  created_at: string;
}

export interface SkillItem {
  name: string;
  icon: string;
  level: string;
  projects?: string[];
  certificates?: string[];
}

export interface User {
  id: string;
  email: string;
  name: string;
  avatar_url: string;
  role: 'user' | 'author' | 'admin';
  created_at: string;
}

export interface BlogImage {
  url: string;
  alt?: string;
  caption?: string;
}

export interface BlogPost {
  id: string;
  slug: string;
  title: string;
  content_md: string;
  body_blocks?: StreamFieldBlock[];
  excerpt: string;
  cover_image: string;
  images?: BlogImage[];
  tags: string[];
  published: boolean;
  published_at?: string;
  author_id?: string;
  author_name?: string;
  created_at: string;
  updated_at: string;
}

export interface ProjectReview {
  id?: number;
  user_id: string;
  user_name: string;
  avatar_url?: string;
  project_name: string;
  rating: number;
  comment?: string;
  created_at: string;
}

export interface BlogComment {
  id: string;
  post_id: string;
  parent_id?: string;
  user_id: string;
  user_name: string;
  avatar_url: string;
  content: string;
  created_at: string;
  updated_at: string;
  replies?: BlogComment[] | null;
}

export interface MarqueeItem {
  type: string;
  user_name: string;
  avatar_url?: string;
  project_name: string;
  rating: number;
  comment?: string;
  created_at: string;
}
