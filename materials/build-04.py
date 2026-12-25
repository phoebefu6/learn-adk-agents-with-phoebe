"""Build session 4 so the page and the lab files can never disagree. Run from the repo root."""
from pathlib import Path

from kit import box, card, cheats, covered, fig, kicker, long_box, quiz, rect, step, txt, write_page


def save_as(name, source):
    code = Path(source).read_text().rstrip("\n")
    assert "END_OF_FILE" not in code
    return f"cat > ~/pellworth-desk/{name} <<'END_OF_FILE'\n{code}\nEND_OF_FILE"


def pen(pid):
    return f'<g filter="url(#{pid}Sk)" stroke="#12292B" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">'


a = pen("g4a") + rect(60, 80, 210, 58, "#F0EFFE") + rect(400, 80, 380, 58, "#F0EFFE")
for x in (30, 125, 220):
    a += rect(x, 226, 80, 46) + f'<path d="M{165 + (x - 125) * .5:.0f} 141 L{x + 40} 219" marker-end="url(#g4aAr)"/>'
for x in (400, 535, 670):
    a += rect(x, 180, 110, 46, "#F0EFFE") + rect(x + 15, 262, 80, 40) + f'<path d="M{x + 55} 141 L{x + 55} 173" marker-end="url(#g4aAr)"/><path d="M{x + 55} 229 L{x + 55} 255" marker-end="url(#g4aAr)"/>'
a += '<path d="M345 60 L345 310" stroke-dasharray="4 8"/></g>'
a += txt("g4aH", 30, 34, "ONE QUESTION ABOUT STOCK AND BOLTS") + txt("g4aH", 165, 106, "One agent", True) + txt("g4aS", 165, 126, "asks, then answers", True)
a += txt("g4aH", 590, 106, "Coordinator", True) + txt("g4aS", 590, 126, "asks, then answers", True)
for x, t in ((70, "stock"), (165, "manual"), (260, "supplier")):
    a += txt("g4aS", x, 254, t, True)
for x, t in ((455, "stock"), (590, "manual"), (725, "supplier")):
    a += txt("g4aH", x, 208, t, True) + txt("g4aS", x, 287, "its tool", True)
a += txt("g4aG", 165, 334, "2 model calls", True) + txt("g4aG", 590, 334, "6 model calls: the supplier is not needed", True)
fig_a = fig("g4a", 850, 354, "One question about stock and bolts, answered two ways. One agent with three tools makes 2 model calls: it asks, then answers. A team has a coordinator and three specialists for stock, manual and supplier, each with its own tool. The coordinator makes 2 calls, and the stock and manual specialists make 2 each, so 6 in all.", a, "every purple box is a model, and each one is paid for")

b = pen("g4b") + rect(30, 66, 230, 122) + rect(320, 66, 210, 122, "#F0EFFE") + rect(600, 66, 220, 122, "#E6F5F4")
b += '<path d="M264 127 L313 127" marker-end="url(#g4bAr)"/><path d="M534 127 L593 127" marker-end="url(#g4bAr)"/></g>'
b += txt("g4bH", 30, 34, "WHAT THE SPECIALIST NEVER SEES")
b += txt("g4bH", 145, 94, "Technician", True) + txt("g4bS", 145, 120, "My tool stops at 20 Nm.", True) + txt("g4bS", 145, 142, "Is it strong enough", True) + txt("g4bS", 145, 164, "for a PW-400?", True)
b += txt("g4bH", 425, 94, "Coordinator", True) + txt("g4bS", 425, 120, "writes a new note", True) + txt("g4bS", 425, 142, "in its own words", True)
b += txt("g4bH", 710, 94, "Manual specialist", True) + txt("g4bS", 710, 120, "How tight are the", True) + txt("g4bS", 710, 142, "bolts of a PW-400?", True)
b += txt("g4bG", 425, 222, "The 20 Nm stays here. Fine this time, if the coordinator uses it itself.", True)
fig_b = fig("g4b", 850, 244, "The technician says: my tool stops at 20 Nm, is it strong enough for a PW-400? The coordinator writes a new note in its own words. The manual specialist sees only that note: how tight are the bolts of a PW-400? The 20 Nm stays with the coordinator, which is fine if the coordinator uses it itself.", b, "a specialist knows only what the note says")

