"""Ask the desk one question, and write down everything that happened.
Run it with a question: ask.py "Do you have PW-100?" """
import argparse
import asyncio
import json
import logging
import os
import sys
import time
from pathlib import Path

if not os.environ.get("PROJECT_ID") or os.environ.get("GOOGLE_CLOUD_PROJECT") != os.environ["PROJECT_ID"]:
    sys.exit("Run this first: source ~/pellworth-desk/env.sh")

from google.adk.agents.invocation_context import LlmCallsLimitExceededError
from google.adk.agents.run_config import RunConfig, ToolThreadPoolConfig
from google.adk.runners import InMemoryRunner
from google.genai import errors, types

from desk.agent import root_agent, sign_in

logging.disable(logging.CRITICAL)  # this script reports problems itself, without your project ID
RECORD = Path.home() / "pellworth-desk" / "record.jsonl"

parser = argparse.ArgumentParser()
parser.add_argument("question")
parser.add_argument("--limit", type=int, default=5, help="most model calls for one question (ADK's own default is 500)")
parser.add_argument("--one-by-one", action="store_true", help="run lookups one after another, as ADK does by default")
args = parser.parse_args()
if args.limit < 1:
    sys.exit("The limit must be 1 or more. In ADK, 0 means no limit at all")


def who_did(part):
    """ADK records every step under the agent's name, so work out who really acted."""
    if part.function_response is None:
        return "Gemini"
    error = str((part.function_response.response or {}).get("error", ""))
    return "ADK" if error.startswith("Invoking `") else "Your code"


async def ask():
    log = {"question": args.question, "one_by_one": args.one_by_one, "limit": args.limit,
           "steps": [], "sent": [], "back": 0, "lookups": [], "end": "answered"}
    runner = InMemoryRunner(agent=root_agent, app_name="desk")
    session = await runner.session_service.create_session(app_name="desk", user_id="technician")
    config = RunConfig(max_llm_calls=args.limit,
                       tool_thread_pool_config=None if args.one_by_one else ToolThreadPoolConfig(max_workers=4))
    start = before = time.perf_counter()
    try:
        async for event in runner.run_async(user_id="technician", session_id=session.id,
                                            new_message=types.UserContent(args.question), run_config=config):
            now, parts = time.perf_counter(), (event.content.parts if event.content else None) or []
            if event.usage_metadata:
                u = event.usage_metadata
                log["sent"].append(u.prompt_token_count or 0)
                log["back"] += (u.thoughts_token_count or 0) + (u.candidates_token_count or 0)
            for part in parts:
                step = {"at": round(now - start, 2), "who": who_did(part)}
                if part.function_call:
                    step |= {"does": "asks", "tool": part.function_call.name, "with": part.function_call.args}
                elif part.function_response:
                    step |= {"does": "returns", "tool": part.function_response.name, "result": part.function_response.response}
                elif part.text and not part.thought:
                    step |= {"does": "answers", "text": part.text.strip()}
                else:
                    continue
                log["steps"].append(step)
                detail = step.get("text") or f"{step['tool']} {json.dumps(step.get('with', step.get('result')))}"
                print(f"{step['at']:>6.2f} s  {step['who']:<10}{step['does']:<8} {detail}")
            if sum(p.function_response is not None for p in parts) > 1:
                log["lookups"].append(round(now - before, 2))
            before = now
    except LlmCallsLimitExceededError:
        log["end"] = "limit"
        print(f"{time.perf_counter() - start:>6.2f} s  ADK       stops    the model call limit ({args.limit}) was reached")
    return log


try:
    sign_in()  # before the clock starts
except Exception:
    sys.exit("Part Finder did not let us in. Wait a minute and try again")
print(f"        Technician asks     {args.question}")
for attempt in range(6):
    try:
        log = asyncio.run(ask())
        break
    except errors.APIError as e:
        if e.code == 403 and attempt < 5:  # a new project can need a few minutes
            print("Gemini is not ready for this project yet, waiting 30 seconds")
            time.sleep(30)
            continue
        sys.exit(f"Gemini said no ({e.code}): {str(e).replace(os.environ['PROJECT_ID'], 'YOUR-PROJECT')[:300]}")

with RECORD.open("a") as f:
    f.write(json.dumps(log) + "\n")
print(f"\nModel calls: {len(log['sent'])}. Tokens sent each time: {', '.join(map(str, log['sent']))}")
if log["lookups"]:
    print(f"Lookups asked for together took {log['lookups'][0]:.2f} s, "
          f"{'one after another' if args.one_by_one else 'at the same time'}")
print(f"Cost: ${(sum(log['sent']) * 1.5 + log['back'] * 7.5) / 1e6:.4f} at the prices from 1 January")
