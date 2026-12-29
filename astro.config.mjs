// @ts-check
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

// Both come from the environment, so that a custom domain needs no change here.
const site = process.env.SITE_URL ?? 'https://akiidjk.github.io';
const base = process.env.SITE_BASE ?? '/zatrix-web';

export default defineConfig({
  site,
  base,
  // The default would drop the space where a line of text ends before a link.
  compressHTML: true,
  trailingSlash: 'always',
  integrations: [sitemap()],
  build: { inlineStylesheets: 'always' },
});
