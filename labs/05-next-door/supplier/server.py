"""Kallwick Supplies, an invented outside supplier: one agent, served over A2A as its own service."""
import json
import os
from urllib.parse import urlsplit

import uvicorn
from google.adk import Agent
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from google.genai import types

SELLS = {"PW-300": {"delivers_in_days": 9, "price_sgd": 48}, "PW-400": {"delivers_in_days": 14, "price_sgd": 210}}


def look_up(part: str) -> dict:
    """Delivery time in days and price of one part.

    Args:
        part: A part number, such as PW-300
    """
    return SELLS.get(part, {"error": "we do not sell this part"})


def write_down(callback_context):
    """Log every word that arrives, so you can see what this company gets to know."""
    parts = callback_context.user_content.parts if callback_context.user_content else []
    text = " | ".join(p.text for p in parts or [] if p.text)
    print(json.dumps({"severity": "INFO", "message": "request received", "text": text}), flush=True)


agent = Agent(
    name="supplier",
    description="Kallwick Supplies. Says how soon a part can be delivered, and its price.",
    model="gemini-3.8-flash",
    instruction="You answer for Kallwick Supplies. Use look_up for every part. Give days and price in one short sentence.",
    tools=[look_up],
    before_agent_callback=write_down,
    generate_content_config=types.GenerateContentConfig(thinking_config=types.ThinkingConfig(thinking_level="low")),
)

# The agent card tells callers where to send their questions, so it needs the service's real address.
home = urlsplit(os.environ.get("SERVICE_URL", "http://localhost:8080"))
app = to_a2a(agent, host=home.hostname, port=home.port or 443, protocol=home.scheme)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", "8080")))
