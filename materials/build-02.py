"""Build session 2 so the page and the lab files can never disagree. Run from the repo root."""
from pathlib import Path

from kit import box, card, cheats, covered, fig, kicker, long_box, quiz, rect, step, txt, write_page


def save_as(name, source):
    code = Path(source).read_text().rstrip("\n")
    assert "END_OF_FILE" not in code
    return f"cat > ~/pellworth-desk/{name} <<'END_OF_FILE'\n{code}\nEND_OF_FILE"


def pen(pid):
    return f'<g filter="url(#{pid}Sk)" stroke="#12292B" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">'


a = pen("g2a") + rect(30, 70, 240, 150) + rect(305, 70, 240, 150, "#E6F5F4") + rect(580, 70, 240, 150, "#F0EFFE")
for x0, x1, y in ((60, 240, 262), (60, 515, 300), (60, 790, 338)):
    a += f'<path d="M{x0} {y} L{x1} {y}" marker-end="url(#g2aAr)"/>'
a += "</g>" + txt("g2aH", 30, 34, "THREE PLACES A FACT CAN LIVE")
for x, t, l in ((150, "The chat", ("every message and step", "you save it", "ends with this chat")), (425, "A note about the person", ("one value, such as a site", "a tool saves it", "in every chat with them")), (700, "Memory Bank", ("short facts in plain words", "Gemini picks what to keep", "stored outside your program"))):
    a += txt("g2aH", x, 102, t, True) + "".join(txt("g2aS", x, 134 + 26 * i, s, True) for i, s in enumerate(l))
a += txt("g2aG", 60, 252, "this chat") + txt("g2aG", 60, 290, "every chat that uses the same file") + txt("g2aG", 60, 328, "every chat, from any copy of the program")
fig_a = fig("g2a", 850, 362, "Three places a fact can live. The chat holds every message and step and ends with this chat. A note about the person holds one value, such as a site, and is there in every chat with them that uses the same file. Memory Bank holds short facts in plain words, chosen by Gemini, and is stored outside your program, so any copy of the program can use it.", a, "each place lasts longer, and is harder to see into")

b = pen("g2b") + rect(30, 128, 170, 84) + rect(320, 56, 230, 62, "#F0EFFE") + rect(320, 139, 230, 62) + rect(320, 222, 230, 62, "#E6F5F4") + rect(660, 128, 160, 84)
b += "".join(f'<path d="{d}" marker-end="url(#g2bAr)"/>' for d in ("M202 158 L314 92", "M202 170 L314 170", "M202 184 L314 250", "M552 170 L654 170", "M552 250 L654 188"))
b += '<path d="M552 90 L596 108" stroke-dasharray="4 7"/><path d="M604 96 L592 122"/></g>'
b += txt("g2bH", 30, 34, "YOU DELETED THE MEMORY. WHERE ELSE IS IT?")
b += txt("g2bH", 115, 166, "A wrong fact", True) + txt("g2bS", 115, 188, "said once", True)
b += txt("g2bH", 435, 83, "Memory Bank", True) + txt("g2bS", 435, 104, "deleted, restorable for 48 hours", True)
b += txt("g2bH", 435, 166, "The old chat", True) + txt("g2bS", 435, 187, "still says it", True)
b += txt("g2bH", 435, 249, "A note, if a tool saved one", True) + txt("g2bS", 435, 270, "still says it", True)
b += txt("g2bH", 740, 166, "The desk", True) + txt("g2bS", 740, 188, "can still repeat it", True)
fig_b = fig("g2b", 850, 304, "You deleted the memory, but a wrong fact said once can sit in three places. Memory Bank no longer sends it, though it can be restored for 48 hours. The old chat still says it, and so does a note if a tool saved one. The desk can still repeat it from those two.", b, "one delete closes one path, not all three")

