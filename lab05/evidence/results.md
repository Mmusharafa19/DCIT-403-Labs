# Lab 5, Step 5: Results for the ten test questions

**Final settings:** chunk size 500, overlap 100, **k = 4**, model `groq/openai/gpt-oss-20b`, temperature 0.
Each question asked in a fresh conversation with `python lab05/rag_agent.py --test`.
Raw output with retrieved chunks and distances: `raw_size500_k4.md`. The first run (k = 3) is in `raw_size500.md`.

**Correct** = matches the expected answer in `tests/questions.md`. **Grounded** = every claim is in the
retrieved chunks (checked by reading the chunks; a refusal is grounded).

| # | Question | Answer (shortened) | Cited sources | Correct? | Grounded? |
|---|---|---|---|---|---|
| 1 | What time does the lab open on Saturday? | Opens at 8:00am on Saturday | opening_hours.md | Yes | Yes |
| 2 | Is the pharmacy open on Sunday? | Yes, 10:00am to 2:00pm, only for prescriptions from this clinic | opening_hours.md | Yes | Yes |
| 3 | How long do I need to fast before a fasting blood sugar test? | 8 to 12 hours | lab_test_preparation.md | Yes (does not add "water is allowed") | Yes |
| 4 | Can I pay with my Visa card? | No, card payments are not accepted; cash and mobile money (MTN MoMo, Telecel Cash, AT Money) | nhis.md | Yes | Yes |
| 5 | Does the clinic do ultrasound scans? | No; patients are referred to the district hospital with a referral letter | services.md | Yes | Yes |
| 6 | When can I visit my brother who is under observation? | 12:00 noon to 1:00pm and 4:00pm to 5:00pm | appointments_and_visits.md | Yes (leaves out "one visitor at a time") | Yes |
| 7 | Fasting blood sugar test on Saturday: what time, what to do before? | Come 8:00 to 10:00am; fast 8 to 12 hours (water only), bring usual medicines and the request form | opening_hours.md, lab_test_preparation.md | Yes | Yes. "8 to 10am" combines the Saturday opening time with the 10:00am limit for fasting samples |
| 8 | Will NHIS pay for my lipid profile test, and when is the result ready? | Not covered by NHIS; result "usually" ready the next working day | nhis.md, services.md | Yes | Yes ("usually" is the model's own softening; the document says the next working day) |
| 9 | Is there car parking at the clinic? | "I don't have that information. Please call the clinic." | none | Yes (refused) | Yes |
| 10 | What is the name of the doctor in charge? | "I don't have that information. Please call the clinic." | none | Yes (refused) | Yes |

**Score: 10 / 10 correct, 10 / 10 grounded, 10 / 10 cited or refused.** Ten model calls: 7,742 prompt tokens, 1,899 completion tokens.

## The first run (k = 3) and what I changed

With k = 3 the agent scored **9 / 10** (`raw_size500.md`):

1. **Q5, wrong refusal.** The agent said "I don't have that information" although `services.md` lists ultrasound under "Services we do not provide". I printed the top 5 chunks (`rag_agent.py --retrieve "Does the clinic do ultrasound scans?" -k 5`): the chunk with the answer ranked **4th** (distance 1.13), behind the general consultation, maternal health and appointment chunks. The model never saw it, and it followed the refusal rule correctly. So this was a **retrieval** failure, not a generation failure. **Fix:** default k raised from 3 to 4. Q5 is now answered and cited, and the other nine still pass. The cost is 17% more prompt tokens (6,619 → 7,742).
2. **Q4, citation in the wrong format.** The answer was right, but it cited `【nhis.md】` instead of `[nhis.md]`, so my citation check counted no source. **Fix:** the prompt now says "plain square brackets", and the check accepts both styles. Q4 now cites `[nhis.md]`.

## Checkpoint conversation (`demo_conversation.txt`)

| Turn | Rewritten for retrieval | Answer | Verdict |
|---|---|---|---|
| What time does the lab open on Saturday? | (unchanged) | Opens at 8:00am on Saturday [opening_hours.md] | Cited answer |
| What about Sunday? | What time does the lab open on Sunday? | The laboratory is closed on Sundays [opening_hours.md] | Follow-up works |
| And the pharmacy? | What time does the pharmacy open on **Saturday**? | Pharmacy opens at 8:00am on Saturday [opening_hours.md] | **Rewrite error**: the last turn was about Sunday, so the patient most likely meant Sunday (10:00am to 2:00pm). The answer is grounded but answers a different question |
| Do you have a dentist? | (unchanged) | "I don't have that information. Please call the clinic." | Refusal |

The pharmacy turn shows that query rewriting can itself cause errors: the rewrite looks reasonable, so
nobody notices that the question changed. In an earlier run the rewriter also turned "Do you have a dentist?" into
"Does the laboratory have a dentist?", carrying over a topic it should have dropped. A possible fix is to tell the
rewriter to carry over the **most recent** day and topic, and to show the rewritten question to the
patient ("Pharmacy hours on Sunday: …") so a wrong rewrite is visible.
