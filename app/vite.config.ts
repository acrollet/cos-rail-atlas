import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { readFileSync, existsSync } from 'node:fs';

// GOAL-4 D7: link preview tags. SITE_URL (environment, else app/site.json site_url) makes og:url and og:image absolute;
// without it they are relative (docs/HOW-TO-RUN.md: set it before a public launch).
export const TITLE = 'Colorado Springs Passenger Rail Atlas, 1871–1971';
export const DESC = 'An interactive time map of streetcars, steam railroads, the cog railway and the inclines of Colorado Springs, Colorado City and Manitou: every line traced to its sources.';
function siteUrl(): string {
  let u = process.env.SITE_URL ?? '';
  if (!u && existsSync('site.json')) u = ((j: Record<string, string>) => j.SITE_URL ?? j.site_url ?? '')(JSON.parse(readFileSync('site.json', 'utf8')));
  u = u.trim();
  return u ? (u.endsWith('/') ? u : u + '/') : '';
}
const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');

// base './' so the built site works from any folder or artifact URL; everything is bundled (no CDN).
export default defineConfig({
  base: './',
  plugins: [react(), {
    name: 'preview-tags',
    transformIndexHtml(html: string) {
      const u = siteUrl();
      return html.replace(/%ATLAS_TITLE%/g, esc(TITLE)).replace(/%ATLAS_DESC%/g, esc(DESC))
        .replace('content="%SITE_URL%"', `content="${esc(u || './')}"`).replace(/%SITE_URL%/g, esc(u));
    },
  }],
  build: { outDir: 'dist', chunkSizeWarningLimit: 1500, assetsInlineLimit: 0 },
});
