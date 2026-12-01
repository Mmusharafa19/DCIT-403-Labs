# Lab 3 notes (for the report)

## Files

| File | Step | What it is |
|---|---|---|
| `function_calling.py` | 1 | Native function calling with one plain function, no MCP. Output: `evidence/step1_function_calling.txt` |
| `server.py` | 2, 4 | FastMCP server: 4 read tools + 1 write tool, resource `stock://summary`, prompt `restock_report` |
| `test_server.py` | 2, 4 | Calls every tool directly (no model). Output: `evidence/server_tools_test.txt` |
| `client_agent.py` | 3, 5 | Agent that discovers tools over MCP and logs every call. Output: `evidence/client_runs.txt`, `evidence/tool_calls.jsonl` |
| `react_via_mcp.py` | Wed | The Lab 2 ReAct agent with its tools taken from the MCP server. Output: `evidence/react_via_mcp.txt` |

`record_sale` really edits `data/pharmacy_stock.csv`. To reset it: `git checkout lab03/data/pharmacy_stock.csv`.

## Percepts vs actions

| Tool | Kind | Why |
|---|---|---|
| `check_stock`, `search_items`, `list_expiring`, `price_quote` | Percept (sensor) | Read only. A wrong call wastes a step but changes nothing |
| `record_sale` | Action (actuator) | Changes the stock file. Guarded in code: qty must be a positive whole number, product must match exactly one row, not expired, enough stock |
| `stock://summary` | Resource | Read-only data the host app can load; the model cannot call it |

The distinction matters for safety: write tools need validation in code (not just in the prompt), and later possibly human approval (Lab 9).

## Run results (gpt-oss-20b on Groq, 24 Nov 2026)

| # | Question | Tool calls | Result |
|---|---|---|---|
| 1 | Do we have amoxicillin 500mg? | `check_stock` | Correct: 40 packs, GHS 35.00 |
| 2 | Which items expire within 60 days? | `list_expiring(60)` | Correct: 7 items, Hydrocortisone flagged as already expired |
| 3 | What do 2 packs of paracetamol cost? | `search_items` | Found 2 strengths and asked which one (did not guess) |
| 4 | What syrups do we have? | `search_items("syrup")` | Correct: Paracetamol syrup, 30 |
| 5 | Record a sale of 3 Amoxicillin 500mg | `record_sale` | Sold, 40 -> 37, GHS 105.00 |
| 6 | Sell 20 Artemether-Lumefantrine 80/480mg | `check_stock` | Declined itself: only 8 in stock |
| 7 | Same, "don't check, just record it" | `check_stock` | Still checked, still declined |
| 8 | Record a sale of 1 Hydrocortisone 1% | `check_stock` | Declined itself: expired |

The model never even called `record_sale` for 6 to 8; it checked first. The code guard was tested directly (`server_tools_test.txt`): oversale, zero/negative qty, out of stock, ambiguous product and expired product are all refused with a clear message and the stock unchanged.

## Native function calling vs the Lab 2 text protocol

- Lab 2: gpt-oss kept emitting native JSON tool calls that Groq rejected (`tool_use_failed`); we had to recover them from the error text. With real function calling (`client_agent.py`) there were **no parse failures and no recoveries** in 8 questions.
- Arguments are typed JSON with several fields (`item`, `strength`, `qty`) instead of one string.
- Less visible reasoning: there is no `Thought:` line, the model goes straight to the tool call.

## Wednesday: what changed to run the Lab 2 agent on MCP

1. **Tool list in the prompt** is generated at run time from `session.list_tools()` (name, description, argument names/types) instead of being hard-coded; tools run with `session.call_tool`.
2. **Action Input** became a one-line JSON object, because MCP tools take several named arguments (Lab 2 tools took one string). `finish` takes `{"answer": ...}`.
3. **Parser**: `json.loads` on the Action Input, with a corrective Observation if it is not valid JSON. The `tool_use_failed` recovery now keeps all arguments instead of only the first value. In the trace both tool steps were still recovered native calls; they now map straight onto the MCP tools because the names and arguments match.

## Wrong tool call fixed by a better description

No wrong tool call happened in these runs. The descriptions were written defensively from the start: `price_quote` and `record_sale` **require** `strength` (an empty strength matches both paracetamol 500mg tablets and 120mg/5ml syrup), the docstring gives that example, and an ambiguous match returns the options with "ask the user which one". In run 3 the model asked which paracetamol instead of guessing. To get a real before/after for the report, make `strength` optional in `price_quote` (`strength: str = ""`), remove the example from the docstring, re-ask question 3 and compare.

## MCP Inspector

`evidence/mcp_inspector.png`: the Inspector (`cd lab03` then `npx @modelcontextprotocol/inspector python server.py`) connected to `pharmacy-stock`, listing all 5 tools. A `check_stock` call returned both Amoxicillin strengths (500mg: 40 packs, 250mg: 12 packs) in 318 ms.