PY = "~/pellworth-desk/.venv/bin/python ~/pellworth-desk"
ENV = "source ~/pellworth-desk/env.sh"
LAB = "labs/02-memory"
steps = "".join([
    step('<strong>Open the terminal again.</strong> Go to <a href="https://shell.cloud.google.com">shell.cloud.google.com</a> with your personal account and load your settings. If you deleted the project after session 1, run <code>bash ~/pellworth-desk/rebuild.sh</code> first, and set the spend cap again.',
         box("Load your settings", f"{ENV} && gcloud auth list")),
    step("<strong>Add the memory library, and permission to use it.</strong> Memory Bank has its own role, so give it to yourself. The version matters: from 2.12 this library makes a newer kind of memory bank, and ADK 2.17.1 asks for the older kind.",
         box("Library and role", '~/pellworth-desk/.venv/bin/pip install -q "google-cloud-agentplatform==2.11.0"\ngcloud projects add-iam-policy-binding "$PROJECT_ID" --member="user:$(gcloud config get-value account 2>/dev/null)" --role=roles/aiplatform.memoryUser --condition=None --format=none')),
    step("<strong>Save the new files.</strong> The agent gains one tool, <code>remember_site</code>, and one helper that looks up memories before each answer. The other two files let you talk to the desk and look after its memory.",
         long_box("The agent, version 2", save_as("desk/agent.py", f"{LAB}/desk/agent.py")),
         long_box("The memory keeper and the talker", save_as("bank.py", f"{LAB}/bank.py") + "\n" + save_as("talk.py", f"{LAB}/talk.py"))),
    step("<strong>Watch it forget.</strong> Each run is a fresh start of the program. Here the chat is saved nowhere. The second question uses the same chat name, so will the desk know the site?",
         box("Tell it", f'{PY}/talk.py --chat monday --store nowhere "I work at the Tuas site"'),
         box("Ask it", f'{PY}/talk.py --chat monday --store nowhere "Which site do I work at?"')),
    step("<strong>Save the chat in a file.</strong> Now the same two messages, and then a new chat. Read the line <code>Starts with</code> each time. The third run has no earlier steps, but it still knows the site. Which place did that come from?",
         box("Tell it, and save", f'{PY}/talk.py --chat monday "I work at the Tuas site"'),
         box("Same chat, after a restart", f'{PY}/talk.py --chat monday "Which site do I work at?"'),
         box("A new chat", f'{PY}/talk.py --chat tuesday "Which site do I work at?"')),
    step("<strong>Give it a long-term memory.</strong> The first memory bank takes a minute or two to make. No tool saves the delivery time: Memory Bank reads your message and decides for itself. Each run waits for that to finish.",
         box("Make the memory bank", f"{PY}/bank.py create"),
         box("Say something worth keeping", f'{PY}/talk.py --chat wednesday --bank "I prefer deliveries before 8 in the morning"'),
         box("Ask in a new chat", f'{PY}/talk.py --chat thursday --bank "When should you deliver to me?"')),
    step("<strong>Plant a wrong memory, then hunt it down.</strong> The first box adds a false fact. Ask about it, and see how sure the desk sounds. Then list the memories, and forget the wrong one. <strong>Check its number in the list first</strong>: it may not be 2.",
         box("Add a false fact", f'{PY}/bank.py add "The technician\'s site is closed on Thursdays"'),
         box("Ask about it", f'{PY}/talk.py --chat friday --bank "Which day is my site closed?"'),
         box("Find it", f"{PY}/bank.py list"),
         box("Forget it, by its number", f"{PY}/bank.py forget 2"),
         box("Ask again, in a new chat", f'{PY}/talk.py --chat saturday --bank "Which day is my site closed?"')),
    step("<strong>Prove it.</strong> This check only reads, and prints no project IDs or addresses. You want <code>6 of 6 ready</code>.",
         long_box("The check", save_as("check2.py", f"{LAB}/check.py")),
         box("Check everything", f"{PY}/check2.py")),
])

