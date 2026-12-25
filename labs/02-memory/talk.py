"""Talk to the desk in a named conversation, and see what it starts with.
Every run is a fresh start of the program, so only what was saved can come back."""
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

from google.adk.agents.run_config import RunConfig, ToolThreadPoolConfig
from google.adk.memory import VertexAiMemoryBankService
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.genai import errors, types

from bank import bank_id
from desk.agent import root_agent, sign_in

logging.disable(logging.CRITICAL)
LAB = Path.home() / "pellworth-desk"

parser = argparse.ArgumentParser()
parser.add_argument("message")
parser.add_argument("--chat", required=True, help="the name of the conversation, such as monday")
parser.add_argument("--store", choices=["nowhere", "file"], default="file", help="where conversations are kept")
parser.add_argument("--bank", action="store_true", help="also use long-term memory")
args = parser.parse_args()


class WatchedMemory(VertexAiMemoryBankService):
    """ADK carries on quietly when memory fails. This version keeps a note, so you find out."""
    found, failed = [], False

    async def search_memory(self, **question):
        try:
            answer = await super().search_memory(**question)
        except Exception:
            self.failed = True
            raise
        self.found = [m.content.parts[0].text for m in answer.memories]
        return answer


async def talk():
    who = {"app_name": "desk", "user_id": "technician"}
    sessions = InMemorySessionService() if args.store == "nowhere" else SqliteSessionService(str(LAB / "chats.db"))
    memory = WatchedMemory(project=os.environ["GOOGLE_CLOUD_PROJECT"], location=os.environ["GOOGLE_CLOUD_LOCATION"],
                           agent_engine_id=bank_id()) if args.bank else None
    chat = (await sessions.get_session(**who, session_id=args.chat)
            or await sessions.create_session(**who, session_id=args.chat))
    earlier = [e for e in chat.events if e.content]
    log = {"chat": args.chat, "store": args.store, "bank": args.bank, "message": args.message,
           "earlier": len(earlier), "site": chat.state.get("user:site"), "memories": [], "answer": ""}
    print(f"Starts with: {len(earlier)} earlier steps in this chat, site {log['site'] or 'not known'}")
    print(f"Technician:  {args.message}")
    runner = Runner(agent=root_agent, app_name="desk", session_service=sessions, memory_service=memory)
    config = RunConfig(max_llm_calls=5, tool_thread_pool_config=ToolThreadPoolConfig(max_workers=4))
    async for event in runner.run_async(user_id="technician", session_id=args.chat,
                                        new_message=types.UserContent(args.message), run_config=config):
        for part in (event.content.parts if event.content else None) or []:
            if part.function_call:
                print(f"             (uses {part.function_call.name})")
            elif part.text and not part.thought:
                log["answer"] += part.text.strip() + " "
    print(f"Desk:        {log['answer'].strip()}")
    if memory:
        log["memories"] = memory.found
        if memory.failed:
            print("WARNING: long-term memory did not answer, so the desk replied without it")
        for fact in memory.found:
            print(f"Remembered:  {fact}")
        print("Saving what matters from this message. This can take half a minute")
        chat = await sessions.get_session(**who, session_id=args.chat)
        # Only the technician's own words. Saving the desk's answers could turn its mistakes into memories.
        new = [e for e in [e for e in chat.events if e.content][len(earlier):] if e.author == "user"]
        await memory.add_events_to_memory(**who, events=new, custom_metadata={"wait_for_completion": True})
    return log


try:
    sign_in()
except Exception:
    sys.exit("Part Finder did not let us in. Wait a minute and try again")
try:
    log = asyncio.run(talk())
except errors.APIError as e:
    sys.exit(f"Google said no ({e.code}): {str(e).replace(os.environ['PROJECT_ID'], 'YOUR-PROJECT')[:300]}")
with (LAB / "talks.jsonl").open("a") as f:
    f.write(json.dumps(log | {"at": time.time()}) + "\n")
