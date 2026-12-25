"""Build session 6 so the page and the lab files can never disagree. Run from the repo root."""
from pathlib import Path

from kit import box, card, cheats, covered, fig, kicker, long_box, quiz, rect, step, txt, write_page


def save_as(name, source):
    code = Path(source).read_text().rstrip("\n")
    assert "END_OF_FILE" not in code
    return f"cat > ~/pellworth-desk/{name} <<'END_OF_FILE'\n{code}\nEND_OF_FILE"


def pen(pid):
    return f'<g filter="url(#{pid}Sk)" stroke="#12292B" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">'


a = pen("g6a")
for y, w, c in ((84, 360, "#F0EFFE"), (164, 450, "#F0EFFE"), (244, 150, "#E6F5F4")):
    a += rect(270, y, w, 40, c)
for x, w in ((342, 6), (420, 12), (504, 24), (600, 48)):
    a += f'<path d="M{x} 164 L{x} 204 M{x + w} 164 L{x + w} 204"/>'
a += '<path d="M342 244 L342 284 M348 244 L348 284"/></g>'
a += txt("g6aH", 30, 34, "THE SUPPLIER NEVER ANSWERS. HOW LONG DO YOU WAIT?")
for y, t, u, x, r in ((84, "One try", "limit 60 seconds", 645, "60 s, then an error"), (164, "Five tries", "limit 12 seconds", 735, "75 s, error"), (244, "Two tries", "limit 12 s, and a backup", 435, "25 s, then a useful answer")):
    a += txt("g6aH", 30, y + 17, t) + txt("g6aS", 30, y + 37, u) + txt("g6aG", x, y + 26, r)
fig_a = fig("g6a", 850, 310, "Three ways to wait for a supplier that never answers. One try with a limit of 60 seconds: 60 seconds, then an error. Five tries with a limit of 12 seconds and growing pauses: 75 seconds, then an error. Two tries with a limit of 12 seconds and a backup answer: 25 seconds, then a useful answer.", a, "more tries can mean a longer wait for the same error")

b = pen("g6b") + rect(30, 66, 150, 200) + rect(420, 66, 150, 200, "#F0EFFE") + rect(660, 66, 160, 86, "#E6F5F4") + rect(660, 180, 160, 86)
b += '<path d="M184 98 L412 98" marker-end="url(#g6bAr)"/><path d="M416 156 L320 156" stroke-dasharray="6 7"/><path d="M184 236 L412 236" marker-end="url(#g6bAr)"/>'
b += '<path d="M574 140 L652 112" marker-end="url(#g6bAr)"/><path d="M574 192 L652 220" marker-end="url(#g6bAr)"/></g>'
b += txt("g6bH", 30, 34, "THE ORDER ARRIVES, THE REPLY DOES NOT") + txt("g6bH", 105, 152, "Your desk", True) + txt("g6bS", 105, 178, "heard nothing,", True) + txt("g6bS", 105, 198, "so it tries again", True)
b += txt("g6bS", 298, 86, "try 1: 2 of PW-300", True) + txt("g6bS", 260, 161, "reply lost", True) + txt("g6bS", 298, 224, "try 2: 2 of PW-300", True)
b += txt("g6bH", 495, 162, "Supplier", True) + txt("g6bS", 495, 186, "writes in its book", True)
b += txt("g6bH", 740, 102, "Same number", True) + txt("g6bS", 740, 128, "1 order", True) + txt("g6bH", 740, 216, "No number", True) + txt("g6bS", 740, 242, "2 orders", True)
fig_b = fig("g6b", 850, 290, "The desk sends try 1 for 2 of PW-300. The order arrives but the reply is lost. The desk heard nothing, so it sends try 2. If both tries carry the same order number, the supplier still has 1 order. Without a number it now has 2 orders.", b, "silence does not mean that nothing happened")

