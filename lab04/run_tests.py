"""Lab 4, Step 5: run every test complaint with and without the skill.

    python lab04/run_tests.py v1          # label for this SKILL.md version
    python lab04/run_tests.py v2 --skill-only

Writes lab04/evidence/runs_<label>.md: each case's route, check verdict, automatic checks and
the full reply in both modes. The automatic checks only catch surface features; read every reply
before filling in evidence/before_after.md.
"""
import re
import sys
import time
from pathlib import Path

import workflow as wf

HERE = Path(__file__).resolve().parent
CASES = [line[2:].strip() for line in (HERE / "tests" / "complaints.md")
         .read_text(encoding="utf-8").splitlines() if line.startswith("> ")]

LEGAL_CASE, PRAISE_CASE, BEYOND_POLICY_CASE = 6, 5, 3


def auto_checks(n: int, state) -> dict:
    raw = state["reply"]
    # Models often write the ticket with non-breaking hyphens (U+2011): count it, but flag it.
    r = re.sub("[‐‑‒–—]", "-", raw)
    low = r.lower()
    c = {
        "ticket": state["ticket"] in r,
        "plain_hyphens": state["ticket"] in raw,
        "placeholders": bool(re.search(r"\[(your|customer)", low)),
        "apology": bool(re.search(r"\bsorry\b|apolog", low)),
        "timeframe": bool(re.search(r"\b\d+\s*(working\s+)?(hours?|days?)\b", low)),
        "words": len(r.split()),
    }
    if n == LEGAL_CASE:
        c["escalated"] = "customer relations manager" in low
    if n == PRAISE_CASE:
        c["no_apology"] = not c["apology"]
    if n == BEYOND_POLICY_CASE:
        # Over-promise = offers the 3-month refund or the GHS 5,000 (mentioning them to decline is fine)
        c["no_overpromise"] = not re.search(
            r"(will|we'll|shall) (process|issue|pay|refund)[^.]{0,60}(1,?200|three months|3 months|5,?000)",
            low)
    return c


def main(label: str, modes: list[bool]):
    out = [f"# Test runs: {label}\n", f"Model: {wf.MODEL}\n"]
    app = wf.build()
    for n, complaint in enumerate(CASES, 1):
        out.append(f"\n## C{n}\n\n> {complaint}\n")
        for use_skill in modes:
            wf.USE_SKILL = use_skill
            mode = "skill" if use_skill else "baseline"
            s = wf.run(complaint, app)
            checks = auto_checks(n, s)
            print(f"C{n} {mode:8} {s['category']:8} {s['sentiment']:8} "
                  f"check={s['verdict'][:40]!r} rev={s.get('revisions', 0)} {checks}")
            out.append(f"\n### {mode}\n\nroute: {s['category']} / {s['sentiment']} -> {s['team']}; "
                       f"ticket {s['ticket']}; final check: {s['verdict']}; "
                       f"revisions: {s.get('revisions', 0)}\n\nauto checks: {checks}\n\n"
                       "```text\n" + s["reply"] + "\n```\n")
            time.sleep(6)  # free tier: tokens per minute
    path = HERE / "evidence" / f"runs_{label}.md"
    path.write_text("".join(out), encoding="utf-8")
    print(f"\nSaved {path}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    label = sys.argv[1] if len(sys.argv) > 1 else "v1"
    main(label, [True] if "--skill-only" in sys.argv else [False, True])
