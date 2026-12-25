"""Build session 1 so the page and the lab files can never disagree. Run from the repo root."""
from pathlib import Path

from kit import box, card, cheats, covered, fig, kicker, long_box, quiz, rect, step, txt, write_page


def save_as(name, source):
    code = Path(source).read_text().rstrip("\n")
    assert "END_OF_FILE" not in code
    return f"cat > ~/pellworth-desk/{name} <<'END_OF_FILE'\n{code}\nEND_OF_FILE"


def pen(pid):
    return f'<g filter="url(#{pid}Sk)" stroke="#12292B" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">'


a = pen("g1a") + rect(30, 84, 170, 92) + rect(300, 60, 250, 140, "#E6F5F4") + rect(650, 84, 170, 92, "#F0EFFE") + rect(300, 260, 250, 70)
a += "".join(f'<path d="{d}" marker-end="url(#g1aAr)"/>' for d in ("M202 118 L294 118", "M298 146 L206 146", "M552 112 L644 112", "M648 146 L556 146", "M405 202 L405 254", "M445 258 L445 206"))
a += '<path d="M120 384 L730 384"/>' + "".join(f'<path d="M{x} 377 L{x} 391"/>' for x in (150, 300, 450, 600)) + "</g>"
a += txt("g1aH", 30, 34, "ADK STANDS BETWEEN GEMINI AND YOUR CODE")
a += txt("g1aH", 115, 126, "Technician", True) + txt("g1aS", 115, 148, "asks, then reads", True)
a += txt("g1aH", 425, 112, "ADK", True) + txt("g1aS", 425, 136, "runs the loop, keeps the history,", True) + txt("g1aS", 425, 156, "checks the fields, writes the record", True)
a += txt("g1aH", 735, 126, "Gemini", True) + txt("g1aS", 735, 148, "can only ask", True)
a += txt("g1aH", 425, 290, "Your tools", True) + txt("g1aS", 425, 312, "the only part that acts", True)
for x, t in ((150, "Gemini asks"), (300, "tools return"), (450, "Gemini answers"), (600, "done")):
    a += txt("g1aS", x, 412, t, True)
a += txt("g1aG", 740, 389, "the record")
fig_a = fig("g1a", 850, 430, "ADK stands between Gemini and your code. The technician asks ADK. ADK sends the question to Gemini, which can only ask for tools. ADK calls your tools, which are the only part that acts, and sends the results back. Every step is written to a record: Gemini asks, tools return, Gemini answers, done.", a, "Gemini asks, ADK carries, your tools act")

b = pen("g1b") + rect(30, 60, 380, 214, "#E6F5F4") + rect(440, 60, 380, 214, "#F0EFFE") + "</g>"
b += txt("g1bH", 30, 34, "WHAT YOU HAND OVER, AND WHAT YOU KEEP")
b += txt("g1bH", 220, 92, "ADK takes over", True) + txt("g1bH", 630, 92, "You still decide", True)
for i, (l, r) in enumerate((("the loop: ask, run, send back", "what a tool may do: 10 pieces, no more"), ("telling Gemini what your tools are", "what a tool says when it fails"), ("catching missing fields and unknown tools", "how many model calls one question may use"), ("a record of every step", "whether lookups run at the same time"))):
    b += txt("g1bS", 220, 130 + 34 * i, l, True) + txt("g1bS", 630, 130 + 34 * i, r, True)
fig_b = fig("g1b", 850, 296, "ADK takes over the loop, describing tools to Gemini, catching missing fields and unknown tools, and the record. You still decide what a tool may do, what it says when it fails, how many model calls one question may use, and whether lookups run at the same time.", b, "the library runs the loop, and your rules stay yours")

