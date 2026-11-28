"""Page JSON -> a single static HTML file (animated, one full-height "page" per section)."""
import html
import json
import re
from typing import Any

from ..config import config
from .renderer_assets import CSS, JS


def esc(v: Any) -> str:
    return html.escape(str(v if v is not None else ""), quote=True)


def safe_url(u: str) -> str:
    return u if re.match(r"^(https?://|mailto:)", u or "", re.I) else "#"


def safe_img_url(u: str) -> str:
    if re.match(r"^(https?://|data:image/(?:png|jpeg|jpg|webp|gif);base64,)", u or "", re.I):
        return u
    return "#"


def link(url: str, label: str, track: str, cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return (
        f'<a{c} href="{esc(safe_url(url))}" data-track="{esc(track)}" '
        f'target="_blank" rel="noopener noreferrer">{esc(label)}</a>'
    )


NAV_LABEL = {
    "hero": "Home",
    "about": "About",
    "experience": "Experience",
    "projects": "Projects",
    "skills": "Skills",
    "education": "Education",
    "contact": "Contact",
    "image": "Photo",
    "custom": "Note",
}


def _head(num: int, title: str) -> str:
    return (
        f'<div class="page-head reveal"><span class="num" aria-hidden="true">{num:02d}</span>'
        f"<h2>{esc(title)}</h2></div>"
    )


def _hero(d: dict, sid: str, targets: dict[str, str]) -> str:
    words = (d.get("name") or "").split()
    name_html = "".join(f'<span class="w"><span style="--i:{i}">{esc(w)}</span></span>' for i, w in enumerate(words))
    cta = []
    raw_target = (d.get("ctaTarget") or "").strip()
    if raw_target:
        key = raw_target.lstrip("#").lower()
        href = f"#{targets[key]}" if key in targets else (safe_url(raw_target) if re.match(r"^https?://", raw_target, re.I) else f"#{esc(key)}")
    else:
        first = next((targets[k] for k in ("projects", "experience", "about") if k in targets), None)
        href = f"#{first}" if first else ""
    if href:
        label = esc(d.get("ctaLabel")) if d.get("ctaLabel") else "See my work &rarr;"
        cta.append(f'<a class="btn btn-solid" href="{href}">{label}</a>')
    if "contact" in targets:
        cta.append(f'<a class="btn btn-ghost" href="#{targets["contact"]}">Get in touch</a>')
    nxt = next(iter(targets.values()), None)
    return (
        f'<header id="{sid}" class="page hero" data-page>'
        '<p class="kicker">Hello, I&rsquo;m</p>'
        f'<h1 class="grad-name">{name_html}</h1>'
        + (f'<p class="headline">{esc(d.get("headline"))}</p>' if d.get("headline") else "")
        + (f'<p class="meta">{esc(d.get("location"))}</p>' if d.get("location") else "")
        + (f'<div class="cta">{"".join(cta)}</div>' if cta else "")
        + (f'<a class="scroll-cue" href="#{nxt}" aria-label="Scroll down"><b></b>Scroll</a>' if nxt else "")
        + "</header>"
    )


def _about(d: dict, sid: str, num: int) -> str:
    return (
        f'<section id="{sid}" class="page" data-page>{_head(num, "About")}'
        f'<p class="about-text reveal" style="--i:1">{esc(d.get("text"))}</p></section>'
    )


def _experience(d: dict, sid: str, num: int) -> str:
    items = "".join(
        f'<article class="t-item reveal" style="--i:{i}"><h3>{esc(it.get("role"))}'
        + (f' <span class="at">@ {esc(it.get("company"))}</span>' if it.get("company") else "")
        + f'</h3><div class="when">{esc(it.get("period"))}</div><p>{esc(it.get("summary"))}</p></article>'
        for i, it in enumerate(d.get("items") or [])
    )
    return f'<section id="{sid}" class="page" data-page>{_head(num, "Experience")}<div class="timeline">{items}</div></section>'


def _projects(d: dict, sid: str, num: int) -> str:
    cards = []
    for i, it in enumerate(d.get("items") or []):
        tags = "".join(f"<li>{esc(t)}</li>" for t in it.get("tags") or [])
        inner = (
            f'<div class="idx">{i + 1:02d}</div>'
            f'<h3><span>{esc(it.get("title"))}</span>' + ('<span class="arrow">&rarr;</span>' if it.get("url") else "") + "</h3>"
            f'<p>{esc(it.get("description"))}</p>' + (f'<ul class="tags">{tags}</ul>' if tags else "")
        )
        attrs = f'class="card reveal" style="--i:{i}"'
        if it.get("url"):
            cards.append(
                f'<a {attrs} href="{esc(safe_url(it["url"]))}" data-track="{esc("project:" + str(it.get("title", "")))}" '
                f'target="_blank" rel="noopener noreferrer">{inner}</a>'
            )
        else:
            cards.append(f"<div {attrs}>{inner}</div>")
    return f'<section id="{sid}" class="page" data-page>{_head(num, "Projects")}<div class="grid">{"".join(cards)}</div></section>'


def _skills(d: dict, sid: str, num: int) -> str:
    chips = "".join(f'<li style="--i:{i}">{esc(s)}</li>' for i, s in enumerate(d.get("items") or []))
    return f'<section id="{sid}" class="page" data-page>{_head(num, "Skills")}<ul class="chips">{chips}</ul></section>'


def _education(d: dict, sid: str, num: int) -> str:
    cards = "".join(
        f'<article class="edu-card reveal" style="--i:{i}"><h3>{esc(it.get("school"))}</h3>'
        f'<div class="when">{esc(it.get("degree"))}' + (f' &middot; {esc(it.get("period"))}' if it.get("period") else "") + "</div></article>"
        for i, it in enumerate(d.get("items") or [])
    )
    return f'<section id="{sid}" class="page" data-page>{_head(num, "Education")}<div class="edu">{cards}</div></section>'


def _contact(d: dict, sid: str, num: int) -> str:
    email = d.get("email")
    pills = "".join(
        link(l.get("url", ""), l.get("label") or l.get("url", ""), f"link:{l.get('label') or l.get('url', '')}")
        for l in d.get("links") or []
    )
    return (
        f'<section id="{sid}" class="page contact" data-page>{_head(num, "Contact")}'
        '<p class="reveal" style="--i:1;color:var(--muted)">Have an idea or an opening? Let&rsquo;s talk.</p>'
        + (f'<div class="reveal" style="--i:2">{link("mailto:" + email, email, "email", "big-link")}</div>' if email else "")
        + (f'<div class="pills reveal" style="--i:3">{pills}</div>' if pills else "")
        + "</section>"
    )


def _image(d: dict, sid: str, num: int) -> str:
    url = safe_img_url(d.get("url") or "")
    if url == "#":
        return ""
    align = d.get("align") if d.get("align") in ("left", "center", "right") else "right"
    alt = esc(d.get("alt") or "Portfolio image")
    cap = d.get("caption") or ""
    title = d.get("title") or ""
    text = d.get("text") or ""
    fig = (
        f'<figure class="img-frame reveal" style="--i:0">'
        f'<img src="{esc(url)}" alt="{alt}" loading="lazy">'
        + (f'<figcaption>{esc(cap)}</figcaption>' if cap else "")
        + "</figure>"
    )
    if title or text:
        copy = (
            '<div class="split-copy reveal" style="--i:0">'
            + (f"<h2>{esc(title)}</h2>" if title else "")
            + (f'<p class="about-text">{esc(text)}</p>' if text else "")
            + "</div>"
        )
        inner = f"{fig}{copy}" if align == "left" else f"{copy}{fig}"
        return f'<section id="{sid}" class="page image-page split-layout align-{align}" data-page><div class="split-grid">{inner}</div></section>'
    return f'<section id="{sid}" class="page image-page align-{align}" data-page>{fig}</section>'


def _custom(d: dict, sid: str, num: int) -> str:
    align = d.get("align") if d.get("align") in ("left", "center", "right") else "left"
    title = d.get("title") or "Note"
    text = d.get("text") or ""
    return (
        f'<section id="{sid}" class="page custom-page align-{align}" data-page>{_head(num, title)}'
        f'<p class="about-text reveal" style="--i:1">{esc(text)}</p></section>'
    )


RENDERERS = {
    "about": _about,
    "experience": _experience,
    "projects": _projects,
    "skills": _skills,
    "education": _education,
    "contact": _contact,
    "image": _image,
    "custom": _custom,
}


def style_vars(style: dict | None) -> str:
    if not style:
        return ""
    v: dict[str, str] = {}
    bg, ink, acc = style.get("background"), style.get("text"), style.get("accent")
    if bg:
        v["--bg"] = bg
    if ink:
        v["--ink"] = ink
    if acc:
        v["--accent"] = acc
        v["--accent2"] = acc
        v["--on-accent"] = style.get("accentInk") or "#fff"
        v["--glow"] = f"color-mix(in srgb,{acc} 22%,transparent)"
    if bg and ink:
        v["--muted"] = f"color-mix(in srgb,{ink} 68%,{bg})"
        v["--line"] = f"color-mix(in srgb,{ink} 20%,{bg})"
        v["--card"] = f"color-mix(in srgb,{ink} 7%,{bg})"
    if style.get("backgroundImage"):
        v["--bg-img"] = f"url('{style['backgroundImage']}')"
    font_map = {
        "serif": "'Newsreader',Georgia,serif",
        "sans": "'Bricolage Grotesque',system-ui,sans-serif",
        "mono": "ui-monospace,'Cascadia Code','Source Code Pro',monospace",
    }
    if style.get("font") in font_map:
        v["--font"] = font_map[style["font"]]
        v["--head"] = font_map[style["font"]]
    if style.get("layout") == "compact":
        v["--page-max"] = "820px"
    elif style.get("layout") == "wide":
        v["--page-max"] = "1280px"
    return ";".join(f"{k}:{val}" for k, val in v.items())


def render_portfolio_html(page: dict[str, Any], slug: str | None) -> str:   # slug=None -> preview, no analytics
    blocks = page["blocks"]
    hero = next((b for b in blocks if b["type"] == "hero"), None)
    name = (hero or {}).get("data", {}).get("name") or "Portfolio"
    description = (hero or {}).get("data", {}).get("headline") or f"{name}'s portfolio"
    endpoint = f"{config.public_base_url}/api/analytics/event"

    pinned_blocks = [b for b in blocks if b["type"] == "image" and (b.get("data") or {}).get("pinned")]
    flow_blocks = [b for b in blocks if b not in pinned_blocks]

    # Give every block a unique anchor id; the hero is always "home".
    seen: dict[str, int] = {}
    entries: list[tuple[dict, str]] = []
    for b in flow_blocks:
        t = "home" if b["type"] == "hero" else b["type"]
        seen[t] = seen.get(t, 0) + 1
        entries.append((b, t if seen[t] == 1 else f"{t}-{seen[t]}"))

    targets = {b["type"]: sid for b, sid in entries if b["type"] != "hero"}
    nav_links = "".join(f'<a href="#{sid}">{NAV_LABEL[b["type"]]}</a>' for b, sid in entries)
    dots = "".join(f'<a href="#{sid}" aria-label="{NAV_LABEL[b["type"]]}"><span>{NAV_LABEL[b["type"]]}</span></a>' for b, sid in entries)

    body, num = [], 0
    for b, sid in entries:
        if b["type"] == "hero":
            body.append(_hero(b["data"], sid, targets))
        else:
            num += 1
            body.append(RENDERERS[b["type"]](b["data"], sid, num))

    pinned_html = ""
    pinned_cls = ""
    if pinned_blocks:
        pd = pinned_blocks[0].get("data") or {}
        purl = safe_img_url(pd.get("url") or "")
        if purl != "#":
            palign = "left" if pd.get("align") == "left" else "right"
            pinned_cls = f" has-pinned-{palign}"
            palt = esc(pd.get("alt") or "Portrait")
            pcap = pd.get("caption") or ""
            pinned_html = (
                f'<aside class="pinned-photo align-{palign}" aria-label="Pinned photo">'
                f'<figure class="img-frame"><img src="{esc(purl)}" alt="{palt}">'
                + (f"<figcaption>{esc(pcap)}</figcaption>" if pcap else "")
                + "</figure></aside>"
            )

    style = page.get("style")
    body_cls = (
        f"theme-{esc(page['theme'])}"
        + (" flat" if style and style.get("flat") else "")
        + (" pat-flowers" if style and style.get("pattern") == "flowers" else "")
        + (" has-bg-img" if style and style.get("backgroundImage") else "")
        + pinned_cls
    )
    body_style = esc(style_vars(style))
    analytics_js = "" if slug is None else (
        "(function(){var url=%s,slug=%s;"
        "function send(t,g){var b=JSON.stringify({slug:slug,type:t,target:g||'',referrer:document.referrer||''});"
        "if(navigator.sendBeacon){navigator.sendBeacon(url,new Blob([b],{type:'application/json'}))}"
        "else{fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:b,keepalive:true})}}"
        "send('view');"
        "document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[data-track]');"
        "if(a)send('click',a.getAttribute('data-track'))});})();"
    ) % (json.dumps(endpoint).replace("</", "<\\/"), json.dumps(slug))

    short = esc(name.split()[0]) if name.split() else "Portfolio"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(name)}</title>
<meta name="description" content="{esc(description)}">
<meta property="og:title" content="{esc(name)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="website">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,600;12..96,700&family=Newsreader:opsz,wght@6..72,400;6..72,600;6..72,700&display=swap" rel="stylesheet">
<script>document.documentElement.className+=' js'</script>
<style>{CSS}</style>
</head>
<body class="{body_cls}" style="{body_style}">
<div class="progress" aria-hidden="true"></div>
<div class="cursor-glow" aria-hidden="true"></div>
<div class="aurora" aria-hidden="true"><i></i><i></i><i></i></div>
<nav class="nav" aria-label="Pages">
  <a class="brand" href="#home">{short}<i>.</i></a>
  <div class="links">{nav_links}</div>
</nav>
<aside class="dots" aria-hidden="true">{dots}</aside>
{pinned_html}
<main>
{chr(10).join(body)}
</main>
<footer>Built with Portfolio Builder</footer>
<button class="to-top" type="button" aria-label="Back to top">&uarr;</button>
{f'<script>{analytics_js}</script>' if analytics_js else ''}
<script>{JS}</script>
</body>
</html>"""
