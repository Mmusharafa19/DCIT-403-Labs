---
name: complaint-reply
description: Drafts replies to NetLink Ghana customer messages (complaints, account
  requests and praise). Use when a message has been classified and needs a customer reply.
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
1. Read the message and list, for yourself, every issue or request the customer raises.
   Decide which kind of message it is:
   - **problem** (something went wrong): go to step 2;
   - **request** (e.g. plan change, update details) or **praise**: do NOT apologise;
     thank the customer instead, then continue from step 3.
2. Open with one sincere apology for the specific problem. Do not blame the customer.
3. State the ticket number exactly as given.
4. For each issue, say what will happen next, who does it and the timeframe, using
   `references/policy.md` section 2. Use only the parts of `next_steps` that match what
   the customer actually asked for (a plan change needs no site survey or relocation).
5. Money:
   - Mention compensation only if the policy allows it, in the policy's words.
     Intermittent faults (service returns the same day) get no credit (policy 3.3).
   - If the customer asks for more than the policy allows (e.g. whole months refunded,
     lost business income), say politely and plainly that this is not covered, then
     say what the policy does offer.
   - For a plan change, state the new monthly price from policy section 1.
6. If the message meets an escalation rule (policy section 5), say that the Customer
   Relations Manager will contact the customer within 24 hours.
7. Praise: say the compliment will be passed on to the named staff member. No fault
   ticket actions, no timeframe for a "fix".
8. Close with the contact details (policy section 6) and
   "Kind regards, NetLink Ghana Customer Care". Never invent other phone numbers,
   emails or websites.

## Output format
- First line: `Subject: <short summary> (Ticket NL-YYYY-NNNN)`
- Then: greeting ("Dear Customer,"), 2 to 4 short paragraphs or bullets, sign-off.
- Plain English, under 180 words. No markdown headings. Bold only for the ticket
  number and timeframes.

## Constraints
- Polite, calm and plain English, whatever the customer's tone. Never blame the customer.
- Use only the ticket number given. Never invent a different one.
- Every problem or request reply has at least one next step with a timeframe.
- Apologise only for real problems. Never apologise in reply to praise or a simple request.
- Write the ticket number with plain hyphens (NL-2026-0417), not special dash characters.
- Always include the contact details from policy section 6 and no others.
- Never promise anything the policy does not allow (no refunds of whole months, no
  payment for lost business income, no amounts above the caps, no "refund approved").
- Threats of legal action, NCA complaints or threats of harm: escalate (step 6), do not
  argue the legal points and do not admit liability.
- Do not ask for passwords, PINs or full card numbers.

## Examples
See `examples/good_reply.md`: a network complaint answered with an apology, the ticket,
two next steps with timeframes and a policy-compliant mention of credit.

Bad (praise answered as a complaint): "We apologize for any inconvenience you may have
experienced before Kwame's visit." Why bad: the customer reported no problem. Instead:
"Thank you for your kind words. We will pass your compliment on to Kwame."

Bad (beyond-policy request ignored): offering the policy credit without saying that the
GHS 5,000 for lost business is not covered. Why bad: the customer is left expecting it.

## References
- `references/policy.md`: plans and prices, response timeframes (section 2),
  compensation rules and caps (section 3), relocation (section 4), escalation (section 5)
  and contact details (section 6). Consult it for every timeframe and every mention of
  money.