PY = "~/pellworth-desk/.venv/bin/python ~/pellworth-desk"
ENV = "source ~/pellworth-desk/env.sh"
LAB = "labs/06-when-it-fails"
steps = "".join([
    step('<strong>Open the terminal again.</strong> Go to <a href="https://shell.cloud.google.com">shell.cloud.google.com</a> with your personal account. Then replace the supplier with version 2, which takes orders and can be broken on purpose. The build takes 3 to 6 minutes, so save the files of step 2 in a second terminal tab meanwhile.',
         long_box("The supplier, version 2", save_as("supplier/server.py", f"{LAB}/supplier/server.py") + f"\n{ENV}\nbash ~/pellworth-desk/open-shop.sh")),
    step("<strong>Write the steady desk.</strong> A time limit, two tries, a check on the answer, and a backup. The second file breaks the supplier and asks the questions.",
         long_box("The steady desk", save_as("desk/steady.py", f"{LAB}/desk/steady.py")),
         long_box("The trouble maker", save_as("trouble.py", f"{LAB}/trouble.py"))),
    step("<strong>First, a healthy day.</strong> The desk asks the supplier and remembers its good answer. That becomes the backup. Each change of the supplier takes about half a minute.",
         box("Healthy", f"{ENV}\n{PY}/trouble.py set none && {PY}/trouble.py ask")),
    step("<strong>Break it three ways.</strong> Before each box, guess two things: how long will the technician wait, and what will they be told?",
         box("Break 1: it fails at once", f"{ENV}\n{PY}/trouble.py set down && {PY}/trouble.py ask"),
         box("Break 2: it is far too slow", f"{ENV}\n{PY}/trouble.py set slow && {PY}/trouble.py ask"),
         box("Break 3: it answers nonsense", f"{ENV}\n{PY}/trouble.py set wrong && {PY}/trouble.py ask")),
    step("<strong>Break 4: the lost reply.</strong> A person has approved one order for 2 pieces. Send it with an order number, then do the same job without one. Wait a minute for the logs, and look in the supplier's book.",
         box("One job, twice", f"{ENV}\n{PY}/trouble.py set lost && {PY}/trouble.py order && {PY}/trouble.py order --no-number"),
         box("How many orders exist?", f"{ENV}\n{PY}/trouble.py book")),
    step("<strong>Prove it.</strong> You want <code>6 of 6 ready</code>. The check also writes <code>what-held.md</code>, one table with every break, the seconds and what the technician was told. Copy that table somewhere safe before you go on. It is your evidence.",
         long_box("The check", save_as("check6.py", f"{LAB}/check.py")),
         box("Check everything", f"{ENV}\n{PY}/check6.py")),
    step("<strong>Shut the project down.</strong> The script removes the budget alert, disconnects billing and deletes the project. It asks you to type <code>delete</code> first. You want <code>3 of 3 closed</code>. Then open <a href='https://console.cloud.google.com/billing/budgets'>Budgets and alerts</a> and delete <code>pellworth-desk-cap</code>, the spend cap you made by hand in session 1.",
         long_box("The shutdown", save_as("close.py", f"{LAB}/close.py")),
         box("Shut down", "python3 ~/pellworth-desk/close.py")),
])

questions = [
    (1, "1 · Your desk sends an order and hears nothing for 12 seconds. What do you know?",
     ["The order failed, so send a new one", "Nothing yet: it may be in the supplier's book or not", "The supplier is down", "The time limit cancelled the order"],
     "Your time limit ends your waiting, not the supplier's work. Try again only with the same order number, so a second copy can be recognised."),
    (3, "2 · A supplier never answers. You change from two tries to five, with the same time limit. What changes most?",
     ["The answer gets better", "The cost goes down", "The supplier recovers sooner", "The technician waits much longer for the same result"],
     "Retries help with short hiccups. When something is really down, more tries only add waiting. Decide how long a person can wait, then fit the tries inside that."),
    (0, "3 · The supplier says 3 days. The truth is 9. Your check accepts 1 to 60 days. What is the honest conclusion?",
     ["The check cannot catch a believable mistake, so important dates need a second source or a person", "The check is broken", "The model should have noticed", "A longer time limit would have helped"],
     "Code catches what is impossible, not what is merely untrue. For a decision that costs money, compare with another source or let a person confirm."),
]

K = "https://adk.dev"
sources = [
    ("Time limits and retries for workflow steps", f"{K}/graphs/retry/"),
    ("Calling an agent that runs elsewhere", f"{K}/a2a/quickstart-consuming/"),
    ("Retries that are safe to repeat", "https://docs.cloud.google.com/storage/docs/retry-strategy"),
    ("Shutting down a project", "https://docs.cloud.google.com/resource-manager/docs/creating-managing-projects"),
]
cheat = [("Time limit", "Start from what a person can wait, not from what the service needs."),
         ("Tries", "Two is often enough. Pauses count as waiting too."),
         ("Backup answer", "Last known value, its date, and the words: not confirmed."),
         ("Order number", "One job, one number, on every try."),
         ("Silence", "Means not known. It does not mean no."),
         ("Check in code", "Stops the impossible. Not the believable mistake.")]
DESC = "Session 6 of 6. Break your supplier agent four ways. Add time limits, retries, a backup answer and order numbers, then shut the project down."

