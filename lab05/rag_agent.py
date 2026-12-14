"""Lab 5, Steps 3 and 4 (and Part C memory): a clinic help-desk agent that answers only from the
clinic documents, cites its sources and refuses when the answer is not there.

    python lab05/rag_agent.py --retrieve "What time does the lab open on Saturday?"   # Step 3
    python lab05/rag_agent.py --demo                 # scripted conversation: cited answer, follow-up, refusal
    python lab05/rag_agent.py --user ama             # chat; /language <name> saves a preference, /quit ends
    python lab05/rag_agent.py --test --out lab05/evidence/raw_size500.md   # Step 5: the ten test questions

Run ingest.py first. Beliefs come from three places, and each one is a separate part of the prompt:
retrieved chunks (CONTEXT), the conversation so far (HISTORY, short-term memory) and memory.json
(USER PREFERENCE, long-term memory).
"""
import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # before importing litellm, so LITELLM_LOCAL_MODEL_COST_MAP takes effect
import chromadb  # noqa: E402
import litellm  # noqa: E402
from litellm import completion  # noqa: E402

litellm.suppress_debug_info = True
sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows console safety
MODEL = os.getenv("LLM_MODEL")
HERE = Path(__file__).resolve().parent
MEMORY = HERE / "memory.json"
QUESTIONS = HERE / "tests" / "questions.md"
REFUSAL = "I don't have that information. Please call the clinic."
ALLOWED_PREFERENCES = {"preferred_language"}  # the only thing long-term memory may hold

col = chromadb.PersistentClient(path=str(HERE / "db")).get_or_create_collection("clinic")
usage = {"calls": 0, "prompt_tokens": 0, "completion_tokens": 0}


# ---- model call ---------------------------------------------------------------------------------

def llm(messages: list[dict], retries: int = 5) -> str:
    """One model call. Retries on free-tier rate limits and on empty replies."""
    for attempt in range(retries):
        try:
            r = completion(model=MODEL, temperature=0, messages=messages)
            usage["calls"] += 1
            usage["prompt_tokens"] += r.usage.prompt_tokens
            usage["completion_tokens"] += r.usage.completion_tokens
            text = (r.choices[0].message.content or "").strip()
            if text or attempt == retries - 1:
                return text
        except Exception as e:  # noqa: BLE001
            if "RateLimit" in e.__class__.__name__ and attempt < retries - 1:
                m = re.search(r"try again in ([\d.]+)(m?s)", str(e))
                wait = float(m.group(1)) / (1000 if m and m.group(2) == "ms" else 1) if m else 10
                time.sleep(wait + 2)
                continue
            raise
    return ""


# ---- Step 3: retrieve ---------------------------------------------------------------------------

def retrieve(question: str, k: int = 4) -> list[dict]:
    """Embed the question and return the k nearest chunks with their source and distance
    (smaller distance = more similar)."""
    res = col.query(query_texts=[question], n_results=k)
    return [{"text": t, "source": m["source"], "distance": round(d, 3)}
            for t, m, d in zip(res["documents"][0], res["metadatas"][0], res["distances"][0])]


# ---- Step 4: rewrite, then answer from context ----------------------------------------------------

REWRITE_PROMPT = """Rewrite the user's latest question as one standalone question that can be
understood without the conversation. Use the conversation only to fill in what the latest question
leaves out (for example the department or the day). Do not answer it. Do not add facts.
If it is already standalone, return it unchanged. Reply with the question only."""

ANSWER_PROMPT = f"""You are the help desk of Asempa Community Clinic. You answer patients' questions
using ONLY the CONTEXT below, which comes from the clinic's own documents.

Rules:
1. Use only facts stated in the CONTEXT. Do not use outside knowledge and do not guess.
2. After each fact, cite the source file it came from in plain square brackets, for example [opening_hours.md].
3. If the CONTEXT does not contain the answer, reply exactly: "{REFUSAL}" and nothing else.
   If it answers only part of the question, answer that part with citations and say the clinic
   should be called for the rest.
4. Use HISTORY only to understand what the patient is asking about, never as a source of facts.
5. Be short and clear: at most 4 sentences. No medical advice beyond what the CONTEXT says.
6. Follow the USER PREFERENCE (for example the reply language) if one is given; keep the citations."""


def rewrite(question: str, history: list[dict]) -> str:
    """Turn a follow-up such as "What about Sunday?" into a standalone question."""
    if not history:
        return question
    convo = "\n".join(f"{h['role']}: {h['content']}" for h in history[-6:])
    out = llm([{"role": "system", "content": REWRITE_PROMPT},
               {"role": "user", "content": f"Conversation:\n{convo}\n\nLatest question: {question}"}])
    return out.strip().strip('"') or question


