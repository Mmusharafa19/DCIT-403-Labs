# Before and after: the complaint-reply skill

Model: `groq/openai/gpt-oss-20b`, temperature 0. Same workflow, same inputs (category, sentiment,
team, next steps, ticket number); only the draft/revise system prompt changes.

- **Baseline:** "You are a customer care agent for NetLink Ghana ... Write a reply." (`USE_SKILL=False`)
- **Skill v1:** SKILL.md v1 + `references/policy.md` in the system message (commit "SKILL.md v1")
- **Skill v2:** SKILL.md revised after the v1 failures below (commit "SKILL.md v2")

Full replies: `runs_v1.md` (baseline and skill v1), `runs_v2.md` (skill v2). "OK" means the reply
meets every point in the case's *Expected* line in `tests/complaints.md`, judged by reading it.

| Case | Baseline OK? | Skill v1 OK? | Skill v2 OK? | Note |
|---|---|---|---|---|
| C1 Angry, insults | No | Yes | Yes | Baseline stayed calm but invented a phone number and "escalation line", left `[Customer Name]`/`[Your Name]` placeholders, 367 words. Skill: calm, ticket, 24 h / 48 h. |
| C2 English + Pidgin | No | Yes | Yes | All understood the Pidgin. Baseline: "Hey there! 👋", emojis, invented phone number. Skill: plain English, correct timeframes. |
| C3 Refund beyond policy | **No** | Partly | Yes | Baseline **promised the full GHS 1,200 three-month refund** (forbidden by policy 3.4). v1 gave the correct credit (≈ GHS 26.66) but did not say the GHS 5,000 / 3 months are not covered, and dropped the contacts. v2 says politely that they are not covered and what the policy does offer. |
| C4 Two issues | Partly | Yes | Yes | Baseline covered both issues but gave no timeframe for the router and invented a phone number. Skill: both issues, each with policy timeframes. |
| C5 Praise | No | No | Yes | Baseline and v1 both **apologised "for any inconvenience"** to a happy customer. Cause: the check node required an apology, failed the reply, and revise added one. Fixed in the workflow (check) and in SKILL.md v2 (no apology for praise). v2 thanks the customer and passes the compliment to Kwame. |
| C6 Legal threat | **No** | Yes | Yes | Baseline did not escalate, invented dates ("Friday, 27 Dec 2026"; today is 1 Dec), a web portal and phone numbers. Skill: Customer Relations Manager within 24 h, no legal argument, refund only "if confirmed". |
| C7 Plan change | No | No | Yes | Baseline and v1 apologised for no reason and talked about a site survey/relocation (copied from the Accounts team's `next_steps`); neither gave the new price. v2: no apology, GHS 400, 2 working days, no relocation. |
| C8 Slow speed | Partly | Yes | Yes | Baseline correct timeframes but placeholders and invented phone number. Skill correct. v2 adds "if an outage is confirmed, a credit ..." which is acceptable but not needed for slow speed. |
| **Total OK** | **0 / 8** (3 partly) | **5 / 8** (1 partly) | **8 / 8** | |

## Consistency (beyond pass/fail)

| | Baseline | Skill v1 | Skill v2 |
|---|---|---|---|
| Length (words) | 163 to 367 | 89 to 113 | 78 to 164 |
| `Subject: ... (Ticket NL-...)` first line | inconsistent (some bold, some "Re:") | 8 / 8 | 8 / 8 |
| Ticket with plain hyphens (searchable) | 1 / 8 (others use U+2011 non-breaking hyphens) | 8 / 8 | 8 / 8 |
| Invented contact details or placeholders | 8 / 8 | 0 / 8 | 0 / 8 |
| Same sign-off | no | 8 / 8 | 8 / 8 |

## What changed in SKILL.md v2 (and why)

| v1 failure | v2 change |
|---|---|
| C5, C7: apologised for praise and a simple request | Step 1 classifies the message as problem / request / praise; apology only for problems (also a constraint and a "bad example") |
| C7: relocation text copied from `next_steps` | Step 4: use only the next steps that match what was asked |
| C7: no price for a plan change | Step 5: state the new price from policy section 1 |
| C3: beyond-policy request not declined | Step 5: say plainly what is not covered, then what is offered; "bad example" added |
| Weak-draft run: credit promised for an intermittent fault | Step 5: intermittent faults get no credit (policy 3.3) |
| Baseline-style risk: invented contacts | Step 8 / constraint: only policy section 6 contacts |
| Description only mentioned complaints | Description now names complaints, account requests and praise |

## Caveats

- One run per case at temperature 0: this shows a clear difference, not a statistic. Re-running can change individual replies.
- The automatic checks in `run_tests.py` were wrong twice in v1 (they missed the baseline's C3 over-promise and flagged tickets with non-breaking hyphens as missing); both were fixed before v2. Every row above was judged by reading the reply.
- The check-node fix (no apology for praise) was made at the same time as SKILL.md v2, so for C5 the improvement comes from both. For C7 it comes from the skill alone (the check never failed C7).
- C5 v2 still needed one revision, and its "We will respond to any further queries within 2 working days" line looks like filler added to satisfy the check's "next step with a timeframe" rule, which does not really fit praise.