PY = "~/pellworth-desk/.venv/bin/python ~/pellworth-desk"
ENV = "source ~/pellworth-desk/env.sh"
LAB = "labs/04-one-or-three"
steps = "".join([
    step('<strong>Open the terminal again.</strong> Go to <a href="https://shell.cloud.google.com">shell.cloud.google.com</a> with your personal account and load your settings.',
         box("Load your settings", f"{ENV} && gcloud auth list")),
    step("<strong>Save both designs.</strong> They use the same model, the same three tools and the same rules. Only the shape is different. The second file holds the 12 requests with their right answers, written before anything ran.",
         long_box("One agent, and a team of three", save_as("desk/team.py", f"{LAB}/desk/team.py")),
         long_box("The comparison", save_as("compare.py", f"{LAB}/compare.py"))),
    step("<strong>Guess, then run it.</strong> Write down three numbers first: how many right answers for each, and how many times more the team will cost. Then start. It takes a few minutes, and if it is cut off, the same box goes on where it stopped.",
         box("12 requests, both ways", f"{ENV}\n{PY}/compare.py")),
    step("<strong>Read the notes, not only the score.</strong> See what the coordinator passed on for request 9, where the technician mentions a tool that stops at 20 Nm. If an answer was marked wrong, read it too: the marker only looks for words and numbers, and it can be mistaken.",
         box("Who was told what?", f"{PY}/compare.py --notes 9")),
    step("<strong>Break one tool.</strong> The manual tool now has a bug that nobody caught. Both designs get the same two-part question. Which one still gives the technician something useful?",
         box("Crash the manual tool", f"{PY}/compare.py --break-manual")),
    step("<strong>Prove it.</strong> This check only reads your results. You want <code>6 of 6 ready</code>. It does not care who won.",
         long_box("The check", save_as("check4.py", f"{LAB}/check.py")),
         box("Check everything", "python3 ~/pellworth-desk/check4.py")),
])

questions = [
    (3, "1 · The team gets 11 of 12 right, and the single agent 10 of 12. The team costs three times as much. What do you know?",
     ["The team is better, so choose it", "The single agent is better, because it is cheaper", "Teams are always more accurate", "Not enough: one answer more in 12 can be luck"],
     "Run it again and the score may turn around. Look at which requests failed and why, and test more of that kind before you pay three times as much."),
    (1, "2 · A technician writes: it is for the Tuas site, on a ship. The manual specialist answers without knowing about the ship. Why?",
     ["Its instructions told it to ignore ships", "It saw only the coordinator's note, and the note left the ship out", "Specialists read the message too late", "The model forgot"],
     "A single_turn specialist starts with an empty page and one note. If a detail matters, the coordinator has to pass it on, so say so in its instructions."),
    (2, "3 · Which of these is the best reason to split one agent into a team?",
     ["More agents think better", "It looks more like a real company", "Each part has a long rule book, and most requests need only one of them", "Every request needs all the tools"],
     "One agent carries every rule book on every call. A team sends each request only to the one it needs. When every request needs everything, a team mostly adds calls."),
]

K = "https://adk.dev"
sources = [
    ("Agent teams and their three modes", f"{K}/workflows/collaboration/"),
    ("Agents with sub-agents", f"{K}/agents/multi-agents/"),
    ("Plugins, used here to count every call", f"{K}/plugins/"),
    ("Prices", "https://cloud.google.com/gemini-enterprise-agent-platform/pricing"),
]
cheat = [("Start with one", "Split it only when you can name the reason."),
         ("Good reasons", "Long separate rule books, different owners or access, or failures you want to keep apart."),
         ("single_turn", "One note in, one answer out. Several can run at once."),
         ("task", "May ask the person a question, then comes back by itself."),
         ("The note", "Tell the coordinator: they cannot see the message, pass on every detail."),
         ("Compare fairly", "Same model, tools and rules. Write the answers down first. Run it more than once.")]
DESC = "Session 4 of 6. Send the same 12 requests to one ADK agent and to a team of three, then compare right answers, model calls, time and cost."

