const PROD = import.meta.env.PROD;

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
