import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { readFileSync, existsSync, mkdirSync, copyFileSync, readdirSync, writeFileSync } from 'node:fs';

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
// "Report a correction" links (src/correction.tsx): CORRECTIONS_URL, read the same way (environment, else app/site.json)
function correctionsUrl(): string {
  let u = process.env.CORRECTIONS_URL ?? '';
  if (!u && existsSync('site.json')) u = ((j: Record<string, string>) => j.CORRECTIONS_URL ?? j.corrections_url ?? '')(JSON.parse(readFileSync('site.json', 'utf8')));
  return u.trim();
}
const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');

// base './' so the built site works from any folder or artifact URL; everything is bundled (no CDN).
export default defineConfig({
  base: './',
  define: { __SITE_URL__: JSON.stringify(siteUrl()), __CORRECTIONS_URL__: JSON.stringify(correctionsUrl()) },
  plugins: [react(), {
    name: 'preview-tags',
    transformIndexHtml(html: string) {
      const u = siteUrl();
      return html.replace(/%ATLAS_TITLE%/g, esc(TITLE)).replace(/%ATLAS_DESC%/g, esc(DESC))
        .replace('content="%SITE_URL%"', `content="${esc(u || './')}"`).replace(/%SITE_URL%/g, esc(u));
    },
  }, {
    // third visual review (B34): the simpler map (atlas-leaflet.html) loads Leaflet from the site itself, copied here from
    // node_modules at build time, so the built site loads nothing from another host
    name: 'leaflet-local',
    apply: 'build',
    closeBundle() {
      const src = 'node_modules/leaflet/dist', dst = 'dist/vendor/leaflet';
      if (!existsSync(src)) throw new Error('leaflet is missing from node_modules (npm ci): the simpler map needs it');
      mkdirSync(dst + '/images', { recursive: true });
      for (const f of ['leaflet.js', 'leaflet.css']) copyFileSync(`${src}/${f}`, `${dst}/${f}`);
      copyFileSync('node_modules/leaflet/LICENSE', `${dst}/LICENSE`);   // BSD-2-Clause: the notice travels with the copy
      // the licences of what the site ships (About: "Licences"; served-media rights audit 2026-12-14): each library's own
      // text beside the fonts' OFL texts (public/licenses), and all of them in one THIRD-PARTY-NOTICES.txt
      mkdirSync('dist/licenses', { recursive: true });
      const libs: [string, string, string, string][] = [
        ['React', 'react/LICENSE', 'React-LICENSE.txt', 'MIT'], ['React DOM', 'react-dom/LICENSE', 'React-DOM-LICENSE.txt', 'MIT'],
        ['three.js', 'three/LICENSE', 'three.js-LICENSE.txt', 'MIT'], ['MapLibre GL JS', 'maplibre-gl/LICENSE.txt', 'MapLibre-GL-LICENSE.txt', 'BSD-3-Clause'],
        ['Leaflet', 'leaflet/LICENSE', 'Leaflet-LICENSE.txt', 'BSD-2-Clause']];
      const parts: string[] = ['Third-party notices for the Colorado Springs Passenger Rail Atlas.',
        "The project's own code is MIT-licensed (LICENSE in the repository). The software and fonts below are bundled with or served by",
        'this site and keep their own licences; the full texts follow.', ''];
      for (const [name, from, to, kind] of libs) {
        if (!existsSync('node_modules/' + from)) throw new Error(`licence text missing: node_modules/${from} (npm ci)`);
        copyFileSync('node_modules/' + from, 'dist/licenses/' + to);
        parts.push('='.repeat(72), `${name} (${kind}), from node_modules/${from}`, '='.repeat(72), readFileSync('node_modules/' + from, 'utf8').trim(), '');
      }
      for (const [name, f] of [['League Gothic', 'OFL-League-Gothic.txt'], ['News Cycle', 'OFL-News-Cycle.txt']])
        parts.push('='.repeat(72), `${name} font (SIL Open Font License 1.1)`, '='.repeat(72), readFileSync('public/licenses/' + f, 'utf8').trim(), '');
      writeFileSync('dist/licenses/THIRD-PARTY-NOTICES.txt', parts.join('\n'));
      for (const f of readdirSync(src + '/images')) copyFileSync(`${src}/images/${f}`, `${dst}/images/${f}`);
    },
  }],
  build: { outDir: 'dist', chunkSizeWarningLimit: 1500, assetsInlineLimit: 0 },
});
