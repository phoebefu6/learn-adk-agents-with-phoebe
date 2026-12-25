"""Give the desk one job, answer its question, or carry on after a stop.
work.py --job NAME "message" | work.py --job NAME --answer yes | work.py --job NAME --carry-on"""
import argparse
import asyncio
import logging
import os
import sys
from pathlib import Path

if not os.environ.get("PROJECT_ID") or os.environ.get("GOOGLE_CLOUD_PROJECT") != os.environ["PROJECT_ID"]:
    sys.exit("Run this first: source ~/pellworth-desk/env.sh")

parser = argparse.ArgumentParser()
parser.add_argument("message", nargs="?")
parser.add_argument("--job", required=True, help="a new name for each job, such as job-1")
parser.add_argument("--answer", choices=["yes", "no"], help="answer the question this job is waiting on")
parser.add_argument("--carry-on", action="store_true", help="go on with a job that was cut off")
parser.add_argument("--power-cut", action="store_true", help="stop the program just after an order is written")
args = parser.parse_args()
if sum(map(bool, (args.message, args.answer, args.carry_on))) != 1:
    sys.exit(__doc__)
if args.power_cut:
    os.environ["POWER_CUT"] = "1"

from google.adk.agents.run_config import RunConfig
from google.adk.runners import Runner
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.genai import errors, types

from desk.agent import sign_in
from desk.flow import app

logging.disable(logging.CRITICAL)
WHO = {"app_name": "desk", "user_id": "technician"}


def waiting_on(job):
    """The question this job asked that nobody has answered yet, if there is one."""
    parts = [p for e in job.events for p in (e.content.parts if e.content else None) or []]
    answered = {p.function_response.id for p in parts if p.function_response}
    return next((p.function_call for p in parts if p.function_call and p.function_call.name == "adk_request_input"
                 and p.function_call.id not in answered), None)


async def work():
    saved = SqliteSessionService(str(Path.home() / "pellworth-desk" / "jobs.db"))
    job = await saved.get_session(**WHO, session_id=args.job)
    if args.message:
        if job:
            sys.exit("This job name is taken. Choose a new one")
        await saved.create_session(**WHO, session_id=args.job)
        what = {"new_message": types.UserContent(args.message)}
    else:
        if not job or not job.events:
            sys.exit("There is no job with this name")
        question = waiting_on(job)
        if args.carry_on:
            if question:
                sys.exit("This job is waiting for a person. Use --answer yes or --answer no")
            what = {"invocation_id": job.events[-1].invocation_id}
        else:
            if not question:
                sys.exit("This job is not waiting for an answer")
            reply = types.FunctionResponse(id=question.id, name=question.name, response={"result": args.answer})
            what = {"new_message": types.Content(role="user", parts=[types.Part(function_response=reply)])}
    runner, said = Runner(app=app, session_service=saved), False
    async for event in runner.run_async(user_id="technician", session_id=args.job,
                                        run_config=RunConfig(max_llm_calls=5), **what):
        for part in (event.content.parts if event.content else None) or []:
            if part.function_call and part.function_call.name == "adk_request_input":
                print(f"WAITING FOR A PERSON: {part.function_call.args['message']}")
                said = True
            elif part.text and not part.thought and "read_request" not in (event.node_info.path or ""):
                print(f"Desk: {part.text}")
                said = True
    if not said:
        print("Nothing left to do: this job was already finished")


try:
    sign_in()
except Exception:
    sys.exit("Part Finder did not let us in. Wait a minute and try again")
try:
    asyncio.run(work())
except errors.APIError as e:
    sys.exit(f"Google said no ({e.code}): {str(e).replace(os.environ['PROJECT_ID'], 'YOUR-PROJECT')[:300]}")
