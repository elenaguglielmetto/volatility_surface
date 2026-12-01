"""Test dell'assistente T1: recupero (RAG/KAG/CAG), interfaccia vincolata dello strumento, verifiche, orchestratore, CLI.

Nessun modello reale: i percorsi con modello sono provati con un backend finto deterministico (FakeBackend); i backend
reali (CLI/API) non sono disponibili in questo ambiente (docs/T1_AI_ARCHITECTURE.md).
"""
import json
import math

import pytest

from t1_system import __main__ as cli
from t1_system.assistant import backends, cag, kag, rag, tool, verify
from t1_system.assistant.orchestrator import TOOL_BLOCK, ask


# ------------------------------------------------------------------ RAG
def test_rag_hits_have_identifiers_and_diagnostics():
    hits, diag = rag.search("Euler-Chebyshev step lower-tail log-price branch", k=5)
    assert len(hits) == 5 and all(h["id"].startswith("P") and h["page"] >= 1 for h in hits)
    assert diag["n_hits"] == 5 and diag["sources"] and "query_terms" in diag
    assert any("eq:cheb" in h["text"] or "Chebyshev" in h["text"] for h in hits)


def test_rag_glossary_expansion():
    assert "complementary" in rag.expand_query("obiettivo complementare")
    ids = [h["id"] for h in rag.search("derivate dell'obiettivo complementare", k=8)[0]]
    assert "P0017" in ids          # §3.1, eq. (12)-(13)


# ------------------------------------------------------------------ verifiche
def test_citation_check_detects_bad_page_and_invented_quote():
    c = verify.check_citations('LF2026 (p. 6) "The common exponential factor"; CHS2024 p. 99 "frase inventata che non esiste".')
    assert c["n_citations"] == 2 and c["n_bad_pages"] == 1
    assert [q["verified"] for q in c["quotes"]] == [True, False]


def test_number_check_traces_tool_outputs():
    rec = tool.execute({"tool": tool.TOOL_NAME, "args": dict(option_type="call", price=2.0, forward=100, strike=110, maturity=1.0)})
    ok = verify.check_numbers(f"sigma = {rec['result']['sigma']!r}", [rec])
    trunc = verify.check_numbers("sigma = 0.1350014253", [rec])          # troncamento dell'output: tracciabile
    bad = verify.check_numbers("sigma = 0.1350014299", [rec])            # numero diverso: non tracciabile
    assert ok["untraced"] == [] and trunc["untraced"] == [] and bad["untraced"] == ["0.1350014299"]


# ------------------------------------------------------------------ strumento vincolato
@pytest.mark.parametrize("req", [
    {"tool": "altro", "args": {}},
    {"tool": tool.TOOL_NAME, "args": {"option_type": "call", "price": 1.0}},
    {"tool": tool.TOOL_NAME, "args": {"option_type": "call", "price": 1, "forward": 1, "strike": 1, "maturity": 1, "x": 1}},
    {"tool": tool.TOOL_NAME, "args": {"option_type": "call", "price": True, "forward": 1, "strike": 1, "maturity": 1}},
    {"tool": tool.TOOL_NAME, "args": {"option_type": "call", "price": 1, "forward": 1, "strike": 1, "maturity": 1, "solver": "mio"}},
])
def test_tool_rejects_invalid_requests(req):
    with pytest.raises(tool.ToolRequestError):
        tool.execute(req)


def test_tool_execution_is_logged(tmp_path):
    log = tmp_path / "calls.jsonl"
    rec = tool.execute({"tool": tool.TOOL_NAME, "args": dict(option_type="put", price=5e-5, forward=100, strike=100, maturity=1)}, log)
    assert rec["result"]["status"] == "OK_MICRO_ATM_BACHELIER" and len(rec["execution_id"]) == 16
    assert json.loads(log.read_text().splitlines()[0])["execution_id"] == rec["execution_id"]


# ------------------------------------------------------------------ KAG
def test_kag_graph_structure():
    s = kag.stats(kag.load())
    for t in ("paper", "passage", "source_claim", "ai_deduction", "ambiguity", "deviation", "decision", "code", "test",
              "result", "equation", "question"):
        assert s["node_types"].get(t, 0) > 0, t
    for e in ("evidenced_by", "about", "refers_to", "implements", "tests"):
        assert s["edge_types"].get(e, 0) > 0, e
    assert s["source_claims_with_evidence"] >= 80


def test_kag_paper_mode_excludes_project_content():
    r = kag.query("near-ATM seed deviazione A38 DV5 test", mode="paper")
    lay = r["layers"]
    assert not lay["ai_deductions"] and not lay["ambiguities"] and not lay["implementation"] and not lay["open_questions"]
    assert all("ai_paraphrase_DRAFT" not in c for c in lay["source_claims"])
    assert all(e["source"] in ("LF2026", "CHS2024") for e in lay["source_evidence"])


