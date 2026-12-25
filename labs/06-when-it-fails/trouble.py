"""Break the supplier, then see what your desk does.
trouble.py set none|down|slow|wrong|lost | trouble.py ask | trouble.py order [--no-number] | trouble.py book"""
import argparse
import asyncio
import datetime
import json
import logging
import os
import secrets
import subprocess
import sys
import time
import warnings
from pathlib import Path

LAB = Path.home() / "pellworth-desk"
MODE, RECORD = LAB / "mode.txt", LAB / "steady.jsonl"
MODES = ("none", "down", "slow", "wrong", "lost")
QUESTION = "Do we have 2 of PW-300? If not, how soon can they come?"


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def rows():
    try:
        return [json.loads(x) for x in RECORD.read_text().splitlines()]
    except OSError:
        return []


def keep(**row):
    with RECORD.open("a") as f:
        f.write(json.dumps({"mode": MODE.read_text().strip()} | row) + "\n")


def book():
    """Every order the supplier wrote down today, from its own log: when, and under which number."""
    out = subprocess.run(["gcloud", "logging", "read", 'resource.type="cloud_run_revision" AND '
                          'resource.labels.service_name="supplier" AND jsonPayload.message="order written"',
                          f"--project={os.environ['PROJECT_ID']}", "--freshness=1d", "--limit=50", "--format=json"],
                         capture_output=True, text=True, check=True).stdout
    return [(x["timestamp"], x["jsonPayload"]["number"]) for x in json.loads(out or "[]")]


def written(row, entries):
    """How many of those orders arrived while this job was running."""
    def when(text):
        return datetime.datetime.fromisoformat(text.replace("Z", "+00:00")[:26].split("+")[0].ljust(19, "0"))
    return sum(when(row["start"]) <= when(t) <= when(row["end"]) for t, _ in entries)


def set_mode(mode):
    print("One moment, the supplier restarts...")
    r = subprocess.run(["gcloud", "run", "services", "update", "supplier", f"--project={os.environ['PROJECT_ID']}",
                        f"--region={os.environ['REGION']}", f"--update-env-vars=BREAK={mode}", "--quiet"],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit("The supplier did not change. Wait a minute and run this again")
    MODE.write_text(mode)
    print({"none": "The supplier is healthy", "down": "The supplier now fails at every question",
           "slow": "The supplier now takes 90 seconds to answer", "wrong": "The supplier now says 0 days and 0 dollars",
           "lost": "The supplier now writes orders down, but its confirmation comes too late"}[mode])


async def ask():
    from google.adk.agents.run_config import RunConfig
    from google.adk.runners import InMemoryRunner
    from google.genai import errors, types

    from desk.steady import desk, last_call

    last_call.update(tries=0, why=[], backup=False)
    runner, answer, start = InMemoryRunner(agent=desk, app_name="desk"), "", time.time()
    await runner.session_service.create_session(app_name="desk", user_id="mei", session_id="s")
    print(f"Technician: {QUESTION}")
    try:
        async for event in runner.run_async(user_id="mei", session_id="s", new_message=types.UserContent(QUESTION),
                                            run_config=RunConfig(max_llm_calls=8)):
            for part in (event.content.parts if event.content else None) or []:
                if part.text and not part.thought and event.is_final_response():
                    answer += part.text.strip() + " "
    except errors.APIError as e:
        sys.exit(f"Google said no ({e.code}): {str(e).replace(os.environ['PROJECT_ID'], 'YOUR-PROJECT')[:300]}")
    seconds = round(time.time() - start, 1)
    print(f"Desk, after {seconds} seconds: {answer}")
    keep(kind="ask", seconds=seconds, answer=answer.strip(), **last_call)


async def order(with_number):
    from desk.steady import last_call, send_order

    number = "PD-" + secrets.token_hex(3) if with_number else ""
    print(f"A person approved 2 of PW-300. Sending the order {'as ' + number if number else 'without a number'}")
    start, clock = now(), time.time()
    result = await send_order("PW-300", 2, number)
    print(f"Result, after {time.time() - clock:.1f} seconds: {result}")
    keep(kind="order", number=number, seconds=round(time.time() - clock, 1), answer=result, start=start, end=now(), **last_call)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("do", choices=("set", "ask", "order", "book"))
    parser.add_argument("mode", nargs="?", choices=MODES)
    parser.add_argument("--no-number", action="store_true")
    args = parser.parse_args()
    if not os.environ.get("PROJECT_ID") or os.environ.get("GOOGLE_CLOUD_PROJECT") != os.environ["PROJECT_ID"]:
        sys.exit("Run this first: source ~/pellworth-desk/env.sh")
    warnings.simplefilter("ignore")
    logging.disable(logging.CRITICAL)
    if args.do == "set":
        return set_mode(args.mode) if args.mode else sys.exit(f"Choose one of: {', '.join(MODES)}")
    if not MODE.exists():
        sys.exit("Run this first: trouble.py set none")
    try:
        if args.do == "book":
            entries = book()
            for r in rows():
                if r["kind"] == "order" and r["mode"] == "lost":
                    print(f"{'With an order number' if r['number'] else 'Without a number':22} orders in the supplier's book: {written(r, entries)}")
            print("If a count looks too low, the logs may need another minute")
            return
        from desk.outside import shop_pass
        shop_pass()  # sign in first, so this does not eat into the time limit
        from desk.agent import check_stock
        if args.do == "ask" and "error" in check_stock("PW-300"):  # wakes our own stock system
            sys.exit("Our own stock system is not answering. Wait a minute and try again")
    except subprocess.CalledProcessError:
        sys.exit("Google Cloud did not answer. Wait a minute and try again")
    asyncio.run(ask() if args.do == "ask" else order(not args.no_number))


if __name__ == "__main__":
    main()