questions = [
    (1, "1 · A technician starts a new chat. The desk already knows their site, but Memory Bank is not in use. How?",
     ["It read the old chat", "A tool saved the site as a note about the person", "Gemini remembers people it has met", "It guessed from the question"],
     "State whose name starts with user: follows the person into every chat. A new chat never contains the old one, and Gemini itself keeps nothing between calls."),
    (3, "2 · You delete a wrong memory from Memory Bank. The next day the desk repeats it. What should you look at first?",
     ["Whether Gemini learned it", "Whether the delete needs 48 hours to work", "Whether another technician said it", "Whether it is the old chat, which still contains it"],
     "Deleting a memory does not touch saved chats or notes. The 48 hours are how long you can restore a deleted memory. The desk stops getting it when you delete it."),
    (0, "3 · Memory Bank is down for five minutes. What does ADK's memory helper do?",
     ["Writes a warning to the log, and the desk answers without its memories", "Stops the whole answer", "Waits until Memory Bank is back", "Asks the technician to repeat themselves"],
     "The desk still answers, and nothing in the answer says that memories are missing. That is why the lab's talker prints a warning of its own."),
]

K, M = "https://adk.dev/sessions", "https://docs.cloud.google.com/gemini/platform/scale/memory-bank"
sources = [
    ("Sessions: one chat and its steps", f"{K}/session/"),
    ("State, and what each prefix means", f"{K}/state/"),
    ("Long-term memory in ADK", f"{K}/memory/"),
    ("Memory Bank, and the risk of false memories", M),
    ("How memories are picked, merged and removed", f"{M}/generate-memories"),
    ("What stays after you delete a memory", f"{M}/revisions"),
    ("Setting up Memory Bank, roles and versions", f"{M}/setup"),
]
cheat = [("This chat", "A session. Save it in a file or database, or a restart wipes it."),
         ("This person", 'tool_context.state["user:site"]. There in every chat with them.'),
         ("Long term", "Memory Bank. Gemini picks the facts, so read them now and then."),
         ("To forget", "Check three places: the memory, the old chats and the notes."),
         ("What to save", "The person's words, not the desk's answers."),
         ("Live facts", "Never from memory. Stock comes from the tool, every time.")]
DESC = "Session 2 of 6. Give an ADK agent three kinds of memory, restart it to see what survives, then find and delete a memory that is wrong."

