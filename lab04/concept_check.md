# Lab 4: Defined Workflows and Reusable Agent Skills (SKILL.md): Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. A bank wants every loan enquiry classified as personal, business or mortgage and answered by a specialist template. Which pattern is this? Workflow or agent?

_Your answer:_

**Routing**, and it is a **workflow**. A classifier sends each enquiry down one of three fixed paths, and each path uses its own specialist template. The designer decides the steps and the possible paths in advance; the model only fills in each step (pick the label, write the reply). Nothing here needs the model to choose what to do next, so a workflow is cheaper, more predictable and easier to test and audit, which matters for a bank.

## Q2. Name the five workflow patterns and give a one-line Ghanaian business example of each.

_Your answer:_

| Pattern | Ghanaian business example |
|---|---|
| **Prompt chaining** | A Kumasi shop owner's product description is drafted in English, then a second call translates it into Twi for a WhatsApp status. |
| **Routing** | A mobile money support line sends each message to the reversal, PIN-reset or fraud team depending on its classification. |
| **Parallelisation** | A cocoa buying company checks a farmer's ID, past deliveries and loan balance at the same time, then combines the results before paying. |
| **Orchestrator–worker** | A wedding planner in Accra gives "plan a 200-guest wedding" to an orchestrator that splits it into venue, catering, decor and transport tasks for workers. |
| **Evaluator–optimizer** | A radio station's ad script is written by one call and checked by another against the NCA advertising rules, then revised until it passes (max 2 rounds). |

## Q3. Why is the `description` field the most important line in a SKILL.md?

_Your answer:_

Because it is the only part the system reads when deciding **whether to load the skill at all**. A system with many skills does not read every SKILL.md in full; it compares the task with each skill's name and description and loads only the ones that match. If the description is vague, the skill is not loaded when it should be (and all the good instructions inside are never used), or it is loaded for the wrong tasks. So it must say clearly **what** the skill does and **when** to use it, like "Drafts replies to NetLink Ghana customer complaints. Use when a complaint has been classified and needs a customer reply."

## Q4. Should "look up a customer's balance" be a skill or a tool? Why?

_Your answer:_

A **tool**. Looking up a balance means fetching live data from a system (a database or API), and only code can do that: the model cannot know a balance from instructions. A skill packages know-how about how to do a kind of task well (steps, format, rules, examples); it does not give the model new access to data. A skill could tell the model *when* to call the balance tool and how to present the result (for example, "never read out the full account number"), but the lookup itself is a tool.
