"""CSS and JS for published portfolio pages. Kept separate so renderer.py stays readable.
Keep the theme tokens in sync with frontend/src/styles.css (.pf.theme-*)."""

CSS = r"""
:root{
  --bg:#F7F6F2;--ink:#1D1B16;--muted:#6B665B;--line:#DAD6CA;--accent:#7A2E1D;--accent2:#C98B3A;
  --card:#FFFDF8;--glow:rgba(122,46,29,.16);--on-accent:#fff;
  --font:'Newsreader',Georgia,serif;--head:'Newsreader',Georgia,serif;
  --ease:cubic-bezier(.2,.7,.2,1);
}
.theme-midnight{--bg:#0B1020;--ink:#E7ECF5;--muted:#8E9BB3;--line:#222D47;--accent:#6CB6FF;--accent2:#A78BFA;--card:rgba(255,255,255,.045);--glow:rgba(108,182,255,.18);
  --font:'Bricolage Grotesque',system-ui,sans-serif;--head:'Bricolage Grotesque',system-ui,sans-serif}
.theme-studio{--bg:#EFE7FF;--ink:#1E1033;--muted:#5E4F7D;--line:#C9B8EE;--accent:#6D28D9;--accent2:#EC4899;--card:rgba(255,255,255,.6);--glow:rgba(109,40,217,.18);
  --font:'Bricolage Grotesque',system-ui,sans-serif;--head:'Bricolage Grotesque',system-ui,sans-serif}
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:64px}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--font);font-size:18px;line-height:1.65;overflow-x:hidden;-webkit-font-smoothing:antialiased}
h1,h2,h3{font-family:var(--head);line-height:1.1;margin:0}
p{margin:0 0 .75em;max-width:62ch}
a{color:var(--accent);text-underline-offset:3px}
a:focus-visible,button:focus-visible{outline:2px solid var(--accent);outline-offset:3px;border-radius:6px}
.grad{background:linear-gradient(110deg,var(--accent),var(--accent2) 55%,var(--accent));background-size:200% auto;-webkit-background-clip:text;background-clip:text;color:transparent;animation:sheen 6s linear infinite}
@keyframes sheen{to{background-position:200% center}}

/* ---- chrome: progress bar, cursor glow, nav, page dots ---- */
.progress{position:fixed;inset:0 0 auto 0;height:3px;z-index:60;background:linear-gradient(90deg,var(--accent),var(--accent2));transform-origin:0 50%;transform:scaleX(0)}
.cursor-glow{position:fixed;left:0;top:0;width:520px;height:520px;margin:-260px 0 0 -260px;border-radius:50%;background:radial-gradient(circle,var(--glow),transparent 65%);pointer-events:none;z-index:0;opacity:0;transition:opacity .4s}
.has-pointer .cursor-glow{opacity:1}
.nav{position:fixed;top:0;left:0;right:0;z-index:50;display:flex;align-items:center;justify-content:space-between;gap:24px;padding:14px clamp(16px,4vw,44px);
  background:color-mix(in srgb,var(--bg) 72%,transparent);backdrop-filter:blur(14px) saturate(1.4);-webkit-backdrop-filter:blur(14px) saturate(1.4);border-bottom:1px solid transparent;transition:border-color .3s,transform .4s var(--ease)}
.nav.scrolled{border-bottom-color:var(--line)}
.brand{font-family:var(--head);font-weight:700;font-size:1.05rem;color:var(--ink);text-decoration:none;letter-spacing:-.01em;white-space:nowrap}
.brand i{font-style:normal;color:var(--accent)}
.links{display:flex;gap:4px;overflow-x:auto;scrollbar-width:none}
.links::-webkit-scrollbar{display:none}
.links a{position:relative;color:var(--muted);text-decoration:none;font-size:.9rem;padding:6px 12px;border-radius:999px;white-space:nowrap;transition:color .2s,background .2s}
.links a:hover{color:var(--ink)}
.links a.active{color:var(--ink);background:color-mix(in srgb,var(--accent) 14%,transparent)}
.dots{position:fixed;right:clamp(10px,2vw,26px);top:50%;transform:translateY(-50%);z-index:40;display:flex;flex-direction:column;gap:12px}
.dots a{position:relative;width:10px;height:10px;border-radius:50%;border:2px solid var(--muted);opacity:.5;transition:all .3s var(--ease)}
.dots a.active{background:var(--accent);border-color:var(--accent);opacity:1;transform:scale(1.35)}
.dots a span{position:absolute;right:20px;top:50%;transform:translate(6px,-50%);opacity:0;pointer-events:none;white-space:nowrap;font:600 .75rem var(--font);background:var(--ink);color:var(--bg);padding:3px 9px;border-radius:6px;transition:all .2s}
.dots a:hover span{opacity:1;transform:translate(0,-50%)}
@media(max-width:900px){.dots{display:none}}

main{position:relative;z-index:1}

/* ---- pages: every section is its own full-height page ---- */
.page{min-height:100vh;display:flex;flex-direction:column;justify-content:center;padding:112px clamp(20px,6vw,80px) 80px;max-width:var(--page-max,1080px);margin:0 auto;position:relative}
.page-head{display:flex;align-items:baseline;gap:18px;margin-bottom:44px}
.page-head .num{font-family:var(--head);font-weight:700;font-size:clamp(3rem,9vw,6.5rem);line-height:.8;color:transparent;-webkit-text-stroke:1.5px color-mix(in srgb,var(--accent) 55%,transparent);letter-spacing:-.04em}
.page-head h2{font-size:clamp(1.8rem,4.5vw,2.8rem);letter-spacing:-.02em;position:relative}
.page-head h2::after{content:"";position:absolute;left:0;bottom:-10px;height:3px;width:0;background:linear-gradient(90deg,var(--accent),var(--accent2));border-radius:3px;transition:width .9s var(--ease) .3s}
.page.in .page-head h2::after{width:64px}

/* ---- scroll reveal ---- */
.js .reveal{opacity:0;transform:translateY(34px);transition:opacity .8s var(--ease),transform .8s var(--ease);transition-delay:calc(var(--i,0)*90ms)}
.js .reveal.in,.js .in .reveal{opacity:1;transform:none}
.js .reveal-left{transform:translateX(-34px)}

/* ---- hero ---- */
.hero{min-height:100vh;align-items:flex-start;max-width:1080px}
.aurora{position:fixed;inset:0;overflow:hidden;z-index:0;pointer-events:none}
.aurora i{position:absolute;border-radius:50%;filter:blur(90px);opacity:.4;animation:drift 18s ease-in-out infinite alternate}
.aurora i:nth-child(1){width:46vmax;height:46vmax;left:-12vmax;top:-14vmax;background:var(--accent)}
.aurora i:nth-child(2){width:38vmax;height:38vmax;right:-10vmax;top:12vh;background:var(--accent2);animation-duration:23s;animation-delay:-6s}
.aurora i:nth-child(3){width:30vmax;height:30vmax;left:30vw;bottom:-16vmax;background:color-mix(in srgb,var(--accent) 60%,var(--accent2));animation-duration:27s;animation-delay:-11s}
.theme-paper .aurora i{opacity:.22}
.theme-studio .aurora i{opacity:.3}
@keyframes drift{from{transform:translate3d(0,0,0) scale(1)}to{transform:translate3d(8vmax,5vmax,0) scale(1.18)}}
.aurora::after{content:"";position:absolute;inset:0;background-image:linear-gradient(var(--line) 1px,transparent 1px),linear-gradient(90deg,var(--line) 1px,transparent 1px);background-size:64px 64px;opacity:.28;mask-image:radial-gradient(ellipse at 50% 30%,#000 10%,transparent 70%);-webkit-mask-image:radial-gradient(ellipse at 50% 30%,#000 10%,transparent 70%)}
.kicker{display:inline-flex;align-items:center;gap:10px;font:600 .85rem var(--font);letter-spacing:.16em;text-transform:uppercase;color:var(--accent);margin-bottom:22px}
.kicker::before{content:"";width:36px;height:2px;background:var(--accent);transform-origin:0 50%;animation:grow 1s var(--ease) .2s both}
@keyframes grow{from{transform:scaleX(0)}}
.hero h1{font-size:clamp(3rem,10vw,7.4rem);letter-spacing:-.045em;line-height:.98;font-weight:700}
.hero h1 .w{display:inline-block;overflow:hidden;vertical-align:top;padding-bottom:.12em;margin-right:.22em}
.hero h1 .w span{display:inline-block;animation:rise 1s var(--ease) both;animation-delay:calc(.25s + var(--i)*.12s)}
@keyframes rise{from{transform:translateY(105%) rotate(4deg)}}
.headline{font-size:clamp(1.15rem,2.4vw,1.7rem);color:var(--muted);margin:26px 0 8px;max-width:30ch;animation:fade 1s var(--ease) .9s both}
.meta{color:var(--muted);font-size:.95rem;display:flex;align-items:center;gap:8px;animation:fade 1s var(--ease) 1.05s both}
.meta::before{content:"";width:8px;height:8px;border-radius:50%;background:#34d399;box-shadow:0 0 0 0 rgba(52,211,153,.6);animation:ping 2s infinite}
@keyframes ping{70%{box-shadow:0 0 0 10px rgba(52,211,153,0)}100%{box-shadow:0 0 0 0 rgba(52,211,153,0)}}
@keyframes fade{from{opacity:0;transform:translateY(14px)}}
.cta{display:flex;flex-wrap:wrap;gap:12px;margin-top:36px;animation:fade 1s var(--ease) 1.2s both}
.btn{display:inline-flex;align-items:center;gap:8px;padding:13px 24px;border-radius:999px;font:600 .95rem var(--font);text-decoration:none;transition:transform .25s var(--ease),box-shadow .25s,background .25s;will-change:transform}
.btn-solid{background:linear-gradient(120deg,var(--accent),var(--accent2));color:var(--on-accent);box-shadow:0 10px 30px -10px var(--accent)}
.btn-solid:hover{transform:translateY(-3px);box-shadow:0 16px 36px -10px var(--accent)}
.btn-ghost{color:var(--ink);border:1.5px solid var(--line);background:var(--card)}
.btn-ghost:hover{border-color:var(--accent);transform:translateY(-3px)}
.scroll-cue{position:absolute;left:clamp(20px,6vw,80px);bottom:34px;display:flex;align-items:center;gap:12px;font:600 .75rem var(--font);letter-spacing:.18em;text-transform:uppercase;color:var(--muted);text-decoration:none;animation:fade 1s ease 1.6s both}
.scroll-cue b{display:block;width:22px;height:36px;border:2px solid var(--muted);border-radius:12px;position:relative}
.scroll-cue b::after{content:"";position:absolute;left:50%;top:6px;width:4px;height:7px;margin-left:-2px;border-radius:3px;background:var(--accent);animation:wheel 1.6s ease-in-out infinite}
@keyframes wheel{0%{opacity:1;transform:translateY(0)}70%,100%{opacity:0;transform:translateY(12px)}}

/* ---- about ---- */
.about-text{font-size:clamp(1.25rem,2.6vw,1.9rem);line-height:1.5;max-width:34ch;letter-spacing:-.01em}
.about-text::first-letter{color:var(--accent);font-weight:700}

/* ---- experience timeline ---- */
.timeline{position:relative;padding-left:34px;display:grid;gap:34px}
.timeline::before{content:"";position:absolute;left:7px;top:8px;bottom:8px;width:2px;background:linear-gradient(var(--accent),var(--accent2));transform-origin:0 0;transform:scaleY(0);transition:transform 1.4s var(--ease) .2s;border-radius:2px}
.js .in .timeline::before,.js .timeline.in::before{transform:scaleY(1)}
html:not(.js) .timeline::before{transform:none}
.t-item{position:relative;padding:22px 26px;border:1px solid var(--line);border-radius:18px;background:var(--card);transition:transform .35s var(--ease),border-color .3s,box-shadow .35s}
.t-item::before{content:"";position:absolute;left:-34px;top:30px;width:16px;height:16px;border-radius:50%;background:var(--bg);border:3px solid var(--accent);transition:transform .3s var(--ease),background .3s}
.t-item:hover{transform:translateX(8px);border-color:var(--accent);box-shadow:0 18px 40px -22px var(--accent)}
.t-item:hover::before{background:var(--accent);transform:scale(1.25)}
.t-item h3{font-size:1.25rem}
.t-item .at{color:var(--accent)}
.when{color:var(--muted);font-size:.88rem;letter-spacing:.04em;margin:4px 0 10px}
.t-item p{margin:0;color:color-mix(in srgb,var(--ink) 86%,var(--muted))}

/* ---- projects ---- */
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:22px;perspective:1000px}
.card{--mx:50%;--my:50%;position:relative;display:flex;flex-direction:column;padding:28px;border-radius:22px;border:1px solid var(--line);background:var(--card);overflow:hidden;color:inherit;text-decoration:none;
  transform-style:preserve-3d;transition:transform .25s ease-out,border-color .3s,box-shadow .35s}
.card::before{content:"";position:absolute;inset:0;background:radial-gradient(380px circle at var(--mx) var(--my),var(--glow),transparent 60%);opacity:0;transition:opacity .3s;pointer-events:none}
.card:hover{border-color:var(--accent);box-shadow:0 26px 50px -26px var(--accent)}
.card:hover::before{opacity:1}
.card .idx{font:700 .8rem var(--font);letter-spacing:.14em;color:var(--accent);margin-bottom:34px}
.card h3{font-size:1.4rem;margin-bottom:10px;display:flex;justify-content:space-between;gap:12px;align-items:flex-start}
.card h3 .arrow{flex:none;display:grid;place-items:center;width:34px;height:34px;border-radius:50%;border:1.5px solid var(--line);font-size:1rem;transition:all .3s var(--ease)}
.card:hover h3 .arrow{background:var(--accent);border-color:var(--accent);color:var(--on-accent);transform:rotate(45deg)}
.card p{color:var(--muted);font-size:1rem;flex:1}
.tags,.chips{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0;margin:14px 0 0}
.tags li{border:1px solid var(--line);padding:3px 12px;border-radius:999px;font-size:.8rem;color:var(--muted);background:color-mix(in srgb,var(--bg) 60%,transparent)}

/* ---- skills ---- */
.chips{gap:12px;margin:0}
.chips li{padding:10px 20px;border-radius:999px;border:1px solid var(--line);background:var(--card);font-size:1rem;cursor:default;transition:transform .3s var(--ease),background .3s,color .3s,border-color .3s}
.js .chips li{opacity:0;transform:scale(.7) translateY(14px);transition:opacity .5s var(--ease),transform .5s var(--ease),background .3s,color .3s,border-color .3s;transition-delay:calc(var(--i)*45ms),calc(var(--i)*45ms),0s,0s,0s}
.js .in .chips li{opacity:1;transform:none}
.js .in .chips li:hover{transform:translateY(-6px) rotate(-2deg);transition-delay:0s;background:linear-gradient(120deg,var(--accent),var(--accent2));color:var(--on-accent);border-color:transparent}

/* ---- education ---- */
.edu{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:22px}
.edu-card{padding:28px;border-radius:22px;border:1px solid var(--line);background:var(--card);position:relative;overflow:hidden;transition:transform .35s var(--ease),border-color .3s}
.edu-card::after{content:"";position:absolute;right:-30px;top:-30px;width:110px;height:110px;border-radius:50%;background:linear-gradient(120deg,var(--accent),var(--accent2));opacity:.15;transition:transform .5s var(--ease)}
.edu-card:hover{transform:translateY(-6px);border-color:var(--accent)}
.edu-card:hover::after{transform:scale(2.6)}
.edu-card h3{font-size:1.3rem;margin-bottom:6px}
.edu-card .when{margin:0}

/* ---- contact ---- */
.contact{align-items:flex-start}
.big-link{display:inline-block;font:700 clamp(1.6rem,5.6vw,4rem)/1.1 var(--head);letter-spacing:-.03em;color:var(--ink);text-decoration:none;word-break:break-word;background:linear-gradient(var(--accent),var(--accent)) 0 100%/0 3px no-repeat;transition:background-size .5s var(--ease),color .3s;padding-bottom:6px}
.big-link:hover{background-size:100% 3px;color:var(--accent)}
.pills{display:flex;flex-wrap:wrap;gap:12px;margin-top:38px}
.pills a{padding:11px 22px;border-radius:999px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);text-decoration:none;font-weight:600;font-size:.95rem;transition:all .3s var(--ease)}
.pills a:hover{background:var(--accent);border-color:var(--accent);color:var(--on-accent);transform:translateY(-4px)}
.pills a::after{content:" ↗";opacity:.6}
footer{position:relative;z-index:1;text-align:center;color:var(--muted);font-size:.85rem;padding:30px 20px 44px;border-top:1px solid var(--line)}
.to-top{position:fixed;right:22px;bottom:22px;z-index:45;width:46px;height:46px;border-radius:50%;border:1.5px solid var(--line);background:var(--card);backdrop-filter:blur(10px);color:var(--ink);font-size:1.1rem;cursor:pointer;opacity:0;transform:translateY(16px);pointer-events:none;transition:all .35s var(--ease)}
.to-top.show{opacity:1;transform:none;pointer-events:auto}
.to-top:hover{background:var(--accent);color:var(--on-accent);border-color:var(--accent)}

/* ---- flat: solid colours only ---- */
.flat .aurora,.flat .cursor-glow{display:none}
.flat .grad{background:none;-webkit-text-fill-color:currentColor;color:var(--accent);animation:none}
.flat .btn-solid{background:var(--accent);box-shadow:none}
.flat .progress,.flat .page-head h2::after,.flat .timeline::before{background:var(--accent)}
.flat .edu-card::after{background:var(--accent)}
.js .flat .in .chips li:hover{background:var(--accent)}
.flat .nav{background:color-mix(in srgb,var(--bg) 92%,transparent)}
.pat-flowers{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180' viewBox='0 0 180 180'%3E%3Cg fill='%23ec4899' fill-opacity='0.13' stroke='%23ec4899' stroke-opacity='0.2' stroke-width='1'%3E%3Cpath d='M45 25c5 9 5 18 0 25-5-7-5-16 0-25zm0 25c-9-4-16-10-18-18 8 2 14 9 18 18zm0 0c9-4 16-10 18-18-8 2-14 9-18 18zm0 0c-10 2-18 0-23-6 8-2 16 0 23 6zm0 0c10 2 18 0 23-6-8-2-16 0-23 6z'/%3E%3Ccircle cx='45' cy='46' r='3' fill='%23f59e0b' fill-opacity='0.25' stroke='none'/%3E%3Cpath d='M135 110c5 9 5 18 0 25-5-7-5-16 0-25zm0 25c-9-4-16-10-18-18 8 2 14 9 18 18zm0 0c9-4 16-10 18-18-8 2-14 9-18 18zm0 0c-10 2-18 0-23-6 8-2 16 0 23 6zm0 0c10 2 18 0 23-6-8-2-16 0-23 6z'/%3E%3Ccircle cx='135' cy='131' r='3' fill='%23f59e0b' fill-opacity='0.25' stroke='none'/%3E%3C/g%3E%3C/svg%3E");background-size:180px 180px}
.has-bg-img{background-image:linear-gradient(color-mix(in srgb,var(--bg) 76%,transparent),color-mix(in srgb,var(--bg) 76%,transparent)),var(--bg-img);background-size:cover;background-position:center;background-attachment:fixed}
.image-page{display:flex;flex-direction:column;justify-content:center}
.image-page.align-right .img-frame{align-self:flex-end}
.image-page.align-center .img-frame{align-self:center}
.image-page.align-left .img-frame{align-self:flex-start}
.img-frame{margin:0;max-width:min(100%,440px);border-radius:22px;overflow:hidden;border:1px solid var(--line);background:var(--card);box-shadow:0 24px 60px -24px rgba(0,0,0,.35)}
.img-frame img{display:block;width:100%;max-height:70vh;object-fit:cover}
.img-frame figcaption{padding:12px 16px;font-size:.9rem;color:var(--muted)}
.split-grid{display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:center}
.split-copy h2{font-size:clamp(1.8rem,4vw,2.6rem);margin-bottom:16px}
.pinned-photo{position:fixed;top:88px;z-index:25;width:clamp(220px,24vw,320px)}
.pinned-photo.align-right{right:clamp(20px,4vw,56px)}
.pinned-photo.align-left{left:clamp(20px,4vw,56px)}
.pinned-photo .img-frame{max-width:100%}
.pinned-photo .img-frame img{max-height:58vh}
@media(min-width:960px){
  .has-pinned-right main,.has-pinned-right footer{padding-right:clamp(260px,28vw,380px)}
  .has-pinned-left main,.has-pinned-left footer{padding-left:clamp(260px,28vw,380px)}
}
@media(max-width:959px){
  .split-grid{grid-template-columns:1fr}
  .pinned-photo{position:static;width:min(100%,380px);margin:90px auto 0}
}
.custom-page.align-center{text-align:center;align-items:center}
.custom-page.align-right{text-align:right;align-items:flex-end}

@media(max-width:700px){
  .page{min-height:auto;padding:96px 20px 56px}.hero{min-height:100vh}
  .links a{padding:6px 10px;font-size:.82rem}.brand{display:none}.nav{justify-content:center}
  .scroll-cue{display:none}
}
@media(prefers-reduced-motion:reduce){
  html{scroll-behavior:auto}
  *,*::before,*::after{animation-duration:.001ms!important;animation-iteration-count:1!important;transition-duration:.001ms!important;transition-delay:0s!important}
  .js .reveal,.js .chips li{opacity:1;transform:none}
  .aurora i{animation:none}
}
"""

