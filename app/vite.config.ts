import { defineConfig, type Plugin } from 'vite';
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

// GOAL-5 A5: site basics written into dist/ at build time. 404.html (Cloudflare serves it for any missing path:
// wrangler.jsonc not_found_handling "404-page") in the transfer-slip look, linking home; robots.txt allowing all; and,
// when SITE_URL is set, sitemap.xml with the home, timeline and about addresses (the app's own deep links). Its links
// are absolute (SITE_URL, else the site root), because the page is served at whatever path was asked for.
function siteBasics(): Plugin {
  return {
    name: 'site-basics',
    apply: 'build',
    closeBundle() {
      const u = siteUrl(), home = u || '/';
      const font = (stem: string) => { const f = readdirSync('dist/assets').find(x => x.startsWith(stem + '-') && x.endsWith('.woff2')); return f ? `${home}assets/${f}` : ''; };
      const lg = font('league-gothic-400-latin'), nc = font('news-cycle-400-latin'), nb = font('news-cycle-700-latin');
      const face = (fam: string, w: number, src: string) => src ? `@font-face{font-family:"${fam}";font-weight:${w};font-display:swap;src:url("${src}") format("woff2")}` : '';
      writeFileSync('dist/404.html', `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Page not found · ${esc(TITLE)}</title>
<meta name="robots" content="noindex">
<meta name="theme-color" content="#f1c3ae">
<link rel="icon" href="${home}favicon.svg" type="image/svg+xml">
<style>
${face('League Gothic', 400, lg)}${face('News Cycle', 400, nc)}${face('News Cycle', 700, nb)}
:root{--stock:#f1c3ae;--stock-hi:#f7dccd;--ink:#231f1c;--ink-2:#5b3a30;--red:#9e1c24;--hole:#3a2e29;--gothic:"League Gothic","Arial Narrow",sans-serif;--news:"News Cycle","Helvetica Neue",Arial,sans-serif}
*{box-sizing:border-box}
html,body{margin:0;min-height:100%;background:var(--stock);color:var(--ink);font:16px/1.45 var(--news)}
a{color:var(--ink);text-underline-offset:2px}a:hover{text-decoration-thickness:2px}
:focus-visible{outline:3px solid var(--red);outline-offset:2px}
header{display:flex;align-items:center;gap:8px 24px;flex-wrap:wrap;padding:10px 20px 8px;min-height:84px;border-bottom:3px solid var(--ink)}
.name{font:400 30px/1 var(--gothic);letter-spacing:.02em;text-transform:uppercase;margin:0}
.name small{display:block;font:700 12px/1.3 var(--news);letter-spacing:.08em;color:var(--ink-2);margin-top:3px;text-transform:none}
.serial{margin-left:auto;font:400 54px/.9 var(--gothic);color:var(--red)}
.serial span{font-size:.62em;vertical-align:.32em}
main{max-width:640px;padding:28px 20px 40px}
h1{font:400 34px/1 var(--gothic);letter-spacing:.02em;text-transform:uppercase;margin:0 0 12px}
ul{list-style:none;padding:0;margin:20px 0 0;border-top:2px solid var(--ink)}
li{border-bottom:1px solid rgba(35,31,28,.28);padding:10px 0;font:400 22px/1.1 var(--gothic);letter-spacing:.04em;text-transform:uppercase}
li a{display:inline-block;min-height:28px}
.holes{display:flex;gap:28px;padding:0 20px;margin-top:8px}
.holes i{width:22px;height:22px;border:2px solid var(--ink);border-radius:50%;background:var(--hole)}
</style>
</head>
<body>
<header role="banner"><p class="name">Colorado Springs passenger rail atlas<small>Streetcars, steam, cog and incline · 1871–1971</small></p><div class="serial" aria-hidden="true"><span>Nº </span>404</div></header>
<main>
<h1>Page not found</h1>
<p>No page of the atlas is at this address. It may have been mistyped, or the link may be from an older version of the site.</p>
<ul>
<li><a href="${home}">Back to the atlas map</a></li>
<li><a href="${home}#view=timeline">The timeline of every event</a></li>
<li><a href="${home}#about">About the atlas</a></li>
</ul>
</main>
<div class="holes" aria-hidden="true"><i></i><i></i><i></i></div>
</body>
</html>
`);
      writeFileSync('dist/robots.txt', `User-agent: *\nAllow: /\n${u ? `\nSitemap: ${u}sitemap.xml\n` : ''}`);
      if (u) {
        // no lastmod: the file stays the same for the same commit (scripts/check_live.sh compares hashes)
        const loc = (x: string) => `  <url><loc>${esc(x)}</loc></url>`;
        writeFileSync('dist/sitemap.xml', ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
          loc(u), loc(u + '#view=timeline'), loc(u + '#about'), '</urlset>', ''].join('\n'));
      } else {
        this.warn('SITE_URL is not set: no sitemap.xml and no canonical link (docs/HOW-TO-RUN.md, section 5)');
      }
    },
  };
}

// base './' so the built site works from any folder or artifact URL; everything is bundled (no CDN).
export default defineConfig({
  base: './',
  define: { __SITE_URL__: JSON.stringify(siteUrl()), __CORRECTIONS_URL__: JSON.stringify(correctionsUrl()) },
  plugins: [react(), {
    name: 'preview-tags',
    transformIndexHtml(html: string) {
      const u = siteUrl();
      // GOAL-5 A5: the canonical link needs the public address; without SITE_URL it is left out (a relative canonical
      // would point every copy of the site at itself)
      html = html.replace(/<!--canonical-->\n?/, u ? `<link rel="canonical" href="${esc(u)}">\n` : '');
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
  }, siteBasics()],
  build: { outDir: 'dist', chunkSizeWarningLimit: 1500, assetsInlineLimit: 0 },
});