PY = "~/pellworth-desk/.venv/bin/python ~/pellworth-desk"
LAB = "labs/01-record"
steps = "".join([
    step('<strong>Open the terminal, as the right person.</strong> In a browser profile signed in to your personal Google account, open <a href="https://shell.cloud.google.com">shell.cloud.google.com</a>. Run this and click <strong>Authorize</strong> if asked. The starred account must be your personal one.',
         box("Who am I?", "gcloud auth list")),
    step("<strong>Save the rebuild script.</strong> It makes a fresh project with billing, an alert, Part Finder and the agent library. Nothing here costs money while idle. The box scrolls, and Copy takes all of it.",
         long_box("The rebuild script", "mkdir -p ~/pellworth-desk/desk\n" + save_as("rebuild.sh", "labs/00-rebuild/rebuild.sh"))),
    step("<strong>Run it.</strong> It asks two questions: is this your personal account, and which billing account should pay? Then it works alone for about five to ten minutes. When it reaches <code>6 of 8</code>, do step 4 while you wait.",
         box("Run on its own", "bash ~/pellworth-desk/rebuild.sh")),
    step('<strong>Set the Gemini spend cap, by hand.</strong> Open <a href="https://console.cloud.google.com/billing/budgets">Budgets and alerts</a>, choose your personal billing account, and click <strong>Create new budget</strong>. Then: <strong>Spend cap enforcement</strong> and the name <code>pellworth-desk-cap</code>; one project, <strong>Pellworth Desk</strong>; one service, <strong>Gemini Enterprise Agent Platform</strong>; target amount about five US dollars, in your billing currency; <strong>Finish</strong>.'),
    step("<strong>Save the agent.</strong> Wait for <code>REBUILT</code> first. Read the file before you go on: two ordinary Python functions, then one <code>Agent</code> that lists them. ADK reads each function's name, types and description, and tells Gemini about them.",
         long_box("The agent, in two files", save_as("desk/__init__.py", f"{LAB}/desk/__init__.py") + "\n" + save_as("desk/agent.py", f"{LAB}/desk/agent.py"))),
    step("<strong>Ask, and read the record.</strong> This script asks the agent one question and prints every step with its time. Before you run it: how many times will Gemini be called?",
         long_box("The recorder", save_as("ask.py", f"{LAB}/ask.py")),
         box("Two parts in one question", f'source ~/pellworth-desk/env.sh\n{PY}/ask.py "Do you have PW-100 and PW-300 in stock?"')),
    step("<strong>Test your rules.</strong> Ask for far too many, then for a sensible amount. In each record, find the line that says <code>Your code</code>. That is where the decision was made. The second order becomes a draft that waits for a person.",
         box("Too many", f'{PY}/ask.py "Please order 500 of PW-100 for the Tuas site"'),
         box("A sensible order", f'{PY}/ask.py "Please order 2 of PW-100 for the Tuas site"')),
    step("<strong>Prove it.</strong> This check only reads. It prints no project IDs, billing IDs or addresses, so its output is safe to share. You want <code>10 of 10 ready</code>.",
         long_box("The check", save_as("check1.py", f"{LAB}/check.py")),
         box("Check everything", "python3 ~/pellworth-desk/check1.py")),
])

questions = [
    (2, "1 · The record shows: Gemini asks for draft_order with 500 pieces, then a refusal. Who refused?",
     ["Gemini, because of its instructions", "ADK, because 500 is too many", "Your code, because of a rule in the tool", "The person who approves orders"],
     "Gemini only asked. ADK checks that the fields are there, not whether 500 is sensible. The limit is a line in your tool, so no wording can talk its way past it."),
    (1, "2 · The stock system goes down, and your tool does not catch the error. What does ADK do?",
     ["Tells Gemini, which apologises", "Stops the whole answer", "Tries the tool again until it works", "Skips the tool and goes on"],
     "An uncaught error ends the run, and the technician gets nothing. Catch it in the tool and return plain words, and Gemini can still give an honest answer."),
    (3, "3 · You leave ADK's settings alone, and Gemini keeps asking for the same lookup. How many model calls can one question make?",
     ["5", "10", "There is no limit", "500"],
     "ADK's default is 500 model calls per question, and each one sends the whole conversation again. The lab sets 5."),
]

