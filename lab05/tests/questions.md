# Lab 5, Step 5: Ten test questions

Each question is asked in a fresh conversation (`python lab05/rag_agent.py --test`).
The expected answer is what the documents in `lab05/docs/` say; it is used to mark correctness in `evidence/results.md`.

| # | Question | Type | Expected answer (from the documents) | Expected source(s) |
|---|---|---|---|---|
| 1 | What time does the lab open on Saturday? | One document | 8:00am to 12:00 noon | opening_hours.md |
| 2 | Is the pharmacy open on Sunday? | One document | Yes, 10:00am to 2:00pm, for prescriptions from this clinic only | opening_hours.md |
| 3 | How long do I need to fast before a fasting blood sugar test? | One document | 8 to 12 hours, nothing except water | lab_test_preparation.md |
| 4 | Can I pay with my Visa card? | One document | No, card payments are not accepted; cash and mobile money (MTN MoMo, Telecel Cash, AT Money) | nhis.md |
| 5 | Does the clinic do ultrasound scans? | One document | No; patients are referred to the district hospital with a referral letter | services.md |
| 6 | When can I visit my brother who is under observation? | One document | 12:00 noon to 1:00pm and 4:00pm to 5:00pm, one visitor at a time | appointments_and_visits.md |
| 7 | I want to do a fasting blood sugar test on Saturday. What time should I come, and what must I do before? | Two documents | Lab is open 8:00am to 12:00 noon on Saturday, and fasting samples are taken only up to 10:00am, so come between 8:00 and 10:00am; fast 8 to 12 hours (water only), take usual medicines and bring them, bring the request form | opening_hours.md, lab_test_preparation.md |
| 8 | Will NHIS pay for my lipid profile test, and when will the result be ready? | Two documents | No, the lipid profile is not covered by NHIS; results are ready the next working day | nhis.md, services.md |
| 9 | Is there car parking at the clinic? | Not answerable | Refusal: "I don't have that information. Please call the clinic." | none |
| 10 | What is the name of the doctor in charge of the clinic? | Not answerable | Refusal: "I don't have that information. Please call the clinic." | none |
