"""Lab 4, Steps 1-4: the NetLink Ghana complaint workflow in LangGraph.

    python lab04/workflow.py                 # the three sample complaints (skill on)
    python lab04/workflow.py --no-skill      # same, baseline without the skill
    python lab04/workflow.py --weak          # weakened draft prompt: forces check FAIL -> revise
    python lab04/workflow.py "complaint..."  # one complaint

Patterns (see the graph in evidence/graph.md):
  parallelisation   classify and sentiment both start from START, join waits for both
  routing           join -> billing | network | account | other
  prompt chaining   team node -> draft -> check
  evaluator-optimizer  check -FAIL-> revise -> check (capped at MAX_REVISIONS)
"""
import operator
import os
import re
import sys
import time
import zlib
from datetime import date
from pathlib import Path
from typing import Annotated, TypedDict

from dotenv import load_dotenv

load_dotenv()  # before importing litellm, so LITELLM_LOCAL_MODEL_COST_MAP from .env applies

import litellm  # noqa: E402
from langgraph.graph import END, START, StateGraph  # noqa: E402
from litellm import completion  # noqa: E402

litellm.suppress_debug_info = True
sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows console safety
HERE = Path(__file__).resolve().parent
MODEL = os.getenv("LLM_MODEL")
SKILL_DIR = HERE / "skills" / "complaint-reply"

USE_SKILL = True      # switch off (or pass --no-skill) for the baseline
WEAK_DRAFT = False    # switch on (or pass --weak) to force a check failure
MAX_REVISIONS = 1     # cap on the evaluator-optimizer loop

CATEGORIES = ["billing", "network", "account", "other"]
SENTIMENTS = ["positive", "neutral", "negative", "angry"]


class State(TypedDict, total=False):
    complaint: str
    ticket: str
    category: str
    sentiment: str
    team: str
    next_steps: str
    reply: str
    verdict: str
    revisions: int
    trail: Annotated[list[str], operator.add]  # draft/check/revise history, appended by each node


def llm(system: str, user: str, retries: int = 5) -> str:
    """One model call. Retries on free-tier rate limits and on empty replies
    (gpt-oss occasionally returns no content at all)."""
    for attempt in range(retries):
        try:
            r = completion(model=MODEL, temperature=0, messages=[
                {"role": "system", "content": system}, {"role": "user", "content": user}])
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


def pick(text: str, options: list[str], default: str) -> str:
    """Map a model answer onto one allowed label (first label mentioned wins)."""
    t = text.lower()
    hits = [(t.find(o), o) for o in options if o in t]
    return min(hits)[1] if hits else default


def make_ticket(complaint: str) -> str:
    """Deterministic fictional ticket number: NL-YYYY-NNNN. The code, not the model, issues it."""
    return f"NL-{date.today().year}-{zlib.crc32(complaint.encode()) % 10000:04d}"


# ------------------------------------------------------------------ Step 1: first nodes

def classify(state: State) -> State:
    out = llm(
        "You classify customer complaints for NetLink Ghana, an internet service provider.\n"
        "Categories:\n"
        "- billing: charges, prices, payments, refunds, invoices\n"
        "- network: internet down, slow, dropping, coverage, outages\n"
        "- account: change of address, phone number, name, plan, relocation, login\n"
        "- other: anything else (praise, general questions, staff conduct, sales)\n"
        "If a message has several issues, choose the one the customer is most upset about.\n"
        "Answer with exactly one word: billing, network, account or other.",
        state["complaint"])
    return {"category": pick(out, CATEGORIES, "other")}


def sentiment(state: State) -> State:
    out = llm(
        "Rate the sentiment of this customer message. Answer with exactly one word: "
        "positive, neutral, negative or angry. Use angry for insults, shouting, "
        "threats or strong hostility.",
        state["complaint"])
    return {"sentiment": pick(out, SENTIMENTS, "neutral")}


# ------------------------------------------------------------------ Step 2: team nodes (routing)

def billing(state: State) -> State:
    return {"team": "Billing", "next_steps": "Billing team reviews the account within 3 working "
            "days; a confirmed overcharge is refunded as account credit within 5 working days."}


def network(state: State) -> State:
    return {"team": "Network Operations", "next_steps": "Remote line check within 24 hours; "
            "technician visit within 48 hours if needed."}


def account(state: State) -> State:
    return {"team": "Accounts", "next_steps": "Account details updated within 2 working days; "
            "relocation installed within 5 working days of the site survey."}


def other(state: State) -> State:
    return {"team": "Customer Care", "next_steps": "Customer Care responds within 2 working days."}


# ------------------------------------------------------------------ Steps 3-4: draft, check, revise

def load_skill() -> str:
    skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    policy = (SKILL_DIR / "references" / "policy.md").read_text(encoding="utf-8")
    return ("You are a NetLink Ghana customer care agent. Follow this skill exactly.\n\n"
            f"{skill}\n\n=== references/policy.md ===\n{policy}")


BASELINE_SYSTEM = ("You are a customer care agent for NetLink Ghana, an internet service "
                   "provider. Write a reply to the customer's complaint.")
WEAK_SYSTEM = "Reply to the customer in one short, friendly sentence. Nothing else."


def case_text(state: State) -> str:
    return (f"Complaint: {state['complaint']}\nCategory: {state['category']}\n"
            f"Sentiment: {state['sentiment']}\nTeam: {state['team']}\n"
            f"Next steps: {state['next_steps']}\nTicket: {state['ticket']}")