K = "https://adk.dev"
sources = [
    ("How to define an agent", f"{K}/agents/llm-agents/"),
    ("Turning functions into tools", f"{K}/tools-custom/function-tools/"),
    ("Events: what the record is made of", f"{K}/events/"),
    ("Run settings, including the call limit", f"{K}/runtime/runconfig/"),
    ("Running lookups at the same time", f"{K}/tools-custom/performance/"),
    ("Using ADK with a Google Cloud sign-in", f"{K}/get-started/google-cloud/"),
    ("Running an agent from the command line", f"{K}/runtime/command-line/"),
]
cheat = [("Three actors", "Gemini asks. ADK carries. Your tools act."),
         ("Rules", "Put them in the tool, not only in the instructions."),
         ("Errors", "Catch them in the tool and return plain words."),
         ("Call limit", "max_llm_calls. The default is 500; 0 means no limit."),
         ("Lookups together", "tool_thread_pool_config. Without it, ordinary tools take turns."),
         ("Every new session", "source ~/pellworth-desk/env.sh")]
DESC = "Session 1 of 6. Build your first agent with Google's ADK, then read the record of one answer to see what Gemini, the library and your own code each did."

body = f'''  <section class="section" id="intro">
    {kicker("Part 0", "Where we start")}
    <p class="lede"><strong>Pellworth Parts</strong> is a constructed example: a supplier of industrial spare parts in Southeast Asia. Its technicians ask from the site: is this part in stock, and when can it arrive? Over six sessions you build the repair desk that answers them, with three agents working together.</p>
    <p>Pellworth starts with a puzzle. In a trial, the desk told a technician that a pump seal was in stock, and it was. Then a manager asked how the desk knew. Had it checked, or had it guessed well? Nobody could say, because nobody had kept a record.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout win"><p><strong>★ What you walk out with tonight.</strong> One working agent with two tools, a rule it cannot argue with, and a record that shows who did what, and when.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers agents and tools", "Gemini asks, ADK carries", '<span class="tag concept">5 min live</span>')}
    <p class="lede">An agent is a model that can ask for tools, in a loop, until it can answer. You can write that loop yourself. The Agent Development Kit, ADK, is Google's free library that writes it for you.</p>
    {fig_a}
    {card("live", "What an agent looks like in code", 3, "<p>A tool is an ordinary Python function. ADK reads its name, its types and its description, and turns them into the notes Gemini sees. So the description is not a comment for colleagues: <strong>it is how Gemini decides when to use the tool</strong>.</p><p>The agent itself is short: a name, a model, instructions and a list of tools. There is no loop to write and no history to keep.</p>", True)}
    {card("self", "If you wrote the loop by hand before", 2, '<p>In <a href="https://phoebefu6.github.io/learn-gemini-for-builders-with-phoebe/courses/03-let-it-look-things-up.html">Gemini for Builders</a>, the loop took 30 lines and describing two tools took 12 more. Here ADK does both. The tools themselves are almost the same, because deciding and acting were always your part.</p>')}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers limits and errors", "What stays yours", '<span class="tag concept">5 min live</span>')}
    <p class="lede">A library that runs the loop also comes with its own defaults. Three of them can surprise you.</p>
    {fig_b}
    {card("live", "Three defaults to know", 4, "<p><strong>One question may use 500 model calls.</strong> Every call sends the whole conversation again, so a loop that goes round in circles gets more expensive each time. The lab sets the limit to 5.</p><p><strong>A tool that crashes stops everything.</strong> ADK does handle two mistakes for you: a missing field, and a tool that does not exist. It tells Gemini, which can try again. But an error inside your function ends the answer. So each tool catches its own errors and returns plain words.</p><p><strong>Lookups take turns.</strong> Gemini may ask for two lookups in one step, but ADK runs ordinary functions one after another unless you give it a thread pool. The lab does, and the homework measures the difference.</p>", True)}
    {card("self", "Why the order tool only writes a draft", 2, "<p>The safest limit on a tool is what it is able to do. This agent has no tool that places an order. The most it can do is write a draft that says <code>waiting for a person</code>. In session 3 you add the step where a person says yes or no.</p>")}
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers the record", "Who acts next?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">ADK keeps an event for every step. One detail makes them hard to read: it files your tools' results under the agent's name too. So you have to know who really acted. Practise here first.</p>
    <div class="cost" id="record"></div>
    <div class="callout tip"><p><strong>Try this next.</strong> Choose the order for 500 and untick the first box. Then go back to the first question, and switch off the stock system with and without the second box ticked.</p></div>
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "One agent, three questions", '<span class="tag demo">★ 22 min · everyone builds</span>')}
    <p class="lede">Everything runs in Cloud Shell, Google's free terminal in the browser. Copy one box at a time and read what comes back before you go on. I expect the three questions to cost a few US cents at most.</p>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If something fails.</strong> If the rebuild stops, read its last lines, fix that one thing and run it again: it skips what is already done. If it cannot create the project, you may have reached your project limit, because deleted projects count for 30 days. If the recorder says no with code 401, or mentions credentials, run <code>gcloud auth application-default login</code> and try again. If Gemini answers without asking for a tool, ask the same question once more. Before you share anything except the records and the check, remove your email, project ID and billing ID.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Before session 2", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Measure the turns.</strong> Ask the two-part question again with ADK's own default. Compare the lookup time with your first run.
      {box("One after another", f'source ~/pellworth-desk/env.sh{chr(10)}{PY}/ask.py --one-by-one "Do you have PW-100 and PW-300 in stock?"')}</li>
      <li><strong>Leave something out.</strong> Do not say how many. Read who answers first: Gemini, ADK or your code?
      {box("A vague order", f'{PY}/ask.py "Order some PW-100 for the Tuas site"')}</li>
      <li><strong>Set the limit too low.</strong> Allow one model call. The lookups run, but what does the technician get?
      {box("One call only", f'{PY}/ask.py --limit 1 "Do you have PW-100 and PW-300 in stock?"')}</li>
      <li><strong>Leave it running.</strong> Keep the project for session 2. Part Finder scales to zero, and you pay for Gemini only when you call it.</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 1 gets stamped in your passport.</p>
    {quiz(questions)}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{covered(sources, "Constructed example; the company, its trial and its stock are invented")}</div>
    <p>The defaults in Part 2 were also measured by running ADK 2.17.1 on 25 December 2026. Helps with the Professional Agentic Architect exam, section 3.1, on building custom agents with ADK. For the ideas behind agents, see <a href="https://phoebefu6.github.io/learn-ai-agents-with-phoebe/">AI Agents</a>.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 1 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheats(cheat)}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">Next session</span>
    <p>Your agent answers well, then forgets everything when the program stops. In session 2 you decide what it should remember, for how long, and how to remove a memory that is wrong.</p>
  </div>

'''

write_page(1, "01-your-first-agent-and-what-it-did.html", "Your first agent, and what it did", DESC,
           'Your first agent, and what it <span class="accent">did</span>',
           "Build one agent with two tools, then read the record of a single answer. You will see what Gemini did, what the library did, and which decisions were always yours.",
           '''      <span class="chip level">🟡 Practitioner</span>
      <span class="chip audience">Builders who can run commands and read a little Python</span>
      <span class="chip audience">Needs a personal Google account with billing</span>
      <span class="chip time">45 min, plus a wait of 5 to 10</span>''',
           '''      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · Loop, limits and record</span>
      <span class="a3" style="flex:5">18-40 · Build-along: one agent</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>''',
           "record-live.js", body)