body = f'''  <section class="section" id="intro">
    {kicker("Part 0", "Where we start")}
    <p class="lede"><strong>Pellworth Parts</strong>, our constructed example, now has a desk that checks stock, remembers people and waits for approval. Two new sources arrive: the service manuals, and an outside supplier.</p>
    <p>One group at Pellworth wants a team: a stock specialist, a manual specialist and a supplier specialist, with a coordinator on top. Another says one agent with three tools is enough. The meeting has lasted an hour, and nobody has brought a number.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout win"><p><strong>★ What you walk out with tonight.</strong> Both designs, tested on the same 12 requests, with a table of right answers, calls, time and cost that you can show in that meeting.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers teams and their cost", "Two shapes, same tools", '<span class="tag concept">5 min live</span>')}
    <p class="lede">A specialist is another agent, with its own instructions and its own tools. To the coordinator it looks like a tool: send a note, get an answer.</p>
    {fig_a}
    {card("live", "Why the team needs more calls", 3, "<p>Every agent makes at least two calls: one to ask for its tool, one to put the result into words. The coordinator does the same around them. So for one question with two parts, one agent makes 2 calls and the team makes 6.</p><p>The specialists do work at the same time, so the wait does not grow as fast as the bill.</p>", True)}
    {card("self", "Three ways to work together", 3, "<p><strong>single_turn</strong> takes one note, gives one answer and never talks to the technician. The lab uses this one.</p><p><strong>task</strong> may ask the technician a question first, and comes back to the coordinator when it is done.</p><p><strong>chat</strong> takes over the conversation until it hands it back. This is the default, so choose the mode on purpose.</p>")}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers handing work over", "What gets lost, what gets saved", '<span class="tag concept">6 min live</span>')}
    <p class="lede">A handover is a place where a detail can disappear. It is also a wall that can stop a failure from spreading.</p>
    {fig_b}
    {card("live", "The note is all they get", 3, "<p>A specialist does not see the technician's message, or what the other specialists found. It sees the coordinator's note. If the note leaves something out, the answer can be correct and still not fit the question.</p><p>So the coordinator's instructions say it plainly: your specialists cannot see the message, give each one every detail it needs.</p>", True)}
    {card("live", "One crash, two results", 2, "<p>In session 1, a tool that crashed took the whole answer with it. In a team, the crash ends only that specialist. ADK tells the coordinator that it failed, and the coordinator can still answer with the rest. You will see both in the lab.</p>")}
    {card("self", "Good and bad reasons to split", 3, "<p><strong>Good:</strong> each part has a long rule book of its own. Different people own the parts. One part needs access that the others must not have. Or you want to keep failures apart.</p><p><strong>Weak:</strong> it looks tidy, or more agents sound smarter. If one agent picks the wrong tool, first try a clearer description of that tool. It is cheaper than a new agent.</p>")}
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers the cost", "When does a team pay off?", '<span class="tag concept">4 min live</span>')}
    <p class="lede">A team makes more calls, but each call can be smaller. Find the point where that wins.</p>
    <div class="cost" id="teamcost"></div>
    <div class="callout tip"><p><strong>Try this next.</strong> Start with one source and 100 tokens of notes. Then raise the notes step by step until the answer changes. Now let the request need all three sources.</p></div>
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "12 requests, two designs", '<span class="tag demo">★ 22 min · everyone builds</span>')}
    <p class="lede">Copy one box at a time in Cloud Shell. This is the largest lab so far: probably 80 to 100 model calls. I expect less than 25 US cents, and the table shows what yours came to.</p>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If something fails.</strong> If Google says no with code 429, too many people are using the model at this moment: wait a minute and run the same box again. If an answer is marked wrong but reads right to you, trust your reading and write down why. To start over, delete <code>~/pellworth-desk/compare.jsonl</code>. Remove your email and project ID before you share anything except the check.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Before session 5", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Run it once more.</strong> Did any answer change from right to wrong, or the other way? Then your first score was partly luck.
      {box("A second round", f"{ENV}{chr(10)}{PY}/compare.py --again")}</li>
      <li><strong>Write the recommendation.</strong> Three sentences for the people in that meeting: which design, the numbers behind it, and what would change your mind.</li>
      <li><strong>Look at your own work.</strong> Name one agent or process you would split, and which of the good reasons applies.</li>
      <li><strong>Leave it running.</strong> Keep the project for session 5, when the supplier moves out and becomes a service of its own.</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 4 gets stamped in your passport.</p>
    {quiz(questions)}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{covered(sources, "Constructed example; the company, its manuals, its supplier and the meeting are invented")}</div>
    <p>The call counts, what a specialist sees and what happens after a crash were measured by running ADK 2.17.1 on 25 December 2026. Helps with section 3 of the Professional Agentic Architect exam, on systems with more than one agent.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 4 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheats(cheat)}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">Next session</span>
    <p>Your specialists live in the same program. The real supplier is another company with its own systems. In session 5 it becomes a separate, private service, and the two agents talk across the gap.</p>
  </div>

'''

write_page(4, "04-one-agent-or-three.html", "One agent or three?", DESC,
           'One agent or <span class="accent">three?</span>',
           "Send the same 12 requests to one agent and to a team. Compare right answers, calls, time and cost, then decide with numbers.",
           '''      <span class="chip level">🟡 Practitioner</span>
      <span class="chip audience">Builders who finished session 3</span>
      <span class="chip audience">Needs the project from session 1</span>
      <span class="chip time">45 min</span>''',
           '''      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · Shapes, notes and cost</span>
      <span class="a3" style="flex:5">18-40 · Build-along: the comparison</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>''',
           "team-cost.js", body)
