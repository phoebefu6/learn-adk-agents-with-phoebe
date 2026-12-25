"""The same three tools, given to one agent, or shared out between three specialists and a coordinator."""
import os

from google.adk import Agent
from google.genai import types

from .agent import check_stock

MODEL = "gemini-3.8-flash"
CONFIG = types.GenerateContentConfig(thinking_config=types.ThinkingConfig(thinking_level="low"))

# All invented. Kind, bolt tightness in Nm, and what fault code E07 means.
PARTS = {"PW-100": ("seal", 8, "the seal is dry. Wipe it and add two drops of oil"),
         "PW-200": ("valve", 12, "the return line is blocked. Close the valve, then clean the filter"),
         "PW-300": ("sensor", 4, "the cable is loose. Push the plug in until it clicks"),
         "PW-400": ("pump", 25, "the pump is too hot. Switch it off and wait 30 minutes")}
SUPPLIER = {"PW-300": 9, "PW-400": 14}  # days until the outside supplier can deliver


def read_manual(part: str) -> dict:
    """The manual text for one part: size, fitting, bolts, wiring, fault codes, cleaning and storage.

    Args:
        part: A part number, such as PW-100
    """
    if os.environ.get("BREAK_MANUAL"):
        raise RuntimeError("the manual tool has a bug")  # nobody caught this one, on purpose
    if part not in PARTS:
        return {"error": "there is no manual for this part"}
    kind, nm, fault = PARTS[part]
    return {"manual": f"The {part} is a {kind} for small cooling systems. It fits a space of {nm * 10} by {nm * 6} mm. "
                      f"Fit it with the arrow pointing away from the tank. Tighten the four bolts to {nm} Nm, in a cross "
                      f"pattern. Switch off the power before you connect it. Code E03 means the voltage is low. Code E07 "
                      f"means {fault}. Clean it every {nm * 5} days with a dry cloth. Store it between 5 and 35 degrees."}


def ask_supplier(part: str) -> dict:
    """How many days the outside supplier needs to deliver a part that is not in stock.

    Args:
        part: A part number, such as PW-100
    """
    if part not in SUPPLIER:
        return {"error": "the supplier does not sell this part"}
    return {"part": part, "supplier_delivers_in_days": SUPPLIER[part]}


RULES = ("You help technicians at Pellworth Parts. Use only what you are told by {source}; never guess. "
         "If a part is not in stock, find out how soon the supplier can deliver it. "
         "If the answer is not there, say that you do not know. "
         "Answer every part of the question, with the numbers, in one to three short sentences.")

one = Agent(name="one", model=MODEL, instruction=RULES.format(source="your tools"),
            tools=[check_stock, read_manual, ask_supplier], generate_content_config=CONFIG)


def specialist(name, knows, tool):
    return Agent(name=name, description=knows, model=MODEL, mode="single_turn", tools=[tool],
                 instruction=f"You answer questions about one thing: {knows} Use your tool. Give the numbers. "
                             "If the tool does not say, say that you do not know.",
                 disallow_transfer_to_parent=True, generate_content_config=CONFIG)


team = Agent(name="coordinator", model=MODEL,
             instruction=RULES.format(source="your specialists") + " Your specialists cannot see the technician's message, "
             "so give each one the part numbers and every detail it needs.",
             sub_agents=[specialist("stock_agent", "Our own stock and how soon it arrives.", check_stock),
                         specialist("manual_agent", "The manuals: size, bolts, faults, cleaning, storage.", read_manual),
                         specialist("supplier_agent", "How soon the outside supplier delivers.", ask_supplier)],
             generate_content_config=CONFIG)