body = f"""  <section class="section" id="intro">
    {kicker("Part 0", "Where we start")}
    <p class="lede">At <strong>Pellworth Parts</strong>, our constructed example, the desk and the supplier's agent have worked together for a week. Then one Tuesday the supplier's service goes quiet.</p>
    <p>Technicians stare at a waiting screen for a minute and get an error. One of them sends the same order again, just to be sure. On Thursday, four sensors arrive instead of two.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout win"><p><strong>★ What you walk out with tonight.</strong> A desk that answers in time while its supplier is broken, never orders twice, and a one-page record that proves it.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers time limits and retries", "How long is too long?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">A service that fails quickly is easy. The one that never answers takes your technician's time with it.</p>
    {fig_a}
    {card("live", "Trying again has a price", 3, "<p>A second try helps with a short hiccup. When something is really down, every extra try adds its time limit and a pause. If you switch on retries in ADK without settings, you get five tries with growing pauses, and then the whole workflow stops with an error.</p><p>So begin with the person: how long can they wait? Then fit the limit and the tries inside that.</p>", True)}
    {card("live", "A backup answer is still an answer", 2, "<p>The desk keeps the supplier's last good answer with its date. When the supplier is not reached, the technician hears: last time it was 9 days, not confirmed today. That is enough to plan the morning.</p><p>Say the date, and say that it is not confirmed. Without those words, a backup becomes a lie.</p>")}
    {card("self", "A limit needs the right kind of function", 2, "<p>In ADK you can put a time limit on a workflow step. We measured a limit of 1 second on a step that takes 3. Written as an <code>async</code> step that waits properly, it stopped at 1 second. Written as an ordinary function, it ran the full 3 seconds, and only then was reported as too late.</p>")}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers orders and wrong answers", "Silence is not a no", '<span class="tag concept">6 min live</span>')}
    <p class="lede">For a question, trying again is harmless. For an order, it can cost money.</p>
    {fig_b}
    {card("live", "One job, one number", 3, "<p>Your code makes the order number once, before the first try, and every try carries it. The supplier looks in its book: if the number is already there, it confirms the old order and writes nothing new.</p><p>This needs both sides. Before you connect to a real partner, ask them: what happens if we send the same order twice?</p>", True)}
    {card("live", "When both tries stay silent", 2, "<p>Then the honest status is: not known. The desk does not say failed, and it does not say ordered. It gives the order number and tells a person to ask the supplier about it.</p>")}
    {card("self", "The mistake you cannot catch", 2, "<p>The desk refuses 0 days or 300 days, because no real delivery looks like that. But if the supplier says 3 when the truth is 9, the check sees nothing strange.</p><p>Code can stop the impossible. For the believable mistake you need a second source, or a person who knows this supplier.</p>")}
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers choosing your settings", "Break the team", '<span class="tag concept">4 min live</span>')}
    <p class="lede">It starts with the settings from that Tuesday: one try, 60 seconds, no backup. Improve them.</p>
    <div class="cost" id="breakteam"></div>
    <div class="callout tip"><p><strong>Try this next.</strong> Find settings that keep the wait under 30 seconds for every kind of failure. Then choose the lost reply, and switch the order number on and off. One failure in the list beats every setting. Which one?</p></div>
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "Four breaks and a shutdown", '<span class="tag demo">★ 22 min · everyone builds</span>')}
    <p class="lede">Copy one box at a time in Cloud Shell. I expect less than 10 US cents for the model calls.</p>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If something fails.</strong> If the healthy desk uses its backup, the supplier was still waking up: ask once more. If an order count looks too low, wait a minute, because logs arrive late. If Google says no with code 429, wait a minute and run the same box again. Remove your email and project ID before you share anything except the table.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Make it yours", '<span class="tag exercise">20 min</span>')}
    <ol>
      <li><strong>Name your slowest partner.</strong> Pick one system that your team depends on. How long do people wait when it is quiet, and what are they told?</li>
      <li><strong>Write its backup answer.</strong> One sentence, with a date and the words "not confirmed".</li>
      <li><strong>Tell the story.</strong> In one minute: what you built, what you broke, and what still held. Use your table. This is a good answer when someone asks how you know that your agent is ready.</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 6 gets stamped in your passport.</p>
    {quiz(questions)}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{covered(sources, "Constructed example; both companies, the outage and the orders are invented")}</div>
    <p>ADK's five tries, the stop with an error and the 1-second limit were measured by running ADK 2.17.1 on 25 December 2026. Helps with section 3 of the Professional Agentic Architect exam, on systems with more than one agent.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 6 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheats(cheat)}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">You finished</span>
    <p>You can now build an agent and read what it did, control what it remembers, draw the order of work, choose between one agent and a team with numbers, call an agent in another company without telling it too much, and stay useful when it breaks. And you have a record of each one.</p>
  </div>

"""

write_page(6, "06-when-one-agent-fails.html", "When one agent fails", DESC,
           'When one agent <span class="accent">fails</span>',
           "Break your supplier four ways. Keep the desk useful each time, never order twice, then shut the project down.",
           '''      <span class="chip level">🟠 Challenging</span>
      <span class="chip audience">Builders who finished session 5</span>
      <span class="chip audience">Needs the project from session 1</span>
      <span class="chip time">45 min</span>''',
           '''      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · Waiting, retries and orders</span>
      <span class="a3" style="flex:5">18-40 · Build-along: break it, close it</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>''',
           "break-team.js", body)
