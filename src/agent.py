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
        "Nenhuma chave de LLM no ambiente (ANTHROPIC_API_KEY ou OPENAI_API_KEY). "
        "O agente precisa de uma para gerar SQL; o restante da fase 3 roda sem ela.")


def node_generate(state: State) -> State:
    llm = get_llm()
    feedback = f"\nA tentativa anterior falhou: {state['error']}. Corrija o SQL." if state.get("error") else ""
    prompt = (
        "Você gera SQL DuckDB para responder perguntas sobre uma frota de turbinas a gás.\n"
        f"{SCHEMA_DOC}\n"
        "Regras: uma única consulta SELECT; responda só com o SQL, sem markdown; "
        "arredonde somas de MW com ROUND(...,0) quando a pergunta pedir totais.\n"
        f"Pergunta: {state['question']}{feedback}")
    sql = llm.invoke(prompt).content.strip().strip("`").removeprefix("sql").strip()
    return {"sql": sql, "attempts": state.get("attempts", 0) + 1}


def node_validate(state: State) -> State:
    try:
        return {"sql": validate_sql(state["sql"]), "error": ""}
    except ValueError as e:
        return {"error": f"SQL rejeitado pelos guardrails: {e}"}


def node_execute(state: State) -> State:
    try:
        con = connect()
        df = con.execute(state["sql"]).df()
        return {"result_text": df.to_string(index=False)[:4000], "error": ""}
    except Exception as e:  # execution error goes back to the generator once
        return {"error": f"Erro ao executar: {e}"}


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
        "Responda à pergunta usando SOMENTE os números do resultado da consulta. "
        "Responda no idioma da pergunta, em no máximo 4 frases, citando os valores "
        "exatos do resultado (com a mesma ordem de grandeza e unidade). Se o resultado "
        "estiver vazio, diga que a base não traz esse dado.\n"
        f"Pergunta: {state['question']}\nSQL executado: {state['sql']}\n"
        f"Resultado:\n{state['result_text']}")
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
    return {"answer": f"O agente não conseguiu responder com segurança. Motivo: {state.get('error')}",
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
            raise AssertionError(f"guardrail deixou passar: {sql}")
        except ValueError:
            pass
    con = connect()
    n = con.execute("SELECT COUNT(*) FROM hot_units").fetchone()[0]
    assert n == 695, n
    print("self-test ok: guardrails aceitam SELECT válido, rejeitam escrita e "
          "tabelas fora das views; execução confere (695 unidades quentes).")


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
    elif len(sys.argv) > 1:
        out = ask(" ".join(sys.argv[1:]))
        print(f"SQL: {out.get('sql')}")
        print(f"Resultado:\n{out.get('result_text', '')}")
        print(f"\nResposta: {out.get('answer')}")
        print(f"Aterrada nos dados: {out.get('grounded')}"
              + (f" (números sem lastro: {out.get('ungrounded_numbers')})"
                 if out.get("ungrounded_numbers") else ""))
    else:
        print(__doc__)
