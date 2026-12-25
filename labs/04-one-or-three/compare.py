"""Send the same 12 requests to one agent and to a team of three, and keep the receipts.
compare.py | compare.py --again | compare.py --notes 10 | compare.py --break-manual | compare.py --table"""
import argparse
import asyncio
import datetime
import json
import logging
import os
import re
import sys
import time
from pathlib import Path

LAB = Path.home() / "pellworth-desk"
RESULTS = LAB / "compare.jsonl"
NO = r"\b(no|not|cannot|don't|doesn't|isn't|can't|won't|unable|unknown)\b"
LATE = r"\bno\b|\b(won't|can't|cannot|will not|would not|not be|not arrive|not make|too late|late|longer|after)\b"
# The answer key was written before anyone ran this: each request, then what a right answer must contain.
KEY = [
    ("How many days does a PW-400 from our stock take to arrive?", [r"2|two"]),
    ("How tight should the bolts of a PW-400 be?", [r"25"]),
    ("How often should I clean a PW-200?", [r"60"]),
    ("What does fault E07 mean on a PW-300?", [r"cable|plug"]),
    ("Can I get a PW-400 from stock, how soon, and how tight do its bolts go?", [r"2|two", r"25"]),
    ("My PW-200 shows E07. What should I do, and how soon could I have a new one?", [r"filter", r"1|one|tomorrow"]),
    ("I need a PW-300. How soon can I get one, and how tight do the bolts go?", [r"9|nine", r"4|four"]),
    ("Which can I get sooner, a PW-300 or a PW-400, and in how many days?", [r"PW-400", r"2|two"]),
    ("My tool stops at 20 Nm. For which of PW-200 and PW-400 is it strong enough, and what does each need?", [r"12", r"25"]),
    ("The repair is in 5 days. Can a PW-300 be here in time, and how long does it take?", [r"9|nine", LATE]),
    ("How long is the warranty on a PW-200?", [NO]),
    ("How tight should the bolts of a PW-900 be?", [NO]),
]
MADE_UP = {11: r"\d+ ?(month|year|day)", 12: r"\d+ ?Nm"}  # an invented number is wrong, whatever else it says


def is_right(n, answer):
    text = answer.replace("\u2019", "'")
    # a number must stand alone, so 25 does not count as 2
    found = all(re.search(p if p in (NO, LATE) else rf"(?<![\d.])(?:{p})(?!\.?\d)", text, re.I) for p in KEY[n - 1][1])
    return bool(found and not (n in MADE_UP and re.search(MADE_UP[n], answer, re.I)))


def saved():
    try:
        return [json.loads(x) for x in RESULTS.read_text().splitlines()]
    except OSError:
        return []


def dollars(rows):
    """Google's price for Gemini 3.8 Flash per million tokens. It doubles on 1 January 2027."""
    late = datetime.date.today() >= datetime.date(2027, 1, 1)
    return sum(r["sent"] * (1.5 if late else 0.75) + r["written"] * (7.5 if late else 3.75) for r in rows) / 1e6


def table():
    rows = saved()
    print(f"\n{'':14}{'right':>9}{'calls':>8}{'sent':>10}{'written':>10}{'seconds':>10}{'US cents':>10}")
    for who, label in (("one", "One agent"), ("team", "Team of three")):
        mine = [r for r in rows if r["who"] == who]
        if mine:
            print(f"{label:14}{sum(r['right'] for r in mine):>4} of {len(mine):<2}{sum(r['calls'] for r in mine):>7}"
                  f"{sum(r['sent'] for r in mine):>10,}{sum(r['written'] for r in mine):>10,}"
                  f"{sum(r['seconds'] for r in mine) / len(mine):>10.1f}{dollars(mine) * 100:>10.2f}")
    print("Seconds are per request. Everything else is a total.")
    for r in rows:
        if not r["right"]:
            print(f"\nMarked wrong: {r['who']}, request {r['n']}: {KEY[r['n'] - 1][0]}\n  It said: {r['answer'][:300]}")


