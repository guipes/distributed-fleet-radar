"""
Phase 3 — agent over the base (LangGraph, text-to-SQL with verification).

Graph: generate SQL -> validate (guardrails) -> execute (DuckDB, read-only)
-> compose the answer -> verify grounding (every number in the answer
must exist in the query result). The SQL is always displayed: whoever
reads the answer audits the query. If validation fails, the error returns to the
generator once; on the second failure, the agent stops and says why.

LLM by environment variable: ANTHROPIC_API_KEY (Claude) or
OPENAI_API_KEY (OpenAI); model in FLEET_RADAR_MODEL, with a default per
provider. Without a key, run --self-test, which exercises guardrails and
execution without an LLM.

Usage:
  python src/agent.py "How many units are in the decision zone?"
  python src/agent.py --self-test
"""

import os
import re
import sys
from pathlib import Path
from typing import TypedDict

sys.path.insert(0, str(Path(__file__).resolve().parent))
from db import SCHEMA_DOC, connect, validate_sql  # noqa: E402

MAX_ATTEMPTS = 2


class State(TypedDict, total=False):
    question: str
    sql: str
    result_text: str
    answer: str
    error: str
    attempts: int
    grounded: bool
    ungrounded_numbers: list


def get_llm():
    if os.environ.get("ANTHROPIC_API_KEY"):
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(model=os.environ.get("FLEET_RADAR_MODEL", "claude-sonnet-4-5"),
                             temperature=0)
    if os.environ.get("OPENAI_API_KEY"):
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=os.environ.get("FLEET_RADAR_MODEL", "gpt-4o"),
                          temperature=0)
    raise RuntimeError(
        "No LLM key in the environment (ANTHROPIC_API_KEY or OPENAI_API_KEY). "
        "The agent needs one to generate SQL; the rest of phase 3 runs without it.")


def node_generate(state: State) -> State:
    llm = get_llm()
    feedback = f"\nThe previous attempt failed: {state['error']}. Fix the SQL." if state.get("error") else ""
    prompt = (
        "You generate DuckDB SQL to answer questions about a gas turbine fleet.\n"
        f"{SCHEMA_DOC}\n"
        "Rules: a single SELECT query; answer with the SQL only, no markdown; "
        "round MW sums with ROUND(...,0) when the question asks for totals.\n"
        f"Question: {state['question']}{feedback}")
    sql = llm.invoke(prompt).content.strip().strip("`").removeprefix("sql").strip()
    return {"sql": sql, "attempts": state.get("attempts", 0) + 1}


def node_validate(state: State) -> State:
    try:
        return {"sql": validate_sql(state["sql"]), "error": ""}
    except ValueError as e:
        return {"error": f"SQL rejected by the guardrails: {e}"}


def node_execute(state: State) -> State:
    try:
        con = connect()
        df = con.execute(state["sql"]).df()
        return {"result_text": df.to_string(index=False)[:4000], "error": ""}
    except Exception as e:  # execution error goes back to the generator once
        return {"error": f"Execution error: {e}"}


def route_after_validate(state: State) -> str:
    if state.get("error"):
        return "generate" if state["attempts"] < MAX_ATTEMPTS else "fail"
    return "execute"


def route_after_execute(state: State) -> str:
    if state.get("error"):
        return "generate" if state["attempts"] < MAX_ATTEMPTS else "fail"
    return "compose"


def node_compose(state: State) -> State:
    llm = get_llm()
    prompt = (
        "Answer the question using ONLY the numbers from the query result. "
        "Answer in the language of the question, in at most 4 sentences, citing the "
        "exact values from the result (with the same order of magnitude and unit). If the result "
        "is empty, say that the base does not carry that data.\n"
        f"Question: {state['question']}\nSQL executed: {state['sql']}\n"
        f"Result:\n{state['result_text']}")
    return {"answer": llm.invoke(prompt).content.strip()}


def _numbers(text: str) -> list:
    out = []
    for tok in re.findall(r"\d[\d.,]*", text or ""):
        try:
            out.append(float(tok.replace(".", "").replace(",", ".")
                             if tok.count(",") == 1 and tok.count(".") != 1
                             else tok.replace(",", "")))
        except ValueError:
            pass
    return out


def node_verify(state: State) -> State:
    result_nums = set()
    for n in _numbers(state.get("result_text", "")):
        result_nums.update({n, round(n), round(n, 1)})
    missing = []
    for n in _numbers(state.get("answer", "")):
        if n in (2024, 2025, 2026) or n < 10 and n == int(n) and n <= 12:
            continue  # years and small enumeration counts are not grounding
        if not any(abs(n - r) <= max(1.0, 0.01 * abs(r)) for r in result_nums):
            missing.append(n)
    return {"grounded": not missing, "ungrounded_numbers": missing}


def node_fail(state: State) -> State:
    return {"answer": f"The agent could not answer safely. Reason: {state.get('error')}",
            "grounded": False}


def build_graph():
    from langgraph.graph import END, START, StateGraph
    g = StateGraph(State)
    g.add_node("generate", node_generate)
    g.add_node("validate", node_validate)
    g.add_node("execute", node_execute)
    g.add_node("compose", node_compose)
    g.add_node("verify", node_verify)
    g.add_node("fail", node_fail)
    g.add_edge(START, "generate")
    g.add_edge("generate", "validate")
    g.add_conditional_edges("validate", route_after_validate,
                            {"generate": "generate", "execute": "execute", "fail": "fail"})
    g.add_conditional_edges("execute", route_after_execute,
                            {"generate": "generate", "compose": "compose", "fail": "fail"})
    g.add_edge("compose", "verify")
    g.add_edge("verify", END)
    g.add_edge("fail", END)
    return g.compile()


def ask(question: str) -> State:
    return build_graph().invoke({"question": question, "attempts": 0})


def self_test() -> None:
    ok = ["SELECT COUNT(*) FROM hot_units",
          "SELECT operator_group, SUM(nameplate_mw) FROM units GROUP BY 1",
          "WITH x AS (SELECT * FROM signals) SELECT COUNT(*) FROM x"]
    bad = ["DROP TABLE units", "SELECT * FROM sqlite_master",
           "SELECT 1; DELETE FROM units", "UPDATE units SET x = 1"]
    for sql in ok:
        validate_sql(sql)
    for sql in bad:
        try:
            validate_sql(sql)
            raise AssertionError(f"guardrail let through: {sql}")
        except ValueError:
            pass
    con = connect()
    n = con.execute("SELECT COUNT(*) FROM hot_units").fetchone()[0]
    assert n == 695, n
    print("self-test ok: guardrails accept a valid SELECT, reject writes and "
          "tables outside the views; execution checks out (695 hot units).")


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
    elif len(sys.argv) > 1:
        out = ask(" ".join(sys.argv[1:]))
        print(f"SQL: {out.get('sql')}")
        print(f"Result:\n{out.get('result_text', '')}")
        print(f"\nAnswer: {out.get('answer')}")
        print(f"Grounded in the data: {out.get('grounded')}"
              + (f" (ungrounded numbers: {out.get('ungrounded_numbers')})"
                 if out.get("ungrounded_numbers") else ""))
    else:
        print(__doc__)
