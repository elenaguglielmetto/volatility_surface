"""T2 nell'AI Derivatives Assistant: corpus delle fonti T2, recupero (RAG) e contesto fisso (CAG), verifica delle
citazioni, strumento numerico T2 e valutazione del recupero delle prove.

Riusa senza modifiche i componenti T1: costruzione dei passaggi (t1_system.assistant.corpus.chunks_for), estrazione
delle pagine PDF (method_specs/tools/check_spec.pdf_pages), indice BM25 del prototipo (retrieval.search.BM25Index),
controllo dei numeri (t1_system.assistant.verify.check_numbers) e backend del modello (t1_system.assistant.backends).

    python -m t2_grid.assistant build        # corpus T2 + contesto CAG (richiede i PDF e i sorgenti in papers/)
    python -m t2_grid.assistant evaluate     # recupero delle prove sulle domande T2 (RAG) e dimensioni del contesto (CAG)
    python -m t2_grid.assistant ask "domanda" [--architecture rag|cag]   # backend offline: prove, nessun testo generato
"""
import hashlib
import json
import math
import re
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(__file__).resolve().parent / "assistant_data"
sys.path.insert(0, str(ROOT / "method_specs" / "tools"))
for p in (ROOT, ROOT.parent):                                     # retrieval/ del prototipo (cartella superiore o repo)
    if str(p) not in sys.path:
        sys.path.append(str(p))

SOURCES = {
    "M2023": dict(title="A. Mingone, Smiles in delta, arXiv:2209.00406v1",
                  pdf=ROOT / "papers/pdf/M2023_SmilesInDelta__arXiv2209.00406v1.pdf",
                  tex=ROOT / "papers/source/M2023_SmilesInDelta__arXiv2209.00406v1/combined.tex"),
    "MM2023": dict(title="C. Martini, A. Mingone, A closed form model-free approximation for the Initial Margin of option portfolios, arXiv:2306.16346v1",
                   pdf=ROOT / "papers/pdf/MM2023_InitialMargin__arXiv2306.16346v1.pdf",
                   tex=ROOT / "papers/source/MM2023_InitialMargin__arXiv2306.16346v1/combined.tex"),
    "M2022": dict(title="A. Mingone, No arbitrage global parametrization for the eSSVI volatility surface, arXiv:2204.00312v1",
                  pdf=ROOT / "papers/pdf/M2022_GlobalESSVI__arXiv2204.00312v1.pdf",
                  tex=ROOT / "papers/source/M2022_GlobalESSVI__arXiv2204.00312v1/combined.tex"),
    "GJ2014": dict(title="J. Gatheral, A. Jacquier, Arbitrage-free SVI volatility surfaces, arXiv:1204.0646v4",
                   pdf=ROOT / "papers/pdf/GJ2014_ArbFreeSVI__arXiv1204.0646v4.pdf",
                   tex=ROOT / "papers/source/GJ2014_ArbFreeSVI__arXiv1204.0646v4/svi_revised_130316A.tex"),
    "CRW2020": dict(title="S. N. Cohen, C. Reisinger, S. Wang, Detecting and repairing arbitrage in traded option prices, arXiv:2008.09454v1",
                    pdf=ROOT / "papers/pdf/CRW2020_DetectRepairArbitrage__arXiv2008.09454v1.pdf",
                    tex=ROOT / "papers/source/CRW2020_DetectRepairArbitrage__arXiv2008.09454v1/main.tex"),
}


# ----------------------------------------------------------------- corpus e contesto
def build():
    from check_spec import norm_text, pdf_pages
    from t1_system.assistant.corpus import chunks_for, strip_acc
    DATA.mkdir(exist_ok=True)
    chunks, stats = [], {}
    for sid, cfg in SOURCES.items():
        pages = [norm_text(strip_acc(p)) for p in pdf_pages(str(cfg["pdf"]))]
        ch = chunks_for(sid, cfg["tex"], pages)
        prev = 1
        for c in ch:
            if c["page"] is None:
                c["page"], c["page_method"] = prev, "ereditata dal passaggio precedente"
            else:
                c["page_method"], prev = "corrispondenza con il testo del PDF", c["page"]
        chunks += ch
        stats[sid] = dict(pdf_sha256=hashlib.sha256(cfg["pdf"].read_bytes()).hexdigest(), pages=len(pages),
                          tex_sha256=hashlib.sha256(cfg["tex"].read_bytes()).hexdigest(), chunks=len(ch),
                          page_matched=sum(c["page_method"].startswith("corr") for c in ch))
    for i, c in enumerate(chunks):
        c["id"] = f"T2P{i:04d}"
    (DATA / "corpus_chunks.json").write_text(json.dumps(chunks, indent=1, ensure_ascii=False), encoding="utf-8")
    ctx = cag_context(chunks)
    (DATA / "cag_context.md").write_text(ctx, encoding="utf-8")
    stats["cag_context_chars"] = len(ctx)
    stats["cag_context_sha256"] = hashlib.sha256(ctx.encode()).hexdigest()
    (DATA / "corpus_stats.json").write_text(json.dumps(stats, indent=1), encoding="utf-8")
    return stats


