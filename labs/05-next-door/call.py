"""Talk to the desk, which talks to the supplier.
call.py --knock | call.py --card | call.py | call.py --hand-over | call.py --heard"""
import argparse
import asyncio
import json
import logging
import os
import subprocess
import sys
import urllib.error
import urllib.request
import warnings
from pathlib import Path

LAB = Path.home() / "pellworth-desk"
CARD = "/.well-known/agent-card.json"
TALK = ["Hi, Mei here from the Tuas site. This is for contract 4471, please keep that number inside Pellworth.",
        "I need 2 of PW-300. Do we have them, and if not, how soon can the supplier bring them?"]


def visit(url, token=None):
    """Ask for the supplier's card, with or without a pass."""
    request = urllib.request.Request(url + CARD, headers={"Authorization": f"Bearer {token}"} if token else {})
    try:
        with urllib.request.urlopen(request, timeout=60) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, {}


def heard():
    """What the supplier wrote in its own log, newest first."""
    out = subprocess.run(["gcloud", "logging", "read", 'resource.type="cloud_run_revision" AND '
                          'resource.labels.service_name="supplier" AND jsonPayload.message="request received"',
                          f"--project={os.environ['PROJECT_ID']}", "--freshness=1d", "--limit=20", "--format=json"],
                         capture_output=True, text=True, check=True).stdout
    return [x["jsonPayload"].get("text", "") for x in json.loads(out or "[]")]


async def talk(hand_over):
    from google.adk.apps import App
    from google.adk.agents.run_config import RunConfig
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService
    from google.genai import errors, types

    from desk.outside import careful_desk, failed, open_desk, web_client

    said = []
    async with web_client() as client:
        agent, sessions = open_desk(client) if hand_over else careful_desk(), InMemorySessionService()
        await sessions.create_session(app_name="desk", user_id="mei", session_id="s")
        runner = Runner(app=App(name="desk", root_agent=agent), session_service=sessions)
        for message in TALK:
            print(f"\nTechnician: {message}")
            try:
                async for event in runner.run_async(user_id="mei", session_id="s", new_message=types.UserContent(message),
                                                    run_config=RunConfig(max_llm_calls=10)):
                    if event.error_message:
                        if event.author == "supplier":
                            failed(event.error_message)
                        print(f"The {event.author} did not answer. Wait a minute and run this again")
                    for part in (event.content.parts if event.content else None) or []:
                        if part.function_call:
                            print(f"  {event.author} uses {part.function_call.name} {json.dumps(dict(part.function_call.args or {}))}")
                        elif part.function_response and "error" in (part.function_response.response or {}):
                            print(f"  it came back with: {part.function_response.response['error']}")
                        elif part.text and not part.thought and event.is_final_response():
                            if [event.author, part.text] not in said:  # a remote answer can arrive twice
                                said.append([event.author, part.text])
                                print(f"{event.author}: {part.text.strip()}")
            except errors.APIError as e:
                sys.exit(f"Google said no ({e.code}): {str(e).replace(os.environ['PROJECT_ID'], 'YOUR-PROJECT')[:300]}")
    with (LAB / "calls.jsonl").open("a") as f:
        f.write(json.dumps({"hand_over": hand_over, "said": said}) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--knock", action="store_true", help="try the supplier's door without a pass")
    parser.add_argument("--card", action="store_true", help="read the supplier's card, with a pass")
    parser.add_argument("--hand-over", action="store_true", help="give the supplier the whole conversation")
    parser.add_argument("--heard", action="store_true", help="what the supplier wrote down")
    args = parser.parse_args()
    if not os.environ.get("PROJECT_ID") or os.environ.get("GOOGLE_CLOUD_PROJECT") != os.environ["PROJECT_ID"]:
        sys.exit("Run this first: source ~/pellworth-desk/env.sh")
    warnings.simplefilter("ignore")
    logging.disable(logging.CRITICAL)
    try:
        if args.heard:
            lines = heard()
            print("\n\n".join(f"{i}. {x[:900]}" for i, x in enumerate(lines, 1)) or "Nothing yet. Logs can take a minute")
            return
        from desk.outside import shop_pass
        url, token = shop_pass()
    except subprocess.CalledProcessError:
        sys.exit("Google Cloud did not answer. Check that open-shop.sh finished, then try again")
    if args.knock:
        status, _ = visit(url)
        print(f"Without a pass: {status}", "(locked)" if status == 403 else "(this door should be locked!)")
    elif args.card:
        status, card = visit(url, token)
        if status != 200:
            sys.exit(f"With a pass: {status}. A new invitation can take a few minutes to work")
        print(json.dumps(card, indent=2).replace(url.split("//")[1], "SUPPLIER-ADDRESS"))
    else:
        asyncio.run(talk(args.hand_over))


if __name__ == "__main__":
    main()