def test_kag_full_mode_links_deviation_ambiguity_and_tests():
    r = kag.query("Quale deviazione riguarda il seed near-ATM e quali test la verificano?", mode="full")
    ids = {x["id"] for x in r["layers"]["implementation"]} | {x["id"] for x in r["layers"]["ambiguities"]}
    assert "DV5" in ids and "A38" in ids
    assert any(x["type"] == "test" for x in r["layers"]["implementation"])


def test_kag_cross_paper_query():
    r = kag.query("Chi dimostra che il seed L3 è un lower bound e Theorem A1?", mode="paper")
    labels = {x["label"] for x in r["layers"]["results_equations"]}
    assert any("CHS2024" in l for l in labels) and any("LF2026" in l for l in labels)


# ------------------------------------------------------------------ CAG
def test_cag_context_deterministic_and_complete():
    t1, h1 = cag.build_context()
    t2, h2 = cag.build_context()
    assert h1 == h2 and all(f"[{c['id']}]" in t1 for c in rag.corpus())


def test_cache_verification_logic():
    mk = lambda r: {"cache": {"cache_read_input_tokens": r}}
    assert backends.verify_cache_usage([mk(0), mk(30000)]) == "verified"
    assert backends.verify_cache_usage([mk(0), mk(0)]) == "not_used"
    assert backends.verify_cache_usage([{"cache": None}]) == "unverifiable"


# ------------------------------------------------------------------ orchestratore
class FakeBackend:
    """Prima risposta: chiede lo strumento; seconda: riporta il risultato ricevuto (o un numero inventato)."""
    name = "fake"

    def __init__(self, invent=False):
        self.calls, self.invent = 0, invent

    def generate(self, system, user):
        self.calls += 1
        if self.calls == 1:
            req = {"tool": "t1_implied_volatility", "args": {"option_type": "call", "price": 2.0, "forward": 100,
                                                             "strike": 110, "maturity": 1.0}}
            return dict(text=f"```tool_request\n{json.dumps(req)}\n```", model="fake", usage=None, cache=None)
        sig = "0.1234567891234" if self.invent else json.loads(user.split("```json")[-1].split("```")[0])[0]["result"]["sigma"]
        return dict(text=f'Dalla fonte: LF2026 p. 6 "On the lower-tail log-price branch". Strumento: sigma = {sig!r}.',
                    model="fake", usage=None, cache=None)


def test_orchestrator_offline_never_generates_text():
    out = ask("Theorem A2 valore iniziale", "rag")
    assert out["answer"] is None and out["answer_type"] == "evidence_only" and out["evidence"]


@pytest.mark.parametrize("arch", ["rag", "kag", "cag"])
def test_orchestrator_tool_round_trip(arch):
    out = ask("Volatilità implicita della call 2.0, F=100, K=110, T=1?", arch, backend=FakeBackend())
    assert len(out["tool_calls"]) == 1 and out["tool_calls"][0]["result"]["status"] == "OK"
    assert out["checks"]["numbers"]["untraced"] == []
    assert out["checks"]["citations"]["n_unverified_quotes"] == 0


def test_orchestrator_flags_invented_number():
    out = ask("Volatilità implicita?", "kag", backend=FakeBackend(invent=True))
    assert out["checks"]["numbers"]["untraced"] == ["0.1234567891234"]


def test_tool_block_regex():
    assert TOOL_BLOCK.findall('x ```tool_request\n{"a": 1}\n``` y') == ['{"a": 1}']


# ------------------------------------------------------------------ CLI
def test_cli_iv(capsys):
    assert cli.main(["iv", "call", "2.0", "100", "110", "1.0"]) == 0
    assert json.loads(capsys.readouterr().out)["status"] == "OK"


def test_cli_batch(tmp_path, capsys):
    cli.main(["batch", "--synthetic", "--adverse", "--out", str(tmp_path)])
    out = json.loads(capsys.readouterr().out)
    assert out["n_quotes"] == 121 and (tmp_path / "t1_iv_manifest.json").exists()


def test_cli_ask_offline_with_quote(capsys):
    cli.main(["ask", "Theorem A2", "--backend", "offline", "--quote", "call,2.0,100,110,1.0", "--format", "json"])
    out = json.loads(capsys.readouterr().out)
    assert out["answer"] is None and out["tool_calls"][0]["result"]["status"] == "OK"


def test_cli_doctor(capsys):
    cli.main(["doctor", "--no-backends"])
    rep = json.loads(capsys.readouterr().out)
    assert rep["engine_smoke"]["status"] == "OK"


def test_default_architecture_is_evaluated_choice():
    # docs/T1_AI_ARCHITECTURE.md: CAG scelta da ai_evaluation/arch_eval_v1 (2026-11-17)
    assert cli.DEFAULT_ARCHITECTURE == "cag"
