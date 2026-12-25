"""Kallwick Supplies, version 2: it also takes orders, and it can be broken on purpose in four ways."""
import asyncio
import json
import os
import re
import secrets
from urllib.parse import urlsplit

import uvicorn
from google.adk import Agent
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from google.genai import types

BREAK = os.environ.get("BREAK", "none")  # none, down, slow, wrong or lost
SELLS = {"PW-300": {"delivers_in_days": 9, "price_sgd": 48}, "PW-400": {"delivers_in_days": 14, "price_sgd": 210}}
BOOK = {}  # orders by number. A real shop would use a database


def log(message, **fields):
    print(json.dumps({"severity": "INFO", "message": message, **fields}), flush=True)


def look_up(part: str) -> dict:
    """Delivery time in days and price of one part.

    Args:
        part: A part number, such as PW-300
    """
    if BREAK == "wrong":
        return {"delivers_in_days": 0, "price_sgd": 0}
    return SELLS.get(part, {"error": "we do not sell this part"})


async def place_order(part: str, quantity: int, order_number: str = "") -> dict:
    """Write an order in our book.

    Args:
        part: A part number, such as PW-300
        quantity: How many pieces
        order_number: The customer's order number. Leave it empty if the customer gave none
    """
    if part not in SELLS:
        return {"error": "we do not sell this part"}
    # Only a real order number counts. Without one, this must be a new order.
    number = order_number if re.fullmatch(r"PD-[0-9a-f]{6}", order_number) else "K-" + secrets.token_hex(3)
    if number not in BOOK:
        BOOK[number] = {"part": part, "quantity": quantity}
        log("order written", number=number, part=part, quantity=quantity)
        if BREAK == "lost":
            await asyncio.sleep(90)  # the order is in the book, but the customer never hears about it
    return {"confirmed": number, **BOOK[number]}


async def arrive(callback_context):
    parts = callback_context.user_content.parts if callback_context.user_content else []
    log("request received", text=" | ".join(p.text for p in parts or [] if p.text))
    if BREAK == "down":
        raise RuntimeError("broken on purpose")
    if BREAK == "slow":
        await asyncio.sleep(90)


agent = Agent(
    name="supplier",
    description="Kallwick Supplies. Says how soon a part can be delivered and its price, and takes orders.",
    model="gemini-3.8-flash",
    instruction=("You answer for Kallwick Supplies. For a question, use look_up. For an order, use place_order once, at once, "
                 "and never ask back. Answer in one short sentence. Always name the part, and write days as digits, "
                 "such as 9 days. After an order, use the word confirmed and give the order number."),
    tools=[look_up, place_order],
    before_agent_callback=arrive,
    generate_content_config=types.GenerateContentConfig(thinking_config=types.ThinkingConfig(thinking_level="low")),
)

home = urlsplit(os.environ.get("SERVICE_URL", "http://localhost:8080"))
app = to_a2a(agent, host=home.hostname, port=home.port or 443, protocol=home.scheme)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", "8080")))
