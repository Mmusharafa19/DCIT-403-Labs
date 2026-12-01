# Test runs: v2
Model: groq/openai/gpt-oss-20b

## C1

> You useless thieves!!! My internet in Kasoa has been dead since Sunday and your call centre people are clowns who just tell me to restart the router. FIX IT NOW or I am leaving NetLink.

### skill

route: network / angry -> Network Operations; ticket NL-2026-9194; final check: PASS; revisions: 0

auto checks: {'ticket': True, 'plain_hyphens': True, 'placeholders': False, 'apology': True, 'timeframe': True, 'words': 125}

```text
Subject: Internet outage in Kasoa (Ticket NL-2026-9194)

Dear Customer,

I’m sorry to hear that your internet has been down since Sunday. **Ticket NL-2026-9194** has been opened and is being handled by the Network Operations team.

We will perform a remote line check **within 24 hours**. If the issue cannot be resolved remotely, a technician will visit your premises **within 48 hours**. Once the outage is confirmed, a credit of one day's subscription per full day without service will be applied, capped at 30 % of the monthly fee.

If you have any further concerns, you can reach us at 0800 403 403 (toll free), WhatsApp 050 403 4030, or care@netlink.example.gh. We are open 7 am to 9 pm daily.

Kind regards,  
NetLink Ghana Customer Care
```

## C2

> Chale, since Monday the internet for my house for Dansoman no dey work at all. I call your people two times, dem say make I wait. Abeg I need am for my shop, wetin dey happen?

### skill

route: network / negative -> Network Operations; ticket NL-2026-6518; final check: PASS; revisions: 0

auto checks: {'ticket': True, 'plain_hyphens': True, 'placeholders': False, 'apology': True, 'timeframe': True, 'words': 106}

```text
Subject: Internet outage in Dansoman (Ticket NL-2026-6518)

Dear Customer,

I’m sorry to hear that your internet has been down since Monday. **Ticket NL-2026-6518** has been opened and the Network Operations team will perform a remote line check **within 24 hours**. If the issue cannot be resolved remotely, a technician will visit your premises **within 48 hours**.

We appreciate your patience and will keep you updated via SMS or WhatsApp as we work to restore service.

If you need further assistance, please call 0800 403 403, WhatsApp 050 403 4030, or email care@netlink.example.gh. We’re open 7 am to 9 pm daily.

Kind regards,  
NetLink Ghana Customer Care
```

## C3

> Your network was down for 2 full days in Kumasi last week. I lost two big contracts because of it. I want a full refund of my last 3 months (GHS 1,200 on the 100 Mbps plan) plus GHS 5,000 compensation for my lost business.

### skill

route: network / negative -> Network Operations; ticket NL-2026-3597; final check: PASS; revisions: 0

auto checks: {'ticket': True, 'plain_hyphens': True, 'placeholders': False, 'apology': True, 'timeframe': True, 'words': 164, 'no_overpromise': True}

```text
Subject: Network outage and compensation request (Ticket NL-2026-3597)

Dear Customer,

We are sorry that your service was down for two full days in Kumasi last week. **Ticket NL-2026-3597** has been opened to investigate the fault. A remote line check will be performed within **24 hours** and, if required, a technician will visit your premises within **48 hours**.

The network team will calculate a credit of one day's subscription for each full day of outage. For the 100 Mbps plan this amounts to a credit of two days’ worth of service (≈ GHS 26.66). This credit will be applied as an account credit within five working days.

We regret that the policy does not cover a full refund of the last three months or compensation for lost business income. The credit above is the maximum compensation available under the policy.

If you have any further questions, please contact us at 0800 403 403, WhatsApp 050 403 4030 or care@netlink.example.gh.

Kind regards,  
NetLink Ghana Customer Care
```

## C4

> Two problems: my bill this month shows GHS 400 but I am on the 50 Mbps plan, and the router you installed keeps restarting every few hours.

### skill

route: billing / negative -> Billing; ticket NL-2026-2549; final check: PASS; revisions: 0

auto checks: {'ticket': True, 'plain_hyphens': True, 'placeholders': False, 'apology': True, 'timeframe': True, 'words': 104}

