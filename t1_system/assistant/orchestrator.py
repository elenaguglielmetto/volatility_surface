"""Orchestratore dell'assistente T1: domanda -> contesto (diretto/RAG/CAG/KAG) -> modello -> strumento -> verifiche.

    from t1_system.assistant.orchestrator import ask
    out = ask("Qual è la volatilità implicita di ...?", architecture="kag", backend=OfflineEvidenceBackend())

Regole date al modello (SYSTEM): usare solo le prove fornite; citare paper, pagina del PDF, sezione, equazione;
separare 'Dalla fonte' / 'Deduzione' / 'Scelta di implementazione'; astenersi se l'informazione manca; per qualsiasi
numero di volatilità implicita chiedere l'esecuzione dello strumento con un blocco ```tool_request {json}``` e
riportarne l'output esatto. L'orchestratore esegue le richieste (tool.execute), le rimanda al modello, e verifica la
risposta finale (verify.check_citations, verify.check_numbers). Con il backend offline la risposta è l'insieme delle
prove recuperate, senza testo generato.
"""
import json
import re

from t1_system.assistant import cag, kag, rag, tool, verify
from t1_system.assistant.backends import OfflineEvidenceBackend

SYSTEM = """Sei l'assistente T1 (volatilità implicita) di un progetto di ricerca. Regole:
1. Usa SOLO le prove fornite nel messaggio (passaggi delle fonti LF2026 e CHS2024, e se presenti i livelli del grafo).
   Non usare conoscenze generali come fonte.
2. Per ogni affermazione cita: paper, pagina del PDF, sezione, numero di equazione/teorema/tabella.
3. Separa le sezioni: "Dalla fonte", "Deduzione" (ragionamenti tuoi, dichiarati), "Scelta di implementazione".
   Le deduzioni AI e le decisioni di progetto fornite dal grafo NON sono fonti: indicale come tali.
4. Se l'informazione non c'è, dillo esplicitamente e non inventarla.
5. Non calcolare mai una volatilità implicita: chiedi l'esecuzione dello strumento con un blocco
   ```tool_request
   {"tool": "t1_implied_volatility", "args": {"option_type": "call", "price": 1.0, "forward": 100, "strike": 100,
    "maturity": 1.0, "discount": 1.0}}
   ```
   e attendi il risultato; poi riporta i valori esattamente come restituiti, con stato e avvertenze."""

TOOL_BLOCK = re.compile(r"```tool_request\s*(\{.*?\})\s*```", re.S)


def evidence(question, architecture, kag_mode="paper"):
    if architecture == "rag":
        hits, diag = rag.search(question, k=8)
        return rag.format_hits(hits), dict(retrieval=diag, passages=[h["id"] for h in hits])
    if architecture == "kag":
        r = kag.query(question, mode=kag_mode)
        return kag.format_result(r), dict(seeds=r["seeds"], passages=[e["id"] for e in r["layers"]["source_evidence"]])
    if architecture == "cag":
        text, h = cag.build_context()
        return text, dict(context_sha256=h, chars=len(text))
    if architecture == "direct":
        raise ValueError("'direct' richiede un agente con accesso in lettura ai file (vedi t1_system/assistant/workspaces.py)")
    raise ValueError(f"architettura sconosciuta: {architecture}")


def ask(question, architecture="kag", backend=None, kag_mode="paper", tool_log=None, max_tool_rounds=2):
    backend = backend or OfflineEvidenceBackend()
    ev, meta = evidence(question, architecture, kag_mode)
    out = dict(question=question, architecture=architecture, backend=backend.name, evidence_meta=meta, tool_calls=[])
    if isinstance(backend, OfflineEvidenceBackend):
        out.update(answer=None, answer_type="evidence_only",
                   evidence=ev, note="Nessun modello disponibile: si restituiscono le prove recuperate (nessun testo "
                                     "generato, nessuna risposta inventata).")
        return out
    user = f"# Prove\n\n{ev}\n\n# Domanda\n\n{question}"
    transcript = []
    for _ in range(max_tool_rounds + 1):
        r = backend.generate(SYSTEM, user)
        transcript.append(r)
        reqs = TOOL_BLOCK.findall(r["text"] or "")
        if not reqs:
            break
        results = []
        for raw in reqs:
            try:
                rec = tool.execute(json.loads(raw), tool_log)
                out["tool_calls"].append(rec)
                results.append(rec)
            except (ValueError, json.JSONDecodeError) as e:
                results.append({"error": str(e), "request": raw})
        user += f"\n\n# Risposta precedente\n{r['text']}\n\n# Risultati dello strumento (esecuzioni reali)\n" \
                f"```json\n{json.dumps(results, indent=1, default=str)}\n```\nOra scrivi la risposta finale."
    answer = transcript[-1]["text"]
    out.update(answer=answer, answer_type="generated", model=transcript[-1].get("model"),
               usage=[t.get("usage") for t in transcript], cache=[t.get("cache") for t in transcript],
               checks=dict(citations=verify.check_citations(answer or ""),
                           numbers=verify.check_numbers(answer or "", out["tool_calls"])))
    return out
