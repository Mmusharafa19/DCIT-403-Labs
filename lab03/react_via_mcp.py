"""Lab 3, Wednesday: the Lab 2 ReAct agent, but its tools come from the MCP server.

    python lab03/react_via_mcp.py                                         # default question
    python lab03/react_via_mcp.py "Which items expire within 60 days?"

The loop is the Lab 2 loop (Thought / Action / Action Input / Observation, stop at
"Observation:"). What changed compared with lab02/react_agent.py:

1. Tool list: no `from tools import TOOLS`. The prompt's tool section is BUILT at run time from
   session.list_tools() (name, description, parameters), and tools run via session.call_tool.
2. Action Input: Lab 2 tools took one string. MCP tools take several named arguments, so the
   Action Input is now a JSON object, e.g. {"item": "amoxicillin", "strength": "500mg"}.
3. Parser: Action Input is parsed with json.loads; a bad JSON gets a corrective Observation.
   The native-tool-call recovery now keeps all arguments instead of only the first value.

The trace is saved to lab03/evidence/react_via_mcp.txt.
"""
import asyncio
import json
import os
import re
import sys
from pathlib import Path

import litellm
from dotenv import load_dotenv
from litellm import acompletion
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

litellm.suppress_debug_info = True
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = Path(__file__).resolve().parent
load_dotenv()
MODEL = os.getenv("LLM_MODEL")
params = StdioServerParameters(command=sys.executable, args=["server.py"], cwd=str(HERE))

PROMPT_TEMPLATE = """You are the stock assistant of a small community pharmacy. You answer by
reasoning step by step and using tools.

You have NO function-calling ability. You use tools only by WRITING plain text in the format
below; the program reads your text, runs the tool and replies. Never emit a JSON tool call.

Tools (discovered from the pharmacy MCP server):
{tool_list}
- finish: ends the task. Action Input: {{"answer": "<final answer for the user>"}}

On EVERY step reply in exactly this format and nothing else:
Thought: <your reasoning>
Action: <one tool name from the list, or finish>
Action Input: <a JSON object with the tool's arguments, on ONE line>

Rules:
- Write only ONE Thought/Action/Action Input per reply, then stop. The system will reply with
  "Observation: <result>".
- Always use the tools for stock, prices and expiry dates; never guess.
- Only use record_sale when the user clearly asks to sell. Never oversell."""

ACTION_RE = re.compile(r"Action:\s*([\w-]+)\s*\nAction Input:\s*(.*)", re.DOTALL)
FAILED_GEN_RE = re.compile(r'"failed_generation"\s*:\s*"((?:[^"\\]|\\.)*)"')


def describe_tools(tools) -> str:
    """Turn MCP tool schemas into the text tool list for the prompt (change 1)."""
    lines = []
    for t in tools:
        props = t.inputSchema.get("properties", {})
        req = set(t.inputSchema.get("required", []))
        args = ", ".join(f'"{k}": {v.get("type", "any")}{"" if k in req else " (optional)"}'
                         for k, v in props.items())
        desc = " ".join((t.description or "").split())
        lines.append(f"- {t.name}: {desc}\n  Action Input: {{{args}}}")
    return "\n".join(lines)


def parse(text):
    """Returns (action, args_dict) or (action, None) if the JSON is bad, or (None, None)."""
    m = ACTION_RE.search(text)
    if not m:
        return None, None
    action, raw = m.group(1).strip(), m.group(2).strip().split("\n")[0].strip().strip("`")
    try:
        args = json.loads(raw) if raw else {}
        return action, args if isinstance(args, dict) else None
    except ValueError:
        return action, None  # change 3: invalid JSON is reported back, not crashed on


