# Reflection: complaint-reply skill

- **Where it helped:** with the skill, replies became short (about 80 to 160 words), had the same structure every time, used only the real contact details, and kept the ticket number searchable. Without it the model invented phone numbers, dates and web links, left placeholders, and in C3 promised a GHS 1,200 refund the policy forbids (baseline 0/8 fully OK; skill v2 8/8).
- **The policy reference mattered most:** timeframes, the outage credit calculation and the NCA/legal escalation were all correct only because `references/policy.md` was loaded with the skill.
- **Where it did not help (v1):** it apologised to a customer giving praise and to a simple plan-change request, copied irrelevant next steps (relocation) and did not decline a beyond-policy request. Version 2 fixed these with a problem/request/praise step, an explicit "not covered" rule and two bad examples.
- **Not only the skill:** the praise apology was partly caused by the workflow's check node, which demanded an apology from every reply. A skill cannot fix a wrong evaluator; the check criteria had to change too.
- **Known limitations:** tested on 8 messages, one run each; the check still demands a timeframe even for praise, which produces filler; the skill trusts the classifier, so a misrouted complaint gets the wrong team's next steps; the credit calculation (e.g. GHS 26.66) is done by the model and should be done in code.
- **Peer review (stretch):** not done yet.
