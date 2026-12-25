"""The Pellworth repair desk, version 2: it can also remember."""
import json
import os
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from functools import lru_cache
from pathlib import Path

from google.adk import Agent
from google.adk.tools import ToolContext
from google.adk.tools.preload_memory_tool import PreloadMemoryTool
from google.genai import types

MOST_PER_ORDER = 10  # a rule in code. No message can talk its way past it.
DRAFTS = Path.home() / "pellworth-desk" / "drafts.jsonl"


@lru_cache
def sign_in():
    """Where Part Finder lives, and a one-hour pass to get in as the technician app."""
    def gcloud(*args):
        return subprocess.run(["gcloud", *args], capture_output=True, text=True, check=True).stdout.strip()
    url = gcloud("run", "services", "describe", "partfinder", f"--project={os.environ['PROJECT_ID']}",
                 f"--region={os.environ['REGION']}", "--format=value(status.url)")
    return url, gcloud("auth", "print-identity-token", f"--impersonate-service-account={os.environ['APP_SA']}",
                       f"--audiences={url}", "--include-email")


def check_stock(part: str) -> dict:
    """Is one part in stock, and how many days does delivery take?

    Args:
        part: A part number, such as PW-100
    """
    try:
        url, token = sign_in()
        request = urllib.request.Request(f"{url}/{urllib.parse.quote(part, safe='')}",
                                         headers={"Authorization": f"Bearer {token}"})
        with urllib.request.urlopen(request, timeout=30) as r:
            body = json.load(r)
        return {"part": body["part"], "in_stock": body["in_stock"], "arrives_in_days": body["arrives_in_days"]}
    except urllib.error.HTTPError as e:
        return {"error": "no part with this number" if e.code == 404 else "the stock system is not answering"}
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError):
        return {"error": "the stock system is not answering"}  # a crash here would stop the whole agent


def draft_order(part: str, quantity: int, site: str) -> dict:
    """Prepare an order for a person to approve. This does not order anything.

    Args:
        part: A part number, such as PW-100
        quantity: How many pieces
        site: Where to send it
    """
    if type(quantity) is not int or not 1 <= quantity <= MOST_PER_ORDER:
        return {"refused": f"orders are limited to 1 to {MOST_PER_ORDER} pieces"}
    stock = check_stock(part)
    if not stock.get("in_stock"):
        return {"refused": stock.get("error", "this part is not in stock")}
    draft = {"part": stock["part"], "quantity": quantity, "site": site, "status": "waiting for a person"}
    with DRAFTS.open("a") as f:
        f.write(json.dumps(draft) + "\n")
    return draft


def remember_site(site: str, tool_context: ToolContext) -> dict:
    """Save the site where this technician usually works. Use it when they tell you.

    Args:
        site: The name of the site, such as Tuas
    """
    tool_context.state["user:site"] = site  # "user:" means every conversation with this person
    return {"saved": site}


root_agent = Agent(
    name="desk",
    model="gemini-3.8-flash",
    instruction=("You help technicians at Pellworth Parts. Use check_stock for any question about stock or delivery. "
                 "When someone asks for an order, call draft_order; the system decides whether to allow it. "
                 "A draft is not an order: say that a person still has to approve it. "
                 "Call remember_site when the technician says where they work. Their usual site: {user:site?}. "
                 "If you do not know something about the past, say so. Never answer a stock question from memory. "
                 "Answer in one or two short sentences."),
    tools=[check_stock, draft_order, remember_site, PreloadMemoryTool()],
    generate_content_config=types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(thinking_level="low")),
)