body = f'''  <section class="section" id="intro">
    {kicker("Part 0", "Where we start")}
    <p class="lede"><strong>Pellworth Parts</strong>, our constructed example, has a repair desk that checks stock and drafts orders. You can see who did each step. But when the program stops, the desk forgets everyone it has met.</p>
    <p>Pellworth tried a quick fix: save everything. It worked until a colleague joked that the Tuas site was closed on Thursdays. For three weeks the desk moved Thursday deliveries to Friday. The technician complained, someone deleted the note, and the next day the desk said it again.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout win"><p><strong>★ What you walk out with tonight.</strong> An agent that remembers a person across restarts, a list of everything it believes about them, and a way to remove what is wrong.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers sessions, state and memory", "Three places to remember", '<span class="tag concept">6 min live</span>')}
    <p class="lede">Gemini keeps nothing between calls. If the desk seems to remember, your program sent the fact again. The question is where it was kept.</p>
    {fig_a}
    {card("live", "Which place for which fact", 4, "<p><strong>The chat</strong> is for what we are talking about now. ADK calls it a session, and sends all of it to Gemini on every call.</p><p><strong>A note about the person</strong> is for a fact you can name in advance, such as their site. A tool writes it to state under a name that starts with <code>user:</code>, and it appears in every chat with that person.</p><p><strong>Memory Bank</strong> is for what you could not name in advance. Gemini reads what was said, writes short facts, and merges them with the old ones. You do not choose the facts, so you have to check them.</p>", True)}
    {card("self", "What should never be a memory", 2, "<p>Anything that changes without the technician saying so. Stock was true on Monday and wrong on Tuesday, so the desk is told never to answer a stock question from memory. The same goes for prices, and for who may approve an order.</p><p>Personal details need care too. Google says Memory Bank tries to leave out sensitive data, but that you should assume some may still be stored.</p>")}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers wrong memories", "Forgetting is harder", '<span class="tag concept">5 min live</span>')}
    <p class="lede">A wrong answer is over in a minute. A wrong memory comes back in every new chat, and it sounds just as sure as a right one.</p>
    {fig_b}
    {card("live", "Three habits that keep memory clean", 4, "<p><strong>Save the person's words only.</strong> If you also save the desk's answers, one bad answer can become a memory. The lab sends Memory Bank only what the technician typed.</p><p><strong>Delete in every place.</strong> The memory, the old chats and any note. A deleted memory can also be restored for up to 48 hours, which helps after a mistake, and matters when someone asks you to erase their data.</p><p><strong>Notice when memory is missing.</strong> If Memory Bank does not answer, ADK's helper writes a warning to the log and carries on. The lab's version tells you on the screen.</p>", True)}
    {card("self", "When someone plants a memory on purpose", 2, "<p>Google calls it memory poisoning: false information gets stored, and the agent acts on it in later chats. That is why rules live in your tools. If a memory said this technician may order 500 pieces, <code>draft_order</code> would still stop at 10.</p>")}
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers all three places", "Does the desk still know?", '<span class="tag concept">4 min live</span>')}
    <p class="lede">Choose where the fact is kept and what happens next. Guess before you look.</p>
    <div class="cost" id="remember"></div>
    <div class="callout tip"><p><strong>Try this next.</strong> Choose the last line of the list, where you delete the memory and the old chat goes on. Then find the settings that make the desk truly forget.</p></div>
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "Restart it, and see what survives", '<span class="tag demo">★ 22 min · everyone builds</span>')}
    <p class="lede">Copy one box at a time in Cloud Shell. The days in the chat names are only labels, so you can run them all today. I expect this session to cost a few US cents at most.</p>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If something fails.</strong> New permissions can take a few minutes, so <code>bank.py</code> waits and tries again by itself. If the desk does not save your site, say it again in the same words. If no memory was made, run the delivery message again with a new chat name: Memory Bank keeps only what it judges useful. If you see a warning that memory did not answer, wait a minute and repeat that box. Remove your email and project ID before you share anything except the check.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Before session 3", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Find the leftover.</strong> You deleted the wrong memory. Now go back to the old chat, with Memory Bank switched off. What does it say, and where did that come from?
      {box("Back to Friday", f'{ENV}{chr(10)}{PY}/talk.py --chat friday "Which day did you say my site is closed?"')}</li>
      <li><strong>Change your mind.</strong> Give a new delivery time, then list the memories. Did Memory Bank add a second fact, or correct the first?
      {box("A new preference", f'{PY}/talk.py --chat sunday --bank "I now prefer deliveries after 2 in the afternoon"{chr(10)}{PY}/bank.py list')}</li>
      <li><strong>Write the rule.</strong> For your own agent, name one fact for each place, and one that must never be remembered.</li>
      <li><strong>Leave it running.</strong> Keep the project for session 3. Memory Bank charges for storage and requests, and this lab uses very little of either.</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 2 gets stamped in your passport.</p>
    {quiz(questions)}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{covered(sources, "Constructed example; the company, its technician and the Thursday mix-up are invented")}</div>
    <p>What ADK does when memory is down was also checked by running ADK 2.17.1 on 25 December 2026. Helps with section 3 of the Professional Agentic Architect exam, on sessions and memory.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 2 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheats(cheat)}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">Next session</span>
    <p>Your agent still decides for itself what to do next. In session 3 you draw the order of work: which steps come first, which run together, and where a person has to say yes.</p>
  </div>

'''

write_page(2, "02-what-it-remembers.html", "What it remembers", DESC,
           'What it <span class="accent">remembers</span>',
           "Give your agent three kinds of memory, restart it, and see what survives. Then find a memory that is wrong, and remove it.",
           '''      <span class="chip level">🟡 Practitioner</span>
      <span class="chip audience">Builders who finished session 1</span>
      <span class="chip audience">Needs the project from session 1</span>
      <span class="chip time">45 min</span>''',
           '''      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · Three places, and forgetting</span>
      <span class="a3" style="flex:5">18-40 · Build-along: memory</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>''',
           "remember.js", body)