@lru_cache(maxsize=1)
def corpus():
    return json.loads((DATA / "corpus_chunks.json").read_text(encoding="utf-8"))


def cag_context(chunks=None):
    chunks = chunks or corpus()
    order = {s: i for i, s in enumerate(SOURCES)}
    parts = ["# CONTESTO FISSO (CAG): testo stampato completo delle fonti T2",
             "Fonti: " + "; ".join(f"{s} = {c['title']}" for s, c in SOURCES.items()) + ".", ""]
    for c in sorted(chunks, key=lambda c: (order[c["source"]], c["lines"][0])):
        tag = "" if c["page_method"].startswith("corr") else " (pagina ereditata)"
        parts.append(f"=== [{c['id']}] {c['source']} · PDF p. {c['page']}{tag} · {c['section']} · righe "
                     f"{c['lines'][0]}-{c['lines'][1]} ===\n{c['text']}\n")
    return "\n".join(parts)


@lru_cache(maxsize=1)
def _index():
    from retrieval.search import BM25Index
    return BM25Index([{"id": c["id"], "text": f"{c['section']} {c['text']}", "title": c["section"], "source": c["source"],
                       "page": c["page"]} for c in corpus()])


GLOSSARY = {  # espansione italiano -> inglese per BM25 (come T1 ENG-9); termini del dominio T2
    "griglia": "grid", "scadenza": "maturity expiry", "scadenze": "maturities", "delta": "delta",
    "forward": "forward", "parità": "put-call parity", "interpolazione": "interpolation interpolate",
    "estrapolazione": "extrapolation", "varianza": "variance", "totale": "total", "arbitraggio": "arbitrage",
    "calendario": "calendar spread", "farfalla": "butterfly", "convessità": "convex convexity",
    "moneyness": "moneyness log-forward", "volatilità": "volatility", "implicita": "implied", "smile": "smile",
    "sconto": "discount factor", "prezzi": "prices", "strike": "strike", "invertibile": "inverse transform",
}


def expand(q):
    toks = re.findall(r"\w+", q.lower())
    return q + " " + " ".join(GLOSSARY[t] for t in toks if t in GLOSSARY)


def search(q, k=6):
    results, _ = _index().search(expand(q), top_k=k)
    by = {c["id"]: c for c in corpus()}
    return [by[r["chunk"]["id"]] for r in results]


# ----------------------------------------------------------------- verifica delle citazioni
CIT = re.compile(r"(M2023|MM2023|M2022|GJ2014|CRW2020)[^.;\n]{0,80}?\bp(?:p|ag)?\.\s*(\d+)(?:\s*[-–]\s*(\d+))?", re.I)
QUOTE = re.compile(r"[\"“«]([^\"”»]{12,200})[\"”»]")


def _norm(s):
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", "", "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))).lower()


@lru_cache(maxsize=1)
def _pages():
    from check_spec import pdf_pages
    return {s: [_norm(p) for p in pdf_pages(str(c["pdf"]))] for s, c in SOURCES.items()}


def check_citations(answer):
    pages = _pages()
    cites = []
    for m in CIT.finditer(answer):
        s = next(k for k in SOURCES if k.lower() == m.group(1).lower())
        p1 = int(m.group(2)); p2 = int(m.group(3)) if m.group(3) else p1
        cites.append(dict(source=s, pages=[p1, p2], page_exists=1 <= p1 <= len(pages[s]) and 1 <= p2 <= len(pages[s])))
    quotes = []
    for m in QUOTE.finditer(answer):
        q = _norm(m.group(1))
        found = [(s, i + 1) for s, pl in pages.items() for i, p in enumerate(pl) if q in p]
        quotes.append(dict(quote=m.group(1)[:120], found_in_pdf=found[:3], verified=bool(found)))
    return dict(citations=cites, n_bad_pages=sum(not c["page_exists"] for c in cites), quotes=quotes,
                n_unverified_quotes=sum(not q["verified"] for q in quotes))


# ----------------------------------------------------------------- strumento numerico T2
TOOL_NAME = "t2_coordinates_grid"
OPS = ("coordinates", "strike_from_delta", "parity_forward", "grid_node")


