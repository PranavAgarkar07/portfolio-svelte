const PROD = import.meta.env.PROD;
const ENV_META = import.meta.env as Record<string, string | undefined>;
const ENV_API_URL = ENV_META.VITE_API_BASE_URL || ENV_META.VITE_API_URL;

export const API_BASE_URL = (
  ENV_API_URL && ENV_API_URL.trim()
    ? ENV_API_URL.trim()
    : PROD
      ? 'https://pranavportfolioapi-gza2e7a3ekb2accv.indiasouthcentral-01.azurewebsites.net'
      : 'http://localhost:8000'
).replace(/\/+$/, '');

export function getResumeUrl(source?: string): string {
  const qs = source ? `?source=${encodeURIComponent(source)}` : '';
  return `${API_BASE_URL}/api/v1/resume/${qs}`;
}

export const SITE = {
  url: PROD
    ? 'https://agarkar.tech'
    : 'http://localhost:5173',
  name: 'Pranav Agarkar',
  title: 'Pranav Agarkar | Fullstack Developer',
  description: 'Fullstack Developer specializing in Django, React, Svelte, and Go. Building fast, modern web apps.',
  author: 'Pranav Agarkar',
  twitter: '@PranavAgarkar18',
  image: PROD
    ? 'https://agarkar.tech/og-image.png'
    : 'http://localhost:5173/og-image.png',
};

export const STATIC_ROUTES = ['', '/blog', '/showcase'];
