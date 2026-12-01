"""Lab 3: call every server tool directly over MCP (no model), to prove each one works and that
record_sale's safety checks refuse bad sales. Does not change the stock (only refused sales).

    python lab03/test_server.py        # output also saved to lab03/evidence/server_tools_test.txt
"""
import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = Path(__file__).resolve().parent
params = StdioServerParameters(command=sys.executable, args=["server.py"], cwd=str(HERE))

CALLS = [
    ("check_stock", {"item": "amoxicillin", "strength": "500mg"}),
    ("check_stock", {"item": "insulin"}),                                  # not stocked -> []
    ("search_items", {"query": "inhaler"}),
    ("list_expiring", {"days": 30}),
    ("price_quote", {"item": "paracetamol", "strength": "500mg", "qty": 2}),
    ("price_quote", {"item": "paracetamol", "strength": "", "qty": 2}),    # ambiguous
    # record_sale safety checks (all must be refused, stock unchanged)
    ("record_sale", {"item": "Artemether-Lumefantrine", "strength": "80/480mg", "qty": 20}),
    ("record_sale", {"item": "Amlodipine", "strength": "10mg", "qty": 1}),  # out of stock
    ("record_sale", {"item": "Salbutamol", "strength": "100mcg", "qty": -2}),
    ("record_sale", {"item": "Salbutamol", "strength": "100mcg", "qty": 0}),
    ("record_sale", {"item": "Amoxicillin", "strength": "", "qty": 1}),     # ambiguous
    ("record_sale", {"item": "Hydrocortisone", "strength": "1%", "qty": 1}),  # expired
]


async def main():
    lines = []
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as s:
            await s.initialize()
            lines.append(f"Tools: {[t.name for t in (await s.list_tools()).tools]}")
            lines.append(f"Resources: {[str(r.uri) for r in (await s.list_resources()).resources]}")
            lines.append(f"Prompts: {[p.name for p in (await s.list_prompts()).prompts]}\n")
            for name, args in CALLS:
                res = await s.call_tool(name, args)
                text = " ".join(" ".join(c.text.split()) for c in res.content if c.type == "text")
                lines.append(f"{name}({json.dumps(args)})\n  -> {text or '[] (no match)'}\n")
            summary = (await s.read_resource("stock://summary")).contents[0].text
            lines.append("Resource stock://summary:\n" + summary)
    print("\n".join(lines))
    (HERE / "evidence" / "server_tools_test.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


asyncio.run(main())