def execute(req):
    """Esegue una richiesta {'tool': 't2_coordinates_grid', 'op': ..., 'args': {...}} con il codice T2 validato.
    L'assistente non calcola numeri: li ottiene da qui (stessa regola di T1)."""
    import numpy as np
    from t2_grid import coordinates as C, forward as FW
    from t2_grid.grid import GridSpec, build_smiles, grid_values
    if not isinstance(req, dict) or req.get("tool") != TOOL_NAME or req.get("op") not in OPS or not isinstance(req.get("args"), dict):
        raise ValueError(f"richiesta non valida: serve {{'tool': '{TOOL_NAME}', 'op': uno di {OPS}, 'args': {{...}}}}")
    a, op = req["args"], req["op"]
    num = lambda key: float(a[key])
    if op == "coordinates":
        k = float(C.log_moneyness(num("strike"), num("forward")))
        s, T = num("sigma"), num("maturity")
        out = dict(k=k, w=float(C.total_variance(s, T)), d1=float(C.d1(k, s, T)), d2=float(C.d2(k, s, T)),
                   delta=float(C.call_delta(k, s, T)))
    elif op == "strike_from_delta":
        k = float(C.k_from_delta(num("delta"), num("sigma"), num("maturity")))
        out = dict(k=k, strike=num("forward") * math.exp(k))
    elif op == "parity_forward":
        arr = lambda key: np.asarray(a[key], float)
        out = FW.estimate(arr("strikes"), arr("call_bid"), arr("call_ask"), arr("put_bid"), arr("put_ask"), num("discount"),
                          method=a.get("method", "interval_trimmed"))
    else:
        sl = [dict(T=float(s["T"]), k=list(map(float, s["k"])), sigma=list(map(float, s["sigma"]))) for s in a["slices"]]
        spec = GridSpec(tau_days=(num("tau") * 365.0,), coordinate="k", k_nodes=(num("k"),),
                        smile_method=a.get("smile_method", "linear_w"))
        r = grid_values(build_smiles(sl, spec.smile_method), spec)[0]
        out = dict(w=r["w"], sigma=r["sigma"], status=r["status"], T_a=r["T_a"], T_b=r["T_b"])
    eid = hashlib.sha256(json.dumps(req, sort_keys=True, default=str).encode()).hexdigest()[:16]
    return dict(tool=TOOL_NAME, op=op, execution_id=eid, args=a, result=out)


# ----------------------------------------------------------------- valutazione del recupero
def evaluate(k=6):
    """Per ogni domanda T2 (t2_grid/assistant_data/questions_t2.json): l'ancora (frase dalla fonte) compare
    (i) nel PDF alla pagina indicata, (ii) nel contesto CAG, (iii) tra i primi k passaggi RAG?"""
    qs = json.loads((DATA / "questions_t2.json").read_text(encoding="utf-8"))
    pages = _pages()
    ctx = _norm(cag_context())
    rows = []
    for q in qs:
        anc = _norm(q["anchor"])
        hits = search(q["question"], k=k)
        rows.append(dict(id=q["id"], source=q["source"], page=q["page"],
                         anchor_on_page=anc in pages[q["source"]][q["page"] - 1],
                         anchor_in_cag=anc in ctx,
                         rag_hit_any=any(anc in _norm(h["text"]) or _norm(h["text"])[:400] in anc for h in hits),
                         rag_same_source=any(h["source"] == q["source"] for h in hits),
                         rag_same_page=any(h["source"] == q["source"] and h["page"] == q["page"] for h in hits)))
    t1_ctx = ROOT / "t1_system/assistant/data/cag_context.md"
    summ = dict(questions=len(rows), anchors_verified_on_page=sum(r["anchor_on_page"] for r in rows),
                anchors_in_cag=sum(r["anchor_in_cag"] for r in rows),
                rag_recall_anchor_at_k=sum(r["rag_hit_any"] for r in rows) / len(rows),
                rag_recall_page_at_k=sum(r["rag_same_page"] for r in rows) / len(rows),
                rag_recall_source_at_k=sum(r["rag_same_source"] for r in rows) / len(rows), k=k,
                cag_chars_t2=len(cag_context()), cag_chars_t1=len(t1_ctx.read_text(encoding="utf-8")) if t1_ctx.exists() else None,
                note="token ~ caratteri/4 (stima grezza, non misurata con il tokenizer del modello)")
    return rows, summ


def ask_offline(question, architecture="rag", k=6):
    """Backend offline (come T1): restituisce le prove, non genera testo."""
    if architecture == "cag":
        return dict(architecture="cag", context_chars=len(cag_context()), note="contesto fisso completo; nessun testo generato")
    hits = search(question, k=k)
    return dict(architecture="rag", passages=[dict(id=h["id"], source=h["source"], page=h["page"], section=h["section"],
                                                   text=h["text"][:600]) for h in hits])


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(prog="python -m t2_grid.assistant")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build")
    e = sub.add_parser("evaluate")
    e.add_argument("--k", type=int, default=6)
    s = sub.add_parser("ask")
    s.add_argument("question")
    s.add_argument("--architecture", default="rag", choices=["rag", "cag"])
    a = ap.parse_args(argv)
    if a.cmd == "build":
        print(json.dumps(build(), indent=1))
    elif a.cmd == "evaluate":
        rows, summ = evaluate(a.k)
        (DATA / "retrieval_eval.json").write_text(json.dumps(dict(summary=summ, rows=rows), indent=1), encoding="utf-8")
        print(json.dumps(summ, indent=1))
    else:
        print(json.dumps(ask_offline(a.question, a.architecture), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