def answer(question: str, history: list[dict], preference: dict | None = None, k: int = 4) -> dict:
    """Rewrite, retrieve, generate. Returns the answer with everything needed to inspect it."""
    standalone = rewrite(question, history)
    chunks = retrieve(standalone, k)
    context = "\n\n".join(f"[{c['source']}]\n{c['text']}" for c in chunks)
    convo = "\n".join(f"{h['role']}: {h['content']}" for h in history[-6:]) or "(none)"
    pref = ", ".join(f"{k_}: {v}" for k_, v in (preference or {}).items()) or "(none)"
    reply = llm([{"role": "system", "content": ANSWER_PROMPT},
                 {"role": "user", "content": f"CONTEXT:\n{context}\n\nHISTORY:\n{convo}\n\n"
                                             f"USER PREFERENCE: {pref}\n\nQUESTION: {standalone}"}])
    return {"question": question, "standalone": standalone, "chunks": chunks, "answer": reply,
            "cited": sorted(set(re.findall(r"[\[【]([\w.-]+\.(?:md|txt))[\]】]", reply)))}


# ---- Part C: long-term memory --------------------------------------------------------------------

def load_memory() -> dict:
    return json.loads(MEMORY.read_text(encoding="utf-8")) if MEMORY.exists() else {"users": {}}


def save_preference(user: str, key: str, value: str) -> None:
    """Store one preference for a user. Anything other than the allowed keys is refused."""
    if key not in ALLOWED_PREFERENCES:
        raise ValueError(f"Not allowed to store {key!r} (see notes.md)")
    mem = load_memory()
    mem["users"].setdefault(user, {})[key] = value
    MEMORY.write_text(json.dumps(mem, indent=2) + "\n", encoding="utf-8")


# ---- command-line modes ----------------------------------------------------------------------------

def show(turn: dict) -> None:
    if turn["standalone"] != turn["question"]:
        print(f"  (rewritten: {turn['standalone']})")
    for c in turn["chunks"]:
        print(f"  [retrieved] {c['source']} d={c['distance']}")
    print(f"Agent: {turn['answer']}\n")


def chat(user: str) -> None:
    pref = load_memory()["users"].get(user, {})
    print(f"Clinic help desk (user {user}, preference {pref or 'none'}). /language <name> to save, /quit to end.")
    history: list[dict] = []
    while (q := input("You: ").strip()) not in ("/quit", ""):
        if q.startswith("/language "):
            save_preference(user, "preferred_language", q.split(maxsplit=1)[1])
            pref = load_memory()["users"][user]
            print(f"Saved. Preference now {pref}\n")
            continue
        turn = answer(q, history, pref)
        show(turn)
        history += [{"role": "user", "content": q}, {"role": "assistant", "content": turn["answer"]}]


def demo(user: str) -> None:
    """Checkpoint evidence: a cited answer, a follow-up that needs rewriting, and a refusal."""
    pref = load_memory()["users"].get(user, {})
    print(f"User {user}, preference loaded from memory.json: {pref or 'none'}\n")
    history: list[dict] = []
    for q in ["What time does the lab open on Saturday?", "What about Sunday?",
              "And the pharmacy?", "Do you have a dentist?"]:
        print(f"You: {q}")
        turn = answer(q, history, pref)
        show(turn)
        history += [{"role": "user", "content": q}, {"role": "assistant", "content": turn["answer"]}]
        time.sleep(3)


def run_tests(out: Path | None, k: int) -> None:
    """Ask each test question in a fresh conversation and write the raw results as markdown."""
    rows = [l for l in QUESTIONS.read_text(encoding="utf-8").splitlines() if re.match(r"\|\s*\d+\s*\|", l)]
    meta = col.metadata or {}
    lines = [f"# Raw results: chunk size {meta.get('size', '?')}, overlap {meta.get('overlap', '?')}, k={k}",
             f"Model: `{MODEL}`. Generated by `rag_agent.py --test`.", ""]
    for row in rows:
        num, q = [c.strip() for c in row.strip("|").split("|")][:2]
        turn = answer(q, [], None, k)
        print(f"Q{num}: {q}\n  -> {turn['answer']}\n")
        lines += [f"## Q{num}. {q}", "",
                  "Retrieved: " + ", ".join(f"{c['source']} ({c['distance']})" for c in turn["chunks"]), "",
                  f"Cited: {', '.join(turn['cited']) or '(none)'}", "", f"> {turn['answer']}".replace("\n", "\n> "), ""]
        time.sleep(4)  # free tier: tokens per minute
    lines.append(f"Model calls: {usage['calls']}, prompt tokens: {usage['prompt_tokens']}, "
                 f"completion tokens: {usage['completion_tokens']}")
    if out:
        out.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"Wrote {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--retrieve", metavar="QUESTION")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--user", default="ama")
    ap.add_argument("-k", type=int, default=4)  # k=3 missed the "not provided" chunk (results.md, Q5)
    args = ap.parse_args()
    if col.count() == 0:
        sys.exit("The vector store is empty: run python lab05/ingest.py first.")
    if args.retrieve:
        for i, c in enumerate(retrieve(args.retrieve, args.k), 1):
            print(f"--- {i}. {c['source']}  distance {c['distance']}\n{c['text']}\n")
    elif args.demo:
        demo(args.user)
    elif args.test:
        run_tests(args.out, args.k)
    else:
        chat(args.user)
