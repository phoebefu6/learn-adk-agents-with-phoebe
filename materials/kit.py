"""Shared page parts for every session. Session builders import this; never copy it."""
import html
import re
from pathlib import Path

SLUG = "learn-adk-agents-with-phoebe"
URL = f"https://phoebefu6.github.io/{SLUG}"

SOCIAL_IMAGE = f'''<meta property="og:image" content="{URL}/assets/og-cover.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{URL}/assets/og-cover.png">'''


def box(label, code):
    return f'<div class="prompt-box good"><span class="label">{label}</span>{html.escape(code, quote=False)}</div>'


def long_box(label, code):
    return (f'<div class="prompt-box good"><span class="label">{label}</span>'
            f'<span class="long" tabindex="0">{html.escape(code, quote=False)}</span></div>')


def step(text, *boxes):
    return f'<div class="step"><p>{text}</p>{"".join(boxes)}</div>'


def card(mode, title, mins, body, is_open=False):
    name = "Live" if mode == "live" else "Self-study"
    return (f'<details class="card"{" open" if is_open else ""}><summary><span class="mode {mode}">{name}</span>{title}'
            f'<span class="mini">{mins} min</span><span class="caret">▶</span></summary><div class="body">{body}</div></details>')


def kicker(label, title, tag=""):
    return f'<div class="section-kicker"><span class="klabel">{label}</span><h2>{title}</h2>{tag}</div>'


def fig(pid, w, h, label, body, caption):
    return f'''<figure class="zoomable"><svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{label}">
<defs><filter id="{pid}Sk" x="-3%" y="-3%" width="106%" height="106%"><feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="2" seed="7" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="2.4" xChannelSelector="R" yChannelSelector="G"/></filter>
<marker id="{pid}Ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M1 1 L9 5 L1 9" fill="none" stroke="#12292B" stroke-width="1.6" stroke-linecap="round"/></marker></defs>
<style>.{pid}H {{ font: 800 13px Inter, sans-serif; fill: #12292B; }} .{pid}S {{ font: 400 12px Inter, sans-serif; fill: #465C5E; }} .{pid}G {{ font: 700 12px Inter, sans-serif; fill: #08484B; }}</style>
{body}</svg><figcaption>🔍 Click to zoom - {caption}</figcaption></figure>'''


def rect(x, y, w, h, fill="#FFFFFF"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}"/>'


def txt(cls, x, y, s, mid=False):
    return f'<text class="{cls}" x="{x}" y="{y}"{MID if mid else ""}>{s}</text>'


MID = ' text-anchor="middle"'


def quiz(items):
    return "".join(
        f'<div class="quiz-q" data-answer="{ans}"><p class="qtext">{q}</p>'
        + "".join(f'<button class="qopt" type="button">{"ABCD"[i]} · {o}</button>' for i, o in enumerate(opts))
        + f'<p class="qwhy">{why}</p></div>' for ans, q, opts, why in items)


def cheats(items):
    return "".join(f'<div class="cheat-item"><b>{k}</b><span>{v}</span></div>' for k, v in items)


def covered(sources, note):
    rows = "".join(f'<div class="covered-row"><span class="status pill solid">✓</span><span class="name">{n}</span><span class="note"><a href="{u}">Google docs</a>, read 25 December 2026</span></div>' for n, u in sources)
    return rows + f'<div class="covered-row"><span class="status pill light">◐</span><span class="name">Pellworth Parts</span><span class="note">{note}</span></div>'


def write_page(n, file, title, desc, h1, sub, chips, agenda, bench, body):
    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<!-- social:start -->
<meta name="description" content="{desc}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Learn with Phoebe">
<meta property="og:title" content="{title} - learn adk agents with phoebe">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{URL}/courses/{file}">
{SOCIAL_IMAGE}
<!-- social:end -->
<title>Session {n} · {title} - learn adk agents with phoebe</title>
<link rel="stylesheet" href="../assets/style.css?v=1">
</head>
<body>

<div class="toolbar">
  <div class="wrap">
    <span class="crumb"><a href="../index.html">{SLUG}</a> / Session {n} of 6</span>
    <button class="btn" id="toggle-all" type="button">Expand all</button>
    <button class="btn primary" id="zoom-toggle" type="button">Projector zoom: off</button>
  </div>
</div>

<header class="masthead">
  <div class="wrap">
    <div class="eyebrow">Agents in Code with ADK · Session {n} of 6</div>
    <h1>{h1}</h1>
    <p class="sub">{sub}</p>
    <div class="chip-row">
{chips}
    </div>
    <div class="agenda">
{agenda}
    </div>
  </div>
</header>

<main class="wrap">

{body}  <footer class="pagefoot">
    <span>Session {n} of 6 · {SLUG} · by Phoebe Fu &nbsp;·&nbsp; 📚 <a href="https://phoebefu6.github.io/learn-with-phoebe/">Learn with Phoebe ↗</a></span>
    <span><a href="../index.html">← Course home</a></span>
  </footer>

</main>

<script src="../assets/{bench}?v=1"></script>
<script src="../assets/app.js?v=1"></script>
</body>
</html>
'''
    assert not re.search("[\u2013\u2014]", page)
    Path("courses", file).write_text(page)
    print("built", file, len(page))
