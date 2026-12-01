"""Lab 3, Step 1: native function calling (no MCP yet).

    python lab03/function_calling.py                                  # default question
    python lab03/function_calling.py "Do we have paracetamol syrup?"

The tool is a plain Python function described to the model as a JSON schema. The model replies
with a structured tool_calls field; our code runs the function and sends back a "tool" message.
"""
import csv
import json
import os
import sys
from pathlib import Path

import litellm
from dotenv import load_dotenv
from litellm import completion

litellm.suppress_debug_info = True
sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows console safety
load_dotenv()
MODEL = os.getenv("LLM_MODEL")
DATA = Path(__file__).resolve().parent / "data" / "pharmacy_stock.csv"


def check_stock(item: str, strength: str = "") -> list[dict]:
    """Return stock rows whose item name contains item (and strength, if given)."""
    with open(DATA, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if item.lower() in r["item"].lower()]
    if strength:
        rows = [r for r in rows if strength.lower() in r["strength"].lower()]
    return rows


TOOLS = {"check_stock": check_stock}

tool_schemas = [{
    "type": "function",
    "function": {
        "name": "check_stock",
        "description": "Look up pharmacy stock. Returns matching rows with item, strength, form, "
                       "quantity (packs in stock), unit_price_ghs and expiry_date. "
                       "An empty list means the item is not stocked.",
        "parameters": {
            "type": "object",
            "properties": {
                "item": {"type": "string", "description": "Medicine name or part of it, e.g. amoxicillin"},
                "strength": {"type": "string", "description": "Optional strength, e.g. 500mg"},
            },
            "required": ["item"],
        },
    },
}]


def main(question):
    messages = [
        {"role": "system", "content": "You are a community pharmacy stock assistant. "
                                      "Use the check_stock tool; never guess stock levels."},
        {"role": "user", "content": question},
    ]
    print("user:", question)
    resp = completion(model=MODEL, messages=messages, tools=tool_schemas, temperature=0)
    msg = resp.choices[0].message
    print("assistant tool_calls:", [(tc.function.name, tc.function.arguments)
                                    for tc in msg.tool_calls or []])
    messages.append(msg.model_dump())
    for tc in msg.tool_calls or []:
        args = json.loads(tc.function.arguments)
        result = TOOLS[tc.function.name](**args)
        print("tool:", json.dumps(result))
        messages.append({"role": "tool", "tool_call_id": tc.id, "content": json.dumps(result)})
    resp = completion(model=MODEL, messages=messages, tools=tool_schemas, temperature=0)
    print("assistant:", resp.choices[0].message.content)


if __name__ == "__main__":
    if not MODEL:
        sys.exit("LLM_MODEL is not set. Copy .env.example to .env and set LLM_MODEL.")
    main(" ".join(sys.argv[1:]) or "Do we have amoxicillin 500mg?")
