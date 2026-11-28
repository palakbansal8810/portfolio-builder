import { config } from '../config.js';
import type { Block, Page } from '../types/page.js';

const esc = (v: unknown) =>
  String(v ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');

const safeUrl = (u: string) => (/^(https?:\/\/|mailto:)/i.test(u) ? u : '#');
const link = (url: string, label: string, track: string) =>
  `<a href="${esc(safeUrl(url))}" data-track="${esc(track)}" target="_blank" rel="noopener noreferrer">${esc(label)}</a>`;

// Keep these theme tokens in sync with frontend/src/styles.css
const CSS = `
:root{--bg:#F7F6F2;--ink:#1D1B16;--muted:#6B665B;--line:#DAD6CA;--accent:#7A2E1D;--font:'Newsreader',Georgia,serif;--head:'Newsreader',Georgia,serif}
.theme-midnight{--bg:#0E1420;--ink:#E7ECF5;--muted:#8E9BB3;--line:#243049;--accent:#6CB6FF;--font:'Bricolage Grotesque',system-ui,sans-serif;--head:'Bricolage Grotesque',system-ui,sans-serif}
.theme-studio{--bg:#EFE7FF;--ink:#1E1033;--muted:#5E4F7D;--line:#C9B8EE;--accent:#6D28D9;--font:'Bricolage Grotesque',system-ui,sans-serif;--head:'Bricolage Grotesque',system-ui,sans-serif}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--font);font-size:18px;line-height:1.6}
main{max-width:760px;margin:0 auto;padding:72px 24px 96px}
section{padding:40px 0;border-top:1px solid var(--line)}
header+section{border-top:0}
h1,h2,h3{font-family:var(--head);line-height:1.15;margin:0}
h1{font-size:clamp(2.4rem,7vw,3.8rem);letter-spacing:-0.02em}
h2{font-size:1.5rem;margin-bottom:20px}
h3{font-size:1.1rem}
p{margin:0 0 .75em;max-width:62ch}
a{color:var(--accent)}
.headline{font-size:1.35rem;color:var(--muted);margin-top:12px}
.meta{color:var(--muted);font-size:.95rem}
.item{margin-bottom:24px}
.item .when{color:var(--muted);font-size:.9rem}
.tags,.chips{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0;margin:10px 0 0}
.tags li,.chips li{border:1px solid var(--line);padding:2px 10px;border-radius:999px;font-size:.85rem}
footer{color:var(--muted);font-size:.85rem;padding-top:32px;border-top:1px solid var(--line)}
@media (prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}
a:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
`;

function renderBlock(b: Block): string {
  const d = b.data;
  switch (b.type) {
    case 'hero':
      return `<header><h1>${esc(d.name)}</h1>${d.headline ? `<p class="headline">${esc(d.headline)}</p>` : ''}${d.location ? `<p class="meta">${esc(d.location)}</p>` : ''}</header>`;
    case 'about':
      return `<section><h2>About</h2><p>${esc(d.text)}</p></section>`;
    case 'experience':
      return `<section><h2>Experience</h2>${(d.items ?? [])
        .map((i: any) => `<div class="item"><h3>${esc(i.role)}${i.company ? ` at ${esc(i.company)}` : ''}</h3><div class="when">${esc(i.period)}</div><p>${esc(i.summary)}</p></div>`)
        .join('')}</section>`;
    case 'projects':
      return `<section><h2>Projects</h2>${(d.items ?? [])
        .map(
          (i: any) =>
            `<div class="item"><h3>${i.url ? link(i.url, i.title, `project:${i.title}`) : esc(i.title)}</h3><p>${esc(i.description)}</p>${
              i.tags?.length ? `<ul class="tags">${i.tags.map((t: string) => `<li>${esc(t)}</li>`).join('')}</ul>` : ''
            }</div>`,
        )
        .join('')}</section>`;
    case 'skills':
      return `<section><h2>Skills</h2><ul class="chips">${(d.items ?? []).map((s: string) => `<li>${esc(s)}</li>`).join('')}</ul></section>`;
    case 'education':
      return `<section><h2>Education</h2>${(d.items ?? [])
        .map((i: any) => `<div class="item"><h3>${esc(i.school)}</h3><div class="when">${esc(i.degree)}${i.period ? ` · ${esc(i.period)}` : ''}</div></div>`)
        .join('')}</section>`;
    case 'contact':
      return `<section><h2>Contact</h2>${d.email ? `<p>${link(`mailto:${d.email}`, d.email, 'email')}</p>` : ''}${(d.links ?? [])
        .map((l: any) => `<p>${link(l.url, l.label || l.url, `link:${l.label || l.url}`)}</p>`)
        .join('')}</section>`;
  }
}

export function renderPortfolioHtml(page: Page, slug: string): string {
  const hero = page.blocks.find((b) => b.type === 'hero');
  const name = hero?.data.name || 'Portfolio';
  const description = hero?.data.headline || `${name}'s portfolio`;
  const endpoint = `${config.publicBaseUrl}/api/analytics/event`;

  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${esc(name)}</title>
<meta name="description" content="${esc(description)}">
<meta property="og:title" content="${esc(name)}">
<meta property="og:description" content="${esc(description)}">
<meta property="og:type" content="website">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,700&family=Newsreader:opsz,wght@6..72,400;6..72,600&display=swap" rel="stylesheet">
<style>${CSS}</style>
</head>
<body class="theme-${esc(page.theme)}">
<main>
${page.blocks.map(renderBlock).join('\n')}
<footer>Built with Portfolio Builder</footer>
</main>
<script>
(function(){
  var url=${JSON.stringify(endpoint)},slug=${JSON.stringify(slug)};
  function send(type,target){
    var body=JSON.stringify({slug:slug,type:type,target:target||'',referrer:document.referrer||''});
    if(navigator.sendBeacon){navigator.sendBeacon(url,new Blob([body],{type:'application/json'}));}
    else{fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:body,keepalive:true});}
  }
  send('view');
  document.addEventListener('click',function(e){
    var a=e.target.closest&&e.target.closest('a[data-track]');
    if(a)send('click',a.getAttribute('data-track'));
  });
})();
</script>
</body>
</html>`;
}
