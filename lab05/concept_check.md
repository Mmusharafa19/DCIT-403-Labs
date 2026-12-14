# Lab 5: Beliefs and Memory: Retrieval (RAG): Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. Name the three sources of an LLM agent's beliefs and say which one can be wrong without anyone noticing.

_Your answer:_

1. **Training data**: what the model learned before it was released (fixed in its weights).
2. **The current conversation** (short-term memory): what the user and the agent have said in this session.
3. **Retrieval and stored memory** (long-term memory): document chunks looked up for this question, and facts saved from earlier sessions (our `memory.json`).

The **training data** can be wrong without anyone noticing. It may be out of date (the clinic changed its hours) or never have known the fact at all, and the model still answers fluently and confidently. Nothing in the prompt shows where the belief came from, so there is no source to check. Retrieved chunks, by contrast, come with a source file we can cite and check.

## Q2. Why do we use overlap when splitting text into chunks?

_Your answer:_

So that information sitting on a chunk boundary is not cut in half. Without overlap, a sentence such
as "Saturday: 8:00am to 12:00 noon" could end up as "Saturday: 8:00am" in one chunk and "to 12:00 noon"
in the next, and neither chunk would answer the question. With 100 characters of overlap, the end of
each chunk is repeated at the start of the next, so a short sentence near the boundary appears whole
in at least one chunk. The cost is some repeated text (more chunks to store and embed).

## Q3. The agent answers "The lab opens at 7am on Saturday" but no document says so. What is this failure called, and name two ways to reduce it.

_Your answer:_

It is a **hallucination**: the answer is **ungrounded** (not supported by the retrieved text).
Here it is a plausible mix-up: the documents say 7:00am for weekdays and 8:00am for Saturday.

Ways to reduce it:

1. **Grounding rules in the prompt**: answer only from the context, cite the source file for each fact, and reply with a fixed refusal ("I don't have that information. Please call the clinic.") when the context does not contain the answer.
2. **Better retrieval**: make sure the right chunk is retrieved (chunk size, overlap, k, rewriting follow-ups into standalone questions), and add a relevance threshold so that when nothing close enough is found the agent refuses without calling the model.
3. **Test for grounding**: keep a test set with unanswerable questions and check each answer's claims against the cited source (as in `evidence/results.md`).

## Q4. Why must "What about Sunday?" be rewritten before retrieval?

_Your answer:_

Retrieval embeds only the text it is given, and it has no memory of the conversation. "What about
Sunday?" does not say *what* (the lab? the pharmacy?) or *which information* (opening times), so its
vector is close to any chunk that mentions Sunday, or to nothing in particular. The agent first
rewrites it with the history into a standalone question, "What time does the lab open on Sunday?".
That question carries the department and the topic, so it retrieves the lab opening-hours chunk.
