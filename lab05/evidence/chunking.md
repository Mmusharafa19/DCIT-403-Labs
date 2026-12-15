# Lab 5, tuning task: effect of chunk size

Only the chunk size changes. Everything else is the same in all three runs: the overlap
(100 characters), k = 3, the prompt in `rag_agent.py`, the ten questions in `tests/questions.md`
and the model (`groq/openai/gpt-oss-20b`, temperature 0). Each question is asked in a fresh conversation.

For each size: `python lab05/ingest.py --size N --overlap 100`, then `python lab05/rag_agent.py --test -k 3`.
Raw answers with retrieved chunks and distances: `raw_size250_ov100.md`, `raw_size500_ov100_k3.md`,
`raw_size1000_ov100.md`. Chunk counts: `ingest_size250_ov100.txt`, `ingest_size500.txt`, `ingest_size1000_ov100.txt`.

## Results

| Chunk size | Chunks stored | Correct (of 10) | Grounded (of 10) | Prompt tokens (10 questions) | Completion tokens |
|---|---|---|---|---|---|
| 250 | 34 | 9 (Q8 half answered) | 10 | 5,205 | 2,123 |
| 500 (default) | 14 | 9 (Q5 wrongly refused) | 10 | 6,629 | 1,487 |
| 1,000 | 8 | 10 | 10 | 8,722 | 1,367 |

"Grounded" means every claim in the answer is in the retrieved text (a refusal counts as grounded).
Completion tokens include the model's hidden reasoning tokens, which is why they vary.

## What went wrong at each size

| Size | Question | What happened | Why |
|---|---|---|---|
| 250 | Q8 NHIS and lipid profile | Said correctly that NHIS does not cover it, but for the result time said "please call the clinic" | All three retrieved chunks were about NHIS and test preparation; the `services.md` chunk with "lipid profile results are ready the next working day" was not in the top 3. The model stayed grounded and said what it lacked, but the answer is incomplete. A two-document question needs chunks from both documents, and small chunks from one document filled all three places |
| 500 | Q5 ultrasound | Refused ("I don't have that information…") although `services.md` lists ultrasound under "Services we do not provide" | That chunk ranked **4th** (distance 1.13); the top 3 were the general services and appointments chunks. The fix (k = 4) is in `results.md` |
| 1,000 | none | All ten correct and cited | Each document is only one or two chunks, so the top 3 chunks contain almost the whole relevant document |

## What I learned

- **Smaller chunks are cheaper per question but can miss half of a two-part question.** At 250 characters the prompt was 21% smaller than at 500, and single facts were found well (Q4 and Q5 were right, and Q6 even added "one visitor at a time"). But Q8 needs two documents, and the three small chunks all came from one of them.
- **Larger chunks answered everything here, at 32% more prompt tokens than 500.** That works because our five documents are tiny (about 1,000 characters each): a 1,000-character chunk is nearly a whole document. With a real clinic handbook, 1,000-character chunks would bring much more irrelevant text into every prompt and dilute relevance.
- **Every failure was a retrieval miss, not the model ignoring the text.** In both failures the right chunk existed but was not in the top k, and the model correctly refused or said what it lacked. So chunk size and k work together: raising k to 4 at size 500 fixed Q5 and gave 10 / 10 (see `results.md`) with 7,742 prompt tokens, less than the 8,722 of 1,000-character chunks.
- **Splitting at headings would likely help more than any fixed size.** With fixed sizes, a fact can lose its heading: at size 500 one chunk starts "Saturday: 8:00am to 12:00 noon" without the "## Laboratory" heading above it (`retrieve_saturday.txt`). This is a possible next improvement.

I kept **500 / 100 with k = 4** as the setting for `rag_agent.py`.

## A relevance threshold would not work on this data (stretch task idea)

A threshold refuses without calling the model when the best chunk's distance is too large. In the size-500
runs the best distance for an **answerable** question (Q4, Visa card: 1.594) is larger than for an
**unanswerable** one (Q10, doctor in charge: 0.889). Any threshold strict enough to refuse Q10 would also refuse
Q4. "Visa card" shares few words with "Card payments are not accepted", while "doctor in charge" is close to
text about doctors and nurses in charge. Distance measures similar wording, not whether the answer is there.

## Note on an earlier run

My first tuning run changed the overlap together with the chunk size (250/50 and 1,000/200; files
`raw_size250.md`, `raw_size1000.md`). With two settings changing at once, I could not say which one caused a
difference, so I re-ran with the overlap fixed at 100 (the tables above). In that first run, 250/50 scored 8 / 10:
Q4 was wrongly refused and Q7 gave 7:00am for Saturday, because the answer chunks ranked 5th and 4th. With the
overlap kept at 100, both were answered correctly. So the larger overlap also mattered at small chunk sizes.