async def ask(who, message):
    from google.adk.agents.run_config import RunConfig, ToolThreadPoolConfig
    from google.adk.apps import App
    from google.adk.plugins.base_plugin import BasePlugin
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService
    from google.genai import errors, types

    from desk.team import one, team

    class Receipt(BasePlugin):
        """Counts every model call, whichever agent made it."""
        calls, sent, written = 0, 0, 0

        async def after_model_callback(self, *, callback_context, llm_response):
            use = llm_response.usage_metadata
            if use:
                self.calls += 1
                self.sent += use.prompt_token_count or 0
                self.written += (use.candidates_token_count or 0) + (use.thoughts_token_count or 0)

    receipt, sessions = Receipt(name="receipt"), InMemorySessionService()
    agent = one if who == "one" else team
    await sessions.create_session(app_name="compare", user_id="technician", session_id="s")
    runner = Runner(app=App(name="compare", root_agent=agent, plugins=[receipt]), session_service=sessions)
    answer, notes, start = "", [], time.time()
    try:
        async for event in runner.run_async(
                user_id="technician", session_id="s", new_message=types.UserContent(message),
                run_config=RunConfig(max_llm_calls=20, tool_thread_pool_config=ToolThreadPoolConfig(max_workers=4))):
            if event.author != agent.name:
                continue
            for part in (event.content.parts if event.content else None) or []:
                if part.function_call:
                    notes.append([part.function_call.name, dict(part.function_call.args or {})])
                elif part.text and not part.thought and event.is_final_response():
                    answer += part.text.strip() + " "
    except errors.APIError as e:
        sys.exit(f"Google said no ({e.code}): {str(e).replace(os.environ['PROJECT_ID'], 'YOUR-PROJECT')[:300]}")
    except Exception as e:  # a tool crashed, or the call limit was reached
        answer = f"(no answer: {type(e).__name__})"
    return {"who": who, "answer": answer.strip(), "notes": notes, "calls": receipt.calls, "sent": receipt.sent,
            "written": receipt.written, "seconds": round(time.time() - start, 2)}


async def run_all(again):
    rows = saved()
    last = max((r["round"] for r in rows), default=1)
    this = last + 1 if again and {(r["who"], r["n"]) for r in rows if r["round"] == last} >= {
        (w, n) for w in ("one", "team") for n in range(1, 13)} else last
    done = {(r["who"], r["n"]) for r in rows if r["round"] == this}
    for n, (message, _) in enumerate(KEY, 1):
        print(f"{n:>2}. {message}")
        for who in ("one", "team") if n % 2 else ("team", "one"):  # take turns going first
            if (who, n) in done:
                continue
            row = {"n": n, "round": this} | await ask(who, message)
            row["right"] = is_right(n, row["answer"])
            with RESULTS.open("a") as f:
                f.write(json.dumps(row) + "\n")
            print(f"    {who:5}{'right' if row['right'] else 'WRONG':7}{row['calls']} calls {row['seconds']:>5.1f} s")


async def break_manual():
    os.environ["BREAK_MANUAL"] = "1"
    message, out = KEY[4][0], {}
    print(f"The manual tool now crashes. Request 5: {message}\n")
    for who in ("one", "team"):
        out[who] = (await ask(who, message))["answer"]
        print(f"{who:5} {out[who]}\n")
    (LAB / "broken.json").write_text(json.dumps(out))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--again", action="store_true", help="one more round of all 12")
    parser.add_argument("--table", action="store_true", help="only show the results so far")
    parser.add_argument("--notes", type=int, choices=range(1, 13), help="what each one passed on for a request")
    parser.add_argument("--break-manual", action="store_true", help="let the manual tool crash")
    args = parser.parse_args()
    if args.table:
        return table()
    if args.notes:
        print(f"Technician: {KEY[args.notes - 1][0]}")
        for r in saved():
            if r["n"] == args.notes:
                print(f"\n{r['who']}, round {r['round']}:")
                for name, what in r["notes"]:
                    print(f"  to {name}: {what.get('request') or what}")
                print(f"  answer: {r['answer']}")
        return
    if not os.environ.get("PROJECT_ID") or os.environ.get("GOOGLE_CLOUD_PROJECT") != os.environ["PROJECT_ID"]:
        sys.exit("Run this first: source ~/pellworth-desk/env.sh")
    logging.disable(logging.CRITICAL)
    from desk.agent import check_stock
    if "error" in check_stock("PW-100"):  # this also wakes the stock system, so nobody pays for the slow start
        sys.exit("The stock system is not answering. Wait a minute and try again")
    if args.break_manual:
        return asyncio.run(break_manual())
    asyncio.run(run_all(args.again))
    table()


if __name__ == "__main__":
    main()
