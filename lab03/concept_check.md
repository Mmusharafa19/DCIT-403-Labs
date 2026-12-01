# Lab 3: Percepts and Actions as Tools: Function Calling and MCP: Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. List one advantage and one disadvantage of native function calling compared with the Lab 2 text protocol.

_Your answer:_

- **Advantage:** the API enforces the format. The model returns a structured `tool_calls` field (tool name + JSON arguments), so there is no regex parsing of `Action:` lines and parsing failures largely disappear. Tools can also take several typed arguments (e.g. `item`, `strength`, `qty`) instead of one free-text string. In Lab 2, gpt-oss kept emitting native calls anyway and Groq rejected them (`tool_use_failed`); with real function calling that whole class of error went away.
- **Disadvantage:** it depends on the model and provider supporting it, and the reasoning is less visible. With the text protocol every step has a readable `Thought:` in the trace; with function calling the model often jumps straight to a tool call with no written reason, so a wrong choice is harder to debug. It also ties us to the provider's message format (`tool` messages, `tool_call_id`), whereas the text protocol works with any model that can produce text.

## Q2. In MCP, what is the difference between a tool and a resource? Give a pharmacy example of each.

_Your answer:_

- A **tool** is a function the **model** decides to call, with arguments, and it can do work or change something. Example: `record_sale(item="Amoxicillin", strength="500mg", qty=3)` reduces the stock, and `check_stock(item, strength)` looks up one medicine.
- A **resource** is read-only data identified by a URI that the **application (host)** chooses to load into the context; it takes no action and has no side effects. Example: `stock://summary` in my server, a snapshot of total stock value, out-of-stock items and items expiring within 60 days.
- In short: tools are model-controlled and can act; resources are app-controlled context to read.

## Q3. Why should `record_sale` check the quantity even though the system prompt already says "never oversell"?

_Your answer:_

The system prompt is only a request to a probabilistic model, not a guarantee. The model can misread the stock, mix up two strengths, follow a confusing or malicious user message, or call the tool without checking stock first. `record_sale` is an actuator: a wrong call changes real data (negative stock, a sale of medicine that does not exist). So the safety rule must be enforced in code at the point of action, where it holds whatever the model does (defence in depth). The tool also returns a clear refusal message ("only 8 packs in stock, cannot sell 20"), which the model can relay to the user. In my agent runs the model happened to check stock first and declined on its own, even when the user said "don't check, just record it"; but that is luck of one model on one day, not a guarantee. Calling `record_sale` directly with 20 packs of Artemether-Lumefantrine 80/480mg (only 8 in stock) was refused by the code, and the stock stayed at 8 (`evidence/server_tools_test.txt`).

## Q4. Which messages in the worked example are percepts?

_Your answer:_

- **Message 3** (the `tool` message with the stock row, quantity 40) is the percept from the environment: new information about the world that the agent sensed with its read tool.
- **Message 1** (the user's question) is also a percept in the wider sense: it is input arriving from the environment (the user) that the agent did not produce.
- Message 2 (`tool_calls=[check_stock(...)]`) is the agent's decision/action, and message 4 is the agent's reply (an action towards the user).