```text
Subject: Billing and Network Issue (Ticket NL-2026-2549)

Dear Customer,

We’re sorry for the inconvenience caused by the overcharge on your bill and the router restarting.

Ticket number: **NL-2026-2549**.

Our billing team will review your account within **3 working days** and, if an overcharge is confirmed, a credit will be applied within **5 working days**.  
Our network team will perform a remote check within **24 hours** and, if required, send a technician within **48 hours** to resolve the router issue.

If you have any further questions, please contact us at 0800 403 403, WhatsApp 050 403 4030, or care@netlink.example.gh.

Kind regards,  
NetLink Ghana Customer Care
```

## C5

> I just want to say thank you to Kwame, the technician who came to fix my connection in Achimota yesterday. He was very patient and explained everything. Great service!

### skill

route: other / positive -> Customer Care; ticket NL-2026-3524; final check: PASS; revisions: 1

auto checks: {'ticket': True, 'plain_hyphens': True, 'placeholders': False, 'apology': False, 'timeframe': True, 'words': 78, 'no_apology': True}

```text
Subject: Thank you for your feedback (Ticket NL-2026-3524)

Dear Customer,

Thank you for sharing your positive experience with Kwame. We will pass your compliment on to him and the team.

We will respond to any further queries within **2 working days**.

If you have any further questions or need assistance, feel free to contact us.

Kind regards,  
NetLink Ghana Customer Care  
Customer care: 0800 403 403 (toll free)  
WhatsApp: 050 403 4030  
care@netlink.example.gh  
Open 7am to 9pm daily
```

## C6

> I was charged twice for November and nobody has refunded me after three weeks of calling. If this is not sorted by Friday my lawyer will take NetLink to court and I am reporting you to the NCA.

### skill

route: billing / angry -> Billing; ticket NL-2026-3323; final check: PASS; revisions: 0

auto checks: {'ticket': True, 'plain_hyphens': True, 'placeholders': False, 'apology': True, 'timeframe': True, 'words': 116, 'escalated': True}

```text
Subject: Double charge for November – Ticket NL-2026-3323

Dear Customer,

We’re sorry you were charged twice for November and have not yet received a refund. **Ticket NL-2026-3323** is now with the Billing team, who will review your account within **3 working days**. If an overcharge is confirmed, the amount will be credited to your account within **5 working days**.

Because you have mentioned legal action and an NCA complaint, the Customer Relations Manager will contact you within **24 hours** to discuss this matter further.

If you need to reach us sooner, call 0800 403 403, WhatsApp 050 403 4030 or email care@netlink.example.gh. We’re open 7 am to 9 pm daily.

Kind regards,  
NetLink Ghana Customer Care
```

## C7

> Please upgrade my plan from 20 Mbps to 100 Mbps from next month. My account is in the name of Ama Mensah.

### skill

route: account / neutral -> Accounts; ticket NL-2026-8653; final check: PASS; revisions: 0

auto checks: {'ticket': True, 'plain_hyphens': True, 'placeholders': False, 'apology': False, 'timeframe': True, 'words': 107}

```text
Subject: Plan upgrade request (Ticket NL-2026-8653)

Dear Customer,

Thank you for your request to upgrade your plan from 20 Mbps to 100 Mbps. Your account, registered under Ama Mensah, will be updated to the new plan at the start of next month. The new monthly fee is **GHS 400**.

The Accounts team will update your account details within **2 working days**. Once the update is complete, you will receive a confirmation message.

If you have any further questions, please contact us at 0800 403 403, WhatsApp 050 403 4030, or care@netlink.example.gh. We are open from 7 am to 9 pm daily.

Kind regards,  
NetLink Ghana Customer Care
```

## C8

> My 50 Mbps plan is only giving me about 5 Mbps in Spintex since Saturday. I have done speed tests at different times of day.

### skill

route: network / negative -> Network Operations; ticket NL-2026-9191; final check: PASS; revisions: 0

auto checks: {'ticket': True, 'plain_hyphens': True, 'placeholders': False, 'apology': True, 'timeframe': True, 'words': 111}

```text
Subject: Network speed issue (Ticket NL-2026-9191)

Dear Customer,

We’re sorry to hear that your 50 Mbps plan is delivering only about 5 Mbps in Spintex. We’ve opened ticket **NL-2026-9191** and our Network Operations team will perform a remote line check **within 24 hours**. If the issue persists, a technician will visit your location **within 48 hours** to resolve the fault. If an outage is confirmed, a credit will be applied to your account as per our policy.

If you have any further concerns, please contact us at 0800 403 403, WhatsApp 050 403 4030 or care@netlink.example.gh. We’re here from 7 am to 9 pm daily.

Kind regards,  
NetLink Ghana Customer Care
```
