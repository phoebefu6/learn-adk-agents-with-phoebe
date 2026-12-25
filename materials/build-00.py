"""Build the course home page. Run from the repo root."""
import json
import re
from pathlib import Path

from kit import SLUG, SOCIAL_IMAGE, URL, fig, rect, txt

DONOR_CSS = Path("materials/home.css").read_text()
LEVELS = {"🟢": ("#34D399", "easy start"), "🟡": ("#FBBF24", "building up"), "🟠": ("#FB923C", "challenging"), "🔴": ("#F87171", "hardest")}
SESSIONS = [
    ("01-your-first-agent-and-what-it-did.html", "🎬", "Your first agent, and what it did", "Build a desk with two tools in ADK, ask it three questions, and read the record of every step it took.", "Agent + record",
     "Your first\nagent", ["Gemini asks, ADK carries", "What stays yours", "Who acts next?"]),
    ("02-what-it-remembers.html", "🧠", "What it remembers", "Restart the desk and see what survives. Then give it a long memory, find a wrong one, and delete it.", "Memory",
     "What it\nremembers", ["Three places", "Forgetting is harder", "Does it still know?"]),
    ("03-draw-the-order-of-work.html", "🗺️", "Draw the order of work", "Draw the steps yourself, pause for a person, cut the power, and carry on without ordering twice.", "Workflows",
     "Order of\nwork", ["You draw the path", "Stop, wait, carry on", "Pull the plug"]),
    ("04-one-agent-or-three.html", "⚖️", "One agent or three?", "Send the same 12 requests to one agent and to a team, then compare right answers, calls and cost.", "Agent teams",
     "One or\nthree?", ["Two shapes, same tools", "Lost and saved", "When a team pays off"]),
    ("05-an-agent-next-door.html", "🚪", "An agent next door", "Run a supplier agent as its own locked service, call it from your desk, and see every word that crosses.", "Agent2Agent",
     "An agent\nnext door", ["The card and the pass", "What did we tell them?", "Guess what they read"]),
    ("06-when-one-agent-fails.html", "🧯", "When one agent fails", "Break the supplier four ways, keep the desk useful each time, then shut the project down.", "Limits + backup",
     "When one\nfails", ["How long is too long?", "Silence is not a no", "Break the team"]),
]


def level(file):
    return LEVELS[re.search(r'chip level">(\S)', Path("courses", file).read_text())[1]]


def session_card(i, s):
    file, icon, title, blurb, tag = s[:5]
    start = '<span class="pill amber">▶ Start here</span>' if i == 1 else ""
    return f'''      <a class="course-card" href="courses/{file}" style="--diff:{level(file)[0]}">
        <span class="cicon">{icon}</span>
        <span class="cnum">Session {i} · {level(file)[1]}</span>
        <h3>{title}</h3>
        <p>{blurb}</p>
        <span class="meta">{start}<span class="pill light">{tag}</span></span>
      </a>'''


g = '<g filter="url(#homeSk)" stroke="#12292B" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">'
g += rect(18, 142, 150, 64) + rect(240, 128, 190, 92, "#F0EFFE") + rect(240, 28, 190, 56, "#E6F5F4") + rect(240, 266, 190, 56, "#E6F5F4")
g += rect(492, 28, 130, 56) + rect(492, 146, 130, 56) + rect(688, 128, 150, 92, "#F0EFFE")
g += "".join(f'<path d="{d}" marker-end="url(#homeAr)"/>' for d in (
    "M172 174 L234 174", "M320 126 L320 90", "M350 88 L350 122", "M335 222 L335 260", "M432 150 L490 90", "M432 174 L486 174", "M432 204 L560 254 L720 254 L750 226"))
g += '<path d="M662 20 L662 236 M662 272 L662 322" stroke-width="4"/></g>'
for x, y, t1, t2 in [(93, 170, "Technician", "needs a part"), (335, 168, "Repair desk", "session 1: with a record"), (335, 52, "Memory", "session 2: what it keeps"),
                     (335, 290, "Order of work", "session 3: a person says yes"), (557, 52, "Stock", "session 4: a team?"), (557, 170, "Manual", "session 4: a team?"),
                     (763, 168, "Supplier", "session 5: next door")]:
    g += txt("homeH", x, y, t1, True) + txt("homeS", x, y + 19, t2, True)
g += txt("homeS", 763, 206, "session 6: breaks", True) + txt("homeS", 560, 276, "one line, with a pass", True)
picture = fig("home", 850, 340, "A technician asks the repair desk, an agent that keeps a record, from session 1. The desk has a memory from session 2 and an order of work with a person's approval from session 3. In session 4 you test whether stock and manual need specialists of their own. In session 5 the desk sends one line, with a pass, through a door to a supplier in another service. In session 6 that supplier breaks.", g, "the finished system, and the session that adds each piece")

data = {"title": "Agents in Code\nwith ADK", "centerColor": "#08484B", "sessions": [
    {"label": s[5], "href": f"courses/{s[0]}", "color": level(s[0])[0],
     "concepts": [{"label": c, "href": f"courses/{s[0]}#part-{n}"} for n, c in enumerate(s[6], 1)]} for s in SESSIONS]}
seen = dict.fromkeys(level(s[0]) for s in SESSIONS)
legend = "".join(f'<span><i style="background:{c}"></i>{n}</span>' for c, n in seen)


