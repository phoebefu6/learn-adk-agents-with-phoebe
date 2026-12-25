"""The Pellworth repair desk, version 3: you draw the order of work, and Gemini reads one message."""
import asyncio
import json
import os
import time
from pathlib import Path

from google.adk import Agent, Event, Workflow
from google.adk.agents.context import Context
from google.adk.apps import App, ResumabilityConfig
from google.adk.events import RequestInput
from google.adk.workflow import JoinNode
from google.genai import types
from pydantic import BaseModel

from .agent import MOST_PER_ORDER, check_stock

LAB = Path.home() / "pellworth-desk"
ORDERS, STEPS = LAB / "orders.jsonl", LAB / "steps.jsonl"
NO_PERSON_NEEDED = 2  # this many pieces or fewer go straight through


def note(ctx, step):
    """Write down each step as it really starts, so you can see what ran twice and what did not."""
    print(f"  {step}", flush=True)
    with STEPS.open("a") as f:
        f.write(json.dumps({"job": ctx.session.id, "step": step, "run": os.getpid(), "at": time.time()}) + "\n")


def orders():
    return [json.loads(line) for line in ORDERS.read_text().splitlines()] if ORDERS.exists() else []


class Request(BaseModel):
    part: str
    quantity: int
    site: str


read_request = Agent(
    name="read_request",
    model="gemini-3.8-flash",
    instruction=("Read the technician's message and fill in the part number, the quantity and the site. "
                 "Give only the name of the site, such as Tuas. "
                 "If one of them is not in the message, use an empty text or 0. Never guess."),
    output_schema=Request,
    before_model_callback=lambda callback_context, llm_request: note(callback_context, "read_request (Gemini)"),
    generate_content_config=types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(thinking_level="low")),
)


def check_request(ctx: Context, node_input: Request):
    note(ctx, "check_request")
    r = node_input
    if not (r.part and r.quantity and r.site):
        return Event(route="unclear")
    if not 1 <= r.quantity <= MOST_PER_ORDER:
        return Event(output=f"orders are limited to 1 to {MOST_PER_ORDER} pieces", route="refuse")
    return Event(state={"part": r.part, "quantity": r.quantity, "site": r.site}, route="ok")  # later steps ask by name


def ask_again(ctx: Context):
    note(ctx, "ask_again")
    return Event(message="Please give the part number, how many, and the site.")


async def look_up_stock(ctx: Context, part: str):
    note(ctx, "look_up_stock")
    found = await asyncio.to_thread(check_stock, part)  # "await" lets the other lookup run at the same time
    note(ctx, "look_up_stock done")
    return found


async def look_up_orders(ctx: Context, part: str, site: str):
    note(ctx, "look_up_orders")
    same = [o["quantity"] for o in orders() if o["part"] == part and o["site"] == site]
    note(ctx, "look_up_orders done")
    return {"already_ordered": sum(same)}


both = JoinNode(name="both")  # waits for the two lookups


def decide(ctx: Context, node_input: dict, quantity: int):
    note(ctx, "decide")
    stock, before = node_input["look_up_stock"], node_input["look_up_orders"]["already_ordered"]
    if not stock.get("in_stock"):
        return Event(output=stock.get("error", "this part is not in stock"), route="refuse")
    if quantity <= NO_PERSON_NEEDED and not before:
        return Event(route="small")
    return Event(output=before, route="person")


def ask_person(ctx: Context, node_input: int, part: str, quantity: int, site: str):
    note(ctx, "ask_person")
    yield RequestInput(message=f"Order {quantity} of {part} for {site}? Already ordered for this site: {node_input}")


def hear_person(ctx: Context, node_input: str):
    note(ctx, "hear_person")
    return Event(route="yes" if node_input == "yes" else "no")  # anything but a clear yes is a no


async def check_again(ctx: Context, part: str):
    note(ctx, "check_again")  # the answer may come days later
    stock = await asyncio.to_thread(check_stock, part)
    return Event(route="ok") if stock.get("in_stock") else Event(output=stock.get("error", "it is no longer in stock"), route="refuse")


def place_order(ctx: Context, part: str, quantity: int, site: str):
    note(ctx, "place_order")
    number = ctx.session.id  # one job, one order number, however often this step runs
    if number not in [o["number"] for o in orders()]:
        with ORDERS.open("a") as f:
            f.write(json.dumps({"number": number, "part": part, "quantity": quantity, "site": site}) + "\n")
    if os.environ.get("POWER_CUT"):
        print("  ...the power goes out, right after the order was written", flush=True)
        os._exit(9)
    return Event(message=f"Ordered {quantity} of {part} for {site}. Order number: {number}")


def refuse(ctx: Context, node_input: str):
    note(ctx, "refuse")
    return Event(message=f"No order was placed: {node_input}.")


def put_aside(ctx: Context):
    note(ctx, "put_aside")
    return Event(message="No order was placed: a person said no.")


flow = Workflow(
    name="repair_desk",
    edges=[
        ("START", read_request, check_request),
        (check_request, {"ok": (look_up_stock, look_up_orders), "unclear": ask_again, "refuse": refuse}),
        ((look_up_stock, look_up_orders), both, decide),
        (decide, {"small": place_order, "person": ask_person, "refuse": refuse}),
        (ask_person, hear_person, {"yes": check_again, "no": put_aside}),
        (check_again, {"ok": place_order, "refuse": refuse}),
    ],
)

app = App(name="desk", root_agent=flow, resumability_config=ResumabilityConfig(is_resumable=True))
