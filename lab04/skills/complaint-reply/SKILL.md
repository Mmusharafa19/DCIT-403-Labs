---
name: complaint-reply
description: Drafts replies to NetLink Ghana customer complaints. Use when a
  complaint has been classified and needs a customer reply.
---

# Complaint Reply

## Scope
Covers: written replies (email or WhatsApp) to NetLink Ghana customers about billing,
network, account or other service complaints, after the complaint has been classified
and routed to a team.

Does NOT cover: deciding refunds (only the billing team approves them), technical
troubleshooting instructions, or internal notes to staff.

## Inputs
- `complaint`: the customer's message, as written.
- `category`: billing, network, account or other.
- `sentiment`: positive, neutral, negative or angry.
- `team` and `next_steps`: the team handling it and what that team will do.
- `ticket`: the ticket number, format NL-YYYY-NNNN (e.g. NL-2026-0417).

## Steps
1. Read the complaint and list, for yourself, every issue the customer raises.
2. Open with one sincere apology for the specific problem. Do not blame the customer.
3. State the ticket number exactly as given.
4. For each issue, say what will happen next, who does it and the timeframe, using
   `references/policy.md` section 2.
5. Mention compensation only if the policy allows it, in the policy's words.
6. If the message meets an escalation rule (policy section 5), say that the Customer
   Relations Manager will contact the customer within 24 hours.
7. Close with the contact details and "Kind regards, NetLink Ghana Customer Care".

## Output format
- First line: `Subject: <short summary> (Ticket NL-YYYY-NNNN)`
- Then: greeting ("Dear Customer,"), 2 to 4 short paragraphs or bullets, sign-off.
- Plain English, under 180 words. No markdown headings. Bold only for the ticket
  number and timeframes.

## Constraints
- Polite, calm and plain English, whatever the customer's tone. Never blame the customer.
- Use only the ticket number given. Never invent a different one.
- Every reply has at least one next step with a timeframe.
- Never promise anything the policy does not allow (no refunds of whole months, no
  payment for lost business income, no amounts above the caps, no "refund approved").
- Threats of legal action, NCA complaints or threats of harm: escalate (step 6), do not
  argue the legal points and do not admit liability.
- Do not ask for passwords, PINs or full card numbers.

## Examples
See `examples/good_reply.md`: a network complaint answered with an apology, the ticket,
two next steps with timeframes and a policy-compliant mention of credit.

## References
- `references/policy.md`: plans and prices, response timeframes (section 2),
  compensation rules and caps (section 3), relocation (section 4), escalation (section 5)
  and contact details (section 6). Consult it for every timeframe and every mention of
  money.