def route(name, *ns):
    links = '<span class="parr">→</span>'.join(f'<a class="pstep" href="courses/{SESSIONS[n - 1][0]}">{n}</a>' for n in ns)
    return f'      <div class="path"><b>{name}</b>{links}</div>'


desc = "Six hands-on sessions in your own Google Cloud account. Build agents in Python with ADK, control what they remember, test one agent against a team, and keep working when one breaks."
page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<!-- social:start -->
<meta name="description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Learn with Phoebe">
<meta property="og:title" content="Agents in Code with ADK - learn with phoebe">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{URL}/">
{SOCIAL_IMAGE}
<!-- social:end -->
<title>Agents in Code with ADK with Phoebe</title>
<link rel="stylesheet" href="assets/style.css?v=1">
<style>
{DONOR_CSS}</style>
</head>
<body>

<header class="masthead">
  <div class="wrap">
    <div class="eyebrow">Learn ADK Agents with Phoebe</div>
    <h1>Build agents, then <span class="accent">break them on purpose</span></h1>
    <p class="sub">Six sessions in your own Google Cloud account. You build a repair desk in Python with ADK, Google's Agent Development Kit. You decide what it remembers, when a person must say yes, and what it does when another agent goes quiet. Every lab ends with a script that checks your work.</p>
    <div class="stats-row">
      <div class="stat"><b>6</b><span>sessions</span></div>
      <div class="stat"><b>45</b><span>minutes each, plus waiting</span></div>
      <div class="stat"><b>12</b><span>requests to test a team</span></div>
      <div class="stat"><b>4</b><span>ways to break the supplier</span></div>
    </div>
  </div>
</header>

<main class="wrap">

  <section class="section" id="build">
    <div class="paths">
      <h2>What you build</h2>
      <p class="plede">Pellworth Parts, a constructed example, sells spare parts. Its technicians ask from the site: is this part in stock, how do I fit it, and can I have two? You build the desk that answers, remembers, asks a person before it orders, and calls an outside supplier when the shelf is empty.</p>
    </div>
    {picture}
  </section>

  <section class="section" id="sessions">
    <div class="paths" style="margin-top:0">
      <h2>The six sessions</h2>
      <p class="plede">Take them in order. Each lab starts from the project you left in the one before.</p>
    </div>
    <div class="course-grid">
{chr(10).join(session_card(i, s) for i, s in enumerate(SESSIONS, 1))}
    </div>
    <div class="diff-legend">{legend}</div>
  </section>

  <section class="section" id="before">
    <div class="paths" style="margin-top:0">
      <h2>Before you start</h2>
    </div>
    <div class="callout win"><p><strong>This uses real money, in small amounts.</strong> I expect the six labs together to cost less than 1 US dollar if you run each once. Session 1 sets a spend cap on Gemini, and session 6 ends by shutting the whole project down. A Google AI Pro plan does not pay for these calls: they are billed to your Google Cloud account.</p></div>
    <div class="callout tip"><p><strong>What you need.</strong> A personal Google account, a payment card for Google Cloud billing, and a browser. Everything runs in Cloud Shell, so there is nothing to install. Use a personal account, not your employer's.</p></div>
    <div class="callout tip"><p><strong>What helps.</strong> Read a little Python, and know what a tool call is. You copy the code, so you do not need to write any from memory. If tool calls are new to you, take <a href="https://phoebefu6.github.io/learn-gemini-for-builders-with-phoebe/">Gemini for Builders</a> first. If projects and permissions are new, start with <a href="https://phoebefu6.github.io/learn-google-cloud-engineer-with-phoebe/">Google Cloud Engineer: Hands-On</a>.</p></div>
    <div class="callout tip"><p><strong>Versions change.</strong> The labs install ADK 2.17.1 exactly, so they keep working as written. Prices, model names and measurements are from 25 December 2026, so check them before you build something real.</p></div>
  </section>

  <section class="section" id="paths">
    <div class="paths" style="margin-top:0">
      <h2>Choose your path</h2>
      <p class="plede">The labs build on each other. If you only want to read, start anywhere.</p>
{route("🛠️ Do every lab", 1, 2, 3, 4, 5, 6)}
{route("📖 Read about control", 1, 2, 3)}
{route("📖 Read about teams", 4, 5, 6)}
    </div>
  </section>

  <section class="section mm-section" id="map">
    <h2>The knowledge map 🧠</h2>
    <p class="mm-lede">The whole course at a glance. Hover over a session to see its ideas, and click any box to go there.</p>
    <div class="mm-wrap"><div id="mindmap"></div></div>
  </section>

  <footer class="pagefoot">
    <span>{SLUG} · by Phoebe Fu &nbsp;·&nbsp; 📚 <a href="https://phoebefu6.github.io/learn-with-phoebe/">Learn with Phoebe ↗</a></span>
  </footer>

</main>

<script>
window.MINDMAP_DATA = {json.dumps(data, ensure_ascii=False)};
</script>
<script src="assets/mindmap.js?v=1"></script>
<script src="assets/app.js?v=1"></script>
</body>
</html>
'''
assert not re.search("[\u2013\u2014]", page)
assert all(f'id="part-{n}"' in Path("courses", s[0]).read_text() for s in SESSIONS for n in (1, 2, 3))
Path("index.html").write_text(page)
print("built index.html", len(page))
