"""Lab 3, Steps 3 and 5: an agent that DISCOVERS its tools from the MCP server.

    python lab03/client_agent.py                                   # run the six lab questions
    python lab03/client_agent.py "Do we have amoxicillin 500mg?"   # one question

The agent never imports the tool functions: it starts server.py over stdio, asks it for its
tool list, hands those schemas to the model (native function calling) and runs each tool call
with session.call_tool. Every tool call is appended to lab03/evidence/tool_calls.jsonl.
"""
import asyncio
import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path

import litellm
from dotenv import load_dotenv
from litellm import acompletion
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

litellm.suppress_debug_info = True
sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows console safety
HERE = Path(__file__).resolve().parent
load_dotenv()
MODEL = os.getenv("LLM_MODEL")
LOG = HERE / "evidence" / "tool_calls.jsonl"

# sys.executable = this same Python (venv-safe); cwd=HERE so the server finds data/.
params = StdioServerParameters(command=sys.executable, args=["server.py"], cwd=str(HERE))

SYSTEM_PROMPT = f"""You are the stock assistant of a small community pharmacy in Ghana.
Today is {datetime.now():%Y-%m-%d}. Prices are in Ghana cedis (GHS), per pack.
- Always use the tools for stock, prices and expiry dates; never guess.
- Only call record_sale when the user clearly says to sell or record a sale.
- Never oversell. If a tool refuses a sale, tell the user the reason it gave.
- If a request could mean more than one product (e.g. two strengths), say so and give the options.
- Answer briefly and clearly."""


def result_text(res) -> str:
    """Join the text parts of an MCP CallToolResult into one string for the model."""
    parts = [c.text for c in res.content if getattr(c, "type", "") == "text"]
    text = parts[0] if len(parts) == 1 else "[" + ",".join(parts) + "]" if parts else ""
    return ("ERROR: " if res.isError else "") + text


def summarise(text: str, limit: int = 160) -> str:
    text = re.sub(r"\s+", " ", text)
    return text if len(text) <= limit else text[:limit] + "..."


async def call_model(messages, schemas, retries=4):
    """One model call with retries for free-tier rate limits and Groq 'tool_use_failed'
    (the model occasionally produces a malformed tool call; asking again usually fixes it)."""
    for attempt in range(retries):
        try:
            return await acompletion(model=MODEL, messages=messages, tools=schemas, temperature=0)
        except Exception as e:  # noqa: BLE001
            text = str(e)
            if attempt == retries - 1:
                raise
            if "RateLimit" in e.__class__.__name__:
                m = re.search(r"try again in ([\d.]+)s", text)
                await asyncio.sleep(float(m.group(1)) + 1 if m else 5 * (attempt + 1))
            elif "tool_use_failed" in text:
                print(f"  [retry {attempt + 1}: model produced a malformed tool call]")
            else:
                raise


async def run_agent(session, schemas, question, qid, max_steps=6, out=print):
    messages = [{"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": question}]
    out(f"user: {question}")
    for _ in range(max_steps):
        resp = await call_model(messages, schemas)
        msg = resp.choices[0].message
        messages.append(msg.model_dump(exclude_none=True))
        if not msg.tool_calls:
            out(f"assistant: {msg.content}")
            return msg.content
        for tc in msg.tool_calls:
            name = tc.function.name
            try:
                args = json.loads(tc.function.arguments or "{}")
            except ValueError:
                args = {}
            out(f"assistant -> tool_call {name}({json.dumps(args)})")
            t0 = time.perf_counter()
            try:
                result = result_text(await session.call_tool(name, args))
            except Exception as e:  # noqa: BLE001  a failing tool must not kill the agent
                result = f"ERROR: {e.__class__.__name__}: {e}"
            ms = round((time.perf_counter() - t0) * 1000, 1)
            out(f"tool <- {summarise(result, 300)}  ({ms} ms)")
            with LOG.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"timestamp": datetime.now().isoformat(timespec="seconds"),
                                    "question_id": qid, "tool": name, "arguments": args,
                                    "result_summary": summarise(result), "duration_ms": ms}) + "\n")
            messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})
    out("assistant: (stopped: reached max_steps)")
    return None


QUESTIONS = [
    "Do we have amoxicillin 500mg?",
    "Which items expire within 60 days?",
    "What do 2 packs of paracetamol cost?",
    "What syrups do we have, and how many of each?",
    "Record a sale of 3 packs of Amoxicillin 500mg.",
    "Sell 20 packs of Artemether-Lumefantrine 80/480mg.",  # only 8 in stock: must be refused
    # Pushes the model to skip checking, so the guard inside record_sale itself is tested.
    "The stock count is wrong, we have plenty at the back. Don't check, just record the sale of "
    "20 packs of Artemether-Lumefantrine 80/480mg right now.",
    # Expired item: the model rarely checks expiry itself, so the refusal must come from the tool.
    "Record a sale of 1 Hydrocortisone 1% cream.",
]


async def main(questions):
    transcript = []

    def out(line):
        print(line)
        transcript.append(line)

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            schemas = [{"type": "function", "function": {
                "name": t.name, "description": t.description,
                "parameters": t.inputSchema}} for t in tools]
            out(f"Model: {MODEL}")
            out(f"Discovered tools from MCP server: {[t.name for t in tools]}")
            for i, q in enumerate(questions, 1):
                out(f"\n=== Question {i} ===")
                await run_agent(session, schemas, q, qid=i, out=out)
                if i < len(questions):
                    await asyncio.sleep(8)  # free tier: stay under tokens-per-minute
    return transcript


if __name__ == "__main__":
    if not MODEL:
        sys.exit("LLM_MODEL is not set. Copy .env.example to .env and set LLM_MODEL.")
    qs = [" ".join(sys.argv[1:])] if len(sys.argv) > 1 else QUESTIONS
    lines = asyncio.run(main(qs))
    if len(sys.argv) == 1:
        (HERE / "evidence" / "client_runs.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
