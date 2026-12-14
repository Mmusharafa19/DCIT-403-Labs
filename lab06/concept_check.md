# Lab 6: Prometheus System Specification for AI Agents: Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. Name the three Prometheus phases and one artefact from each.

_Your answer:_

| Phase | What it decides | One artefact |
|---|---|---|
| **System specification** | What the system must do | The **goal hierarchy** (also scenarios and the percept/action/data interface) |
| **Architectural design** | Which agents there are and how they interact | The **interaction diagram** (AUML), or the system overview diagram |
| **Detailed design** | What happens inside each agent | The **plan descriptors** (also capability diagrams) |

## Q2. Rewrite "Booking screen" as a goal.

_Your answer:_

**"Patient has a confirmed appointment."** A goal is an outcome in the world, not a screen or a
function. The booking screen is only one possible way to reach that outcome; a chat agent, an SMS
or a receptionist could reach the same goal.

## Q3. Which question do you ask to move down a goal hierarchy, and which to move up?

_Your answer:_

- **Down: "How will this be achieved?"** For example, how does the patient get a confirmed appointment? The patient is identified, a suitable slot is found, and the slot is reserved with their consent.
- **Up: "Why is this needed?"** For example, why check doctor availability? So the slot we offer really exists, which is needed for a confirmed appointment. A goal that has no good answer to "why?" does not belong in the hierarchy.

## Q4. Why must "patient mentions chest pain" appear as a scenario, not just a rule in the prompt?

_Your answer:_

A rule in the prompt is only a request to the model; nothing shows that the system actually obeys
it. Writing it as a scenario does three things:

1. **It makes the design complete.** Writing the steps shows that the system needs real actions for this case (`direct_to_emergency`, `hand_off_to_nurse`), a list of emergency symptoms, and a safety log. A one-line prompt rule leaves all of that out.
2. **It brings out the variations.** The patient insists on booking, the symptom is for someone else, the mention is vague or old, or the nurse hand-off fails. Most failures happen in these cases, and a prompt rule never makes us think about them.
3. **It becomes a test.** The scenario gives an expected trace (the emergency message is sent and `book_appointment` is never called), which we can check every time the prompt or model changes. Chest pain can be life-threatening, so this behaviour must be tested, not just hoped for.