JS = r"""
(function(){
  var d=document,root=d.documentElement,reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $=function(s,c){return Array.prototype.slice.call((c||d).querySelectorAll(s))};

  // reveal on scroll
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.18,rootMargin:'0px 0px -6% 0px'});
  $('.reveal,.page').forEach(function(el){io.observe(el)});

  // progress bar, nav shadow, back-to-top
  var bar=d.querySelector('.progress'),nav=d.querySelector('.nav'),top=d.querySelector('.to-top'),ticking=false;
  function onScroll(){
    var h=root.scrollHeight-innerHeight,y=scrollY;
    bar.style.transform='scaleX('+(h>0?y/h:0)+')';
    nav.classList.toggle('scrolled',y>10);
    top.classList.toggle('show',y>innerHeight*.8);
    ticking=false;
  }
  addEventListener('scroll',function(){if(!ticking){ticking=true;requestAnimationFrame(onScroll)}},{passive:true});
  onScroll();
  top.addEventListener('click',function(){scrollTo({top:0,behavior:reduce?'auto':'smooth'})});

  // which page is on screen: highlights nav links + side dots
  var pages=$('[data-page]'),links=$('.links a,.dots a');
  var po=new IntersectionObserver(function(es){es.forEach(function(e){
    if(e.isIntersecting){links.forEach(function(a){a.classList.toggle('active',a.getAttribute('href')==='#'+e.target.id)})}
  })},{rootMargin:'-45% 0px -50% 0px'});
  pages.forEach(function(p){po.observe(p)});

  d.addEventListener('click',function(e){
    var a=e.target.closest&&e.target.closest('a[href^="#"]');
    if(!a)return;
    var t=d.getElementById(a.getAttribute('href').slice(1));
    if(!t)return;
    e.preventDefault();
    t.scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'});
  });

  if(reduce)return;

  // cursor glow + card spotlight / 3D tilt (mouse only)
  var glow=d.querySelector('.cursor-glow');
  addEventListener('pointermove',function(e){
    if(e.pointerType!=='mouse')return;
    root.classList.add('has-pointer');
    glow.style.transform='translate3d('+e.clientX+'px,'+e.clientY+'px,0)';
  },{passive:true});
  $('.card').forEach(function(c){
    c.addEventListener('pointermove',function(e){
      if(e.pointerType!=='mouse')return;
      var r=c.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;
      c.style.setProperty('--mx',x+'px');c.style.setProperty('--my',y+'px');
      c.style.transform='rotateX('+((y/r.height-.5)*-8)+'deg) rotateY('+((x/r.width-.5)*8)+'deg) translateZ(0)';
    });
    c.addEventListener('pointerleave',function(){c.style.transform=''});
  });

  // magnetic buttons
  $('.btn,.pills a').forEach(function(b){
    b.addEventListener('pointermove',function(e){
      if(e.pointerType!=='mouse')return;
      var r=b.getBoundingClientRect();
      b.style.translate=((e.clientX-r.left-r.width/2)*.18)+'px '+((e.clientY-r.top-r.height/2)*.28)+'px';
    });
    b.addEventListener('pointerleave',function(){b.style.translate=''});
  });
})();
"""