def recover_native_tool_call(err_text):
    """gpt-oss on Groq sometimes emits a native JSON tool call even with no tools declared
    (HTTP 400 tool_use_failed). Rebuild it in our text protocol, keeping ALL arguments."""
    m = FAILED_GEN_RE.search(err_text)
    if not m:
        return None
    try:
        call = json.loads(json.loads(f'"{m.group(1)}"'))
        args = call.get("arguments", {})
        args = json.loads(args) if isinstance(args, str) else args
        return (f"Thought: (recovered from a native tool call)\n"
                f"Action: {call['name']}\nAction Input: {json.dumps(args)}")
    except (ValueError, KeyError, AttributeError, TypeError):
        return None


async def call_model(messages, retries=4):
    for attempt in range(retries):
        try:
            resp = await acompletion(model=MODEL, messages=messages, temperature=0,
                                     stop=["Observation:"])
            return (resp.choices[0].message.content or "").strip(), resp.usage.total_tokens, None
        except Exception as e:  # noqa: BLE001
            text = str(e)
            if "tool_use_failed" in text:
                rec = recover_native_tool_call(text)
                if rec:
                    return rec, 0, "[recovered: model emitted a native tool call (tool_use_failed)]"
            if "RateLimit" in e.__class__.__name__ and attempt < retries - 1:
                m = re.search(r"try again in ([\d.]+)s", text)
                await asyncio.sleep(float(m.group(1)) + 1 if m else 5 * (attempt + 1))
                continue
            raise


async def run_agent(question, max_steps=6):
    trace = []

    def log(line):
        print(line)
        trace.append(line)

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            names = {t.name for t in tools}
            system = PROMPT_TEMPLATE.format(tool_list=describe_tools(tools))
            messages = [{"role": "system", "content": system},
                        {"role": "user", "content": f"Question: {question}"}]
            log(f"Model: {MODEL}")
            log(f"Tools discovered over MCP: {sorted(names)}")
            log(f"Question: {question}\n")
            answer, total, seen = None, 0, set()
            for step in range(1, max_steps + 1):
                log(f"--- Step {step} ---")
                try:
                    reply, tokens, note = await call_model(messages)
                except Exception as e:  # noqa: BLE001
                    log(f"Model error: {e.__class__.__name__}: {str(e)[:300]}")
                    break
                total += tokens
                if note:
                    log(note)
                log(reply or "(empty reply)")
                messages.append({"role": "assistant", "content": reply})

                action, args = parse(reply)
                if action is None:
                    obs = ("Observation: I could not parse your reply. Use exactly:\n"
                           "Thought: ...\nAction: <tool or finish>\nAction Input: <JSON object>")
                elif args is None:
                    obs = ("Observation: Action Input must be a JSON object on one line, e.g. "
                           '{"item": "amoxicillin", "strength": "500mg"}.')
                elif action == "finish":
                    answer = args.get("answer", "")
                    break
                elif action not in names:
                    obs = f"Observation: Unknown action '{action}'. Valid: {', '.join(sorted(names))}, finish."
                else:
                    key = (action, json.dumps(args, sort_keys=True).lower())
                    if key in seen:
                        obs = (f"Observation: You already ran {action} with these arguments. "
                               "Use the result above, or finish.")
                    else:
                        seen.add(key)
                        res = await session.call_tool(action, args)  # change 1: run via MCP
                        text = " ".join(c.text for c in res.content if c.type == "text")
                        obs = f"Observation: {'ERROR: ' if res.isError else ''}{text}"
                log(obs)
                messages.append({"role": "user", "content": obs})
            else:
                log(f"Stopped: reached max_steps={max_steps} without finish.")
            log("")
            log(f"Final answer: {answer if answer is not None else '(none)'}")
            log(f"Total tokens: {total}")
    return trace


if __name__ == "__main__":
    if not MODEL:
        sys.exit("LLM_MODEL is not set. Copy .env.example to .env and set LLM_MODEL.")
    q = " ".join(sys.argv[1:]) or ("Do we have amoxicillin 500mg, and what would 2 packs of "
                                   "it cost?")
    lines = asyncio.run(run_agent(q))
    (HERE / "evidence" / "react_via_mcp.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