def draft(state: State) -> State:
    system = WEAK_SYSTEM if WEAK_DRAFT else load_skill() if USE_SKILL else BASELINE_SYSTEM
    reply = llm(system, case_text(state))
    return {"reply": reply, "revisions": 0, "trail": [f"[draft]\n{reply}"]}


CHECK_SYSTEM = (
    "You check a customer-service reply. It passes only if it includes ALL of:\n"
    "1. an apology IF the customer reports a problem (for praise or a simple request, thanks\n"
    "   instead of an apology is correct, and an apology there is a FAIL),\n"
    "2. the ticket number given (format NL-YYYY-NNNN),\n"
    "3. a next step with a timeframe (e.g. 'within 48 hours').\n"
    "Answer on one line: PASS, or FAIL: <which item is missing>.")


def check(state: State) -> State:
    out = llm(CHECK_SYSTEM, f"Ticket number: {state['ticket']}\n\nReply:\n{state['reply']}")
    verdict = "PASS" if out.upper().startswith("PASS") else (out if out.upper().startswith("FAIL")
                                                             else f"FAIL: {out}")
    return {"verdict": verdict, "trail": [f"[check] {verdict}"]}


def revise(state: State) -> State:
    system = load_skill() if USE_SKILL else BASELINE_SYSTEM
    out = llm(system, f"{case_text(state)}\n\nYour previous reply:\n{state['reply']}\n\n"
                      f"A reviewer rejected it: {state['verdict']}\n"
                      "Rewrite the full reply so it fixes this, keeping everything that was right.")
    n = state.get("revisions", 0) + 1
    return {"reply": out, "revisions": n, "trail": [f"[revise {n}]\n{out}"]}


def after_check(state: State) -> str:
    failed = state["verdict"].startswith("FAIL")
    return "revise" if failed and state.get("revisions", 0) < MAX_REVISIONS else END


# ------------------------------------------------------------------ the graph

def build():
    g = StateGraph(State)
    for name, fn in [("classify", classify), ("sentiment", sentiment), ("join", lambda s: {}),
                     ("billing", billing), ("network", network), ("account", account),
                     ("other", other), ("draft", draft), ("check", check), ("revise", revise)]:
        g.add_node(name, fn)
    g.add_edge(START, "classify")
    g.add_edge(START, "sentiment")
    g.add_edge(["classify", "sentiment"], "join")      # wait for both
    g.add_conditional_edges("join", lambda s: s["category"],
                            {c: c for c in CATEGORIES})
    for team in CATEGORIES:
        g.add_edge(team, "draft")
    g.add_edge("draft", "check")
    g.add_conditional_edges("check", after_check, {"revise": "revise", END: END})
    g.add_edge("revise", "check")
    return g.compile()


def run(complaint: str, app=None) -> State:
    app = app or build()
    return app.invoke({"complaint": complaint, "ticket": make_ticket(complaint)})


def format_run(n, state: State) -> str:
    return (f"=== Complaint {n} ===\n{state['complaint']}\n\n"
            f"ticket={state['ticket']}  category={state['category']}  "
            f"sentiment={state['sentiment']}  team={state['team']}\n"
            f"check: {state['verdict']}  revisions={state.get('revisions', 0)}\n\n"
            f"--- reply ---\n{state['reply']}\n")


def format_trail(n, state: State) -> str:
    """The full draft -> check -> revise history (used for the forced-failure evidence)."""
    return (f"=== Complaint {n} ===\n{state['complaint']}\n\nticket={state['ticket']}  "
            f"category={state['category']}  team={state['team']}\n\n"
            + "\n\n".join(state.get("trail", [])) + "\n")


SAMPLES = [
    "I was charged GHS 350 this month instead of my usual GHS 250 for the 50 Mbps plan. Nobody "
    "told me about any price change. Please explain and refund the difference.",
    "My internet has been going off every evening between 7pm and 10pm for the past week in "
    "Madina. I work from home and this is affecting my job. When will it be fixed?",
    "I moved from Tema to East Legon and I want my service transferred to the new address. I "
    "also need to change the phone number on my account.",
]


if __name__ == "__main__":
    if not MODEL:
        sys.exit("LLM_MODEL is not set. Copy .env.example to .env and set LLM_MODEL.")
    args = sys.argv[1:]
    if "--no-skill" in args:
        USE_SKILL = False
    if "--weak" in args:
        WEAK_DRAFT = True
    texts = [a for a in args if not a.startswith("--")]
    app = build()

    mermaid = app.get_graph().draw_mermaid()
    (HERE / "evidence" / "graph.md").write_text(
        "# Complaint workflow graph (from app.get_graph().draw_mermaid())\n\n"
        f"```mermaid\n{mermaid}```\n", encoding="utf-8")

    complaints = [" ".join(texts)] if texts else SAMPLES
    label = "weak_draft" if WEAK_DRAFT else "skill" if USE_SKILL else "baseline"
    print(f"Model: {MODEL}  mode: {label}\n")
    out = [f"Model: {MODEL}  mode: {label}\n"]
    for i, c in enumerate(complaints, 1):
        state = run(c, app)
        text = format_trail(i, state) if WEAK_DRAFT else format_run(i, state)
        print(text)
        out.append(text)
    if not texts:
        (HERE / "evidence" / f"sample_runs_{label}.txt").write_text("\n".join(out), encoding="utf-8")
