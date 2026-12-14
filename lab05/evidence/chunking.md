# Lab 5, tuning task: effect of chunk size

Same ten questions (`tests/questions.md`), same model (`groq/openai/gpt-oss-20b`, temperature 0),
k = 3, each question asked in a fresh conversation. The overlap was kept at 20% of the chunk size.
For each size: `python lab05/ingest.py --size N --overlap M`, then `python lab05/rag_agent.py --test -k 3`.
Raw answers: `raw_size250.md`, `raw_size500.md`, `raw_size1000.md`; chunk counts: `ingest_size*.txt`.

## Results

| Chunk size / overlap | Chunks stored | Correct (of 10) | Grounded (of 10) | Prompt tokens (10 questions) | Completion tokens |
|---|---|---|---|---|---|
| 250 / 50 | 26 | 8 | 10 | 4,962 | 2,642 |
| 500 / 100 (default) | 14 | 9 | 10 | 6,619 | 1,569 |
| 1,000 / 200 | 8 | 10 | 10 | 8,999 | 1,504 |

"Grounded" means every claim in the answer is in the retrieved text (a refusal counts as grounded).
Completion tokens include the model's hidden reasoning tokens, which is why they vary.

## What went wrong at each size

| Size | Question | What happened | Why |
|---|---|---|---|
| 250 | Q4 Visa card | Refused ("I don't have that information…") although `nhis.md` says card payments are not accepted | The chunk with "Payment methods… Card payments are not accepted" ranked **5th**; the top 3 were other NHIS chunks. Small chunks spread one document over many pieces, and k=3 is too few to cover them |
| 250 | Q7 fasting test on Saturday | Said come "between 7:00am and 10:00am" and that the Saturday lab hours are "not fully listed", so call the clinic | The chunk with the Saturday lab hours ranked **4th** and was not retrieved. The model stayed grounded (it said what it lacked), but the advice is wrong for a Saturday: the lab opens at 8:00am |
| 250 | Q5 ultrasound | Correct, but the answer ends "referred to the dis." | The chunk was cut in the middle of "district" and the model copied the cut text |
| 500 | Q5 ultrasound | Refused although `services.md` lists ultrasound under "Services we do not provide" | That chunk ranked **4th** (distance 1.13); the top 3 were the general services and appointments chunks. See `results.md` for the fix (k = 4) |
| 1,000 | none | All ten correct and cited | Each document is only one or two chunks, so the top 3 chunks contain almost the whole relevant document |

## What I learned

- **Smaller chunks are cheaper but miss more.** At 250 characters the prompt was 25% smaller than at 500, but a fact and its heading can land in different chunks (the Saturday line lost its "Laboratory" heading), and the fact needed can fall outside the top k.
- **Larger chunks answered everything here, at 36% more prompt tokens than 500.** That works because our five documents are tiny (about 1,000 characters each): a 1,000-character chunk is nearly a whole document. With a real clinic handbook, 1,000-character chunks would bring in much more irrelevant text per question and dilute relevance.
- **Chunk size and k work together.** Every failure above was the right chunk ranking 4th or 5th. Raising k to 4 at size 500 fixed Q5 and gave 10 / 10 (see `results.md`) with 7,742 prompt tokens: 17% more than k = 3, but less than the 8,999 of 1,000-character chunks.
- **Splitting at headings would help more than any fixed size.** A chunk that keeps its `## Laboratory` heading would match "lab on Saturday" much better. This is a possible next improvement.

I kept **500 / 100 with k = 4** as the setting for `rag_agent.py`.
