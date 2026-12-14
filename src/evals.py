"""
Phase 3 — evals of the agent against the base (verifiable gold set).

Each question of the gold set carries a reference SQL and the expected value.
Two modes:

  --check-gold   runs the reference SQL and checks the expected value.
                 Validates the gold set itself against the base, without an LLM: if the
                 base changes, the gold set accuses before the agent errs.
  (no flag)      runs the agent on each question and scores the answer:
                 the expected number must appear in the answer (within
                 the tolerance) and the expected text too, when there is one.
                 Records traces in observability trace format
                 (one object per question, with spans per graph node) in
                 output/fase3/evals-traces.json and the report in
                 output/fase3/evals-report.md. With LANGFUSE_PUBLIC_KEY and
                 LANGFUSE_SECRET_KEY in the environment, the traces are also
                 sent to Langfuse; without them, they stay local.

Usage: python src/evals.py [--check-gold]
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from db import connect  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
GOLD = BASE / "evals" / "gold_questions.json"
OUT = BASE / "output" / "fase3"


def numbers_in(text: str) -> list:
    out = []
    for tok in re.findall(r"\d[\d.,]*", text or ""):
        try:
            if tok.count(",") == 1 and "." not in tok:
                out.append(float(tok.replace(",", ".")))
            else:
                out.append(float(tok.replace(",", "").replace(".", "")
                                 if tok.count(".") > 1 else tok.replace(",", "")))
        except ValueError:
            pass
    return out


def close(value: float, expected: float, tol_pct: float) -> bool:
    return abs(value - expected) <= max(1.0, abs(expected) * tol_pct / 100.0)


def check_gold() -> bool:
    con = connect()
    gold = json.loads(GOLD.read_text())
    all_ok = True
    for item in gold:
        result = con.execute(item["reference_sql"]).fetchall()
        flat = " ".join(str(c) for row in result for c in row)
        ok = True
        if "expected_number" in item:
            tol = item.get("tolerance_pct", 0)
            ok = any(close(n, item["expected_number"], tol) for n in numbers_in(flat))
        if ok and "expected_text" in item:
            ok = item["expected_text"].lower() in flat.lower()
        print(f"{item['id']}: {'OK ' if ok else 'FAILED'} expected "
              f"{item.get('expected_text', '')} {item.get('expected_number', '')} | base: {flat[:80]}")
        all_ok = all_ok and ok
    print("gold set intact" if all_ok else "gold set DIVERGES from the base — review")
    return all_ok


def run_agent_evals() -> None:
    from agent import ask
    gold = json.loads(GOLD.read_text())
    traces, lines, passed = [], ["# Agent evals — report", ""], 0
    for item in gold:
        out = ask(item["question"])
        answer = out.get("answer", "")
        ok = True
        if "expected_number" in item:
            tol = item.get("tolerance_pct", 0)
            ok = any(close(n, item["expected_number"], tol) for n in numbers_in(answer))
        if ok and "expected_text" in item:
            ok = item["expected_text"].lower() in answer.lower()
        ok = ok and bool(out.get("grounded"))
        passed += ok
        traces.append({
            "name": f"eval-{item['id']}", "input": item["question"],
            "output": answer, "metadata": {"passed": ok, "sql": out.get("sql"),
                                           "grounded": out.get("grounded")},
            "observations": [
                {"name": "generate_sql", "output": out.get("sql")},
                {"name": "execute", "output": out.get("result_text", "")[:500]},
                {"name": "verify_grounding", "output": out.get("grounded")}]})
        lines.append(f"- **{item['id']}** {'PASS' if ok else 'FAIL'} — {item['question']}")
        if not ok:
            lines.append(f"  - answer: {answer[:200]}")
    lines.insert(1, f"**{passed}/{len(gold)} passed.**")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "evals-traces.json").write_text(json.dumps(traces, indent=2, ensure_ascii=False))
    (OUT / "evals-report.md").write_text("\n".join(lines) + "\n")
    print(f"{passed}/{len(gold)} passed; report in output/fase3/evals-report.md")
    try:
        import os
        if os.environ.get("LANGFUSE_PUBLIC_KEY") and os.environ.get("LANGFUSE_SECRET_KEY"):
            from langfuse import Langfuse
            lf = Langfuse()
            for t in traces:
                lf.create_trace(name=t["name"], input=t["input"],
                                output=t["output"], metadata=t["metadata"])
            lf.flush()
            print("traces enviados ao Langfuse")
    except ImportError:
        print("langfuse not installed; traces local only (pip install langfuse to send)")


if __name__ == "__main__":
    if "--check-gold" in sys.argv:
        sys.exit(0 if check_gold() else 1)
    run_agent_evals()
