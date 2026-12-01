"""RAG: recupero BM25 di passaggi dalle fonti originali (LF2026 v3, CHS2024 v2), con identificatori e diagnostica.

Motore: BM25Index del prototipo esistente (AI_Derivatives_Assistant/retrieval/search.py), importato senza modifiche.
Ogni passaggio ha: id (Pnnnn), fonte, pagina del PDF (con il metodo di assegnazione), sezione, file e righe LaTeX.
Diagnostica restituita: parole della query, punteggi, copertura delle parole chiave, pagine/fonti coperte.
"""
import json
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT  # retrieval/ is shipped inside the repository
CORPUS = Path(__file__).resolve().parent / "data" / "corpus_chunks.json"
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
from retrieval.search import BM25Index  # noqa: E402


@lru_cache(maxsize=1)
def corpus():
    return json.loads(CORPUS.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def index():
    return BM25Index(corpus())


# Espansione deterministica italiano -> inglese (le fonti sono in inglese, le domande spesso in italiano). [ENG-9]
GLOSSARY = {
    "derivata": "derivative", "derivate": "derivatives", "obiettivo": "objective", "complementare": "complementary",
    "ipotesi": "assumption assumptions hypothesis", "teorema": "theorem", "proposizione": "proposition",
    "lemma": "lemma", "corollario": "corollary", "equazione": "equation", "dimostrazione": "proof",
    "dimostra": "prove proof", "seme": "seed", "inferiore": "lower", "superiore": "upper", "limite": "bound limit",
    "prezzo": "price", "prezzi": "prices", "volatilità": "volatility", "convergenza": "convergence",
    "monotona": "monotone", "monotonia": "monotone monotonicity", "passo": "step", "passi": "steps",
    "riparazione": "repair", "iterazione": "iteration", "iterazioni": "iterations", "inversa": "inverse",
    "normale": "normal", "scadenza": "maturity expiry", "strike": "strike", "forward": "forward",
    "tabella": "table", "figura": "figure", "accuratezza": "accuracy", "errore": "error", "errori": "errors",
    "latenza": "latency", "pagina": "page", "codice": "code", "disponibile": "available availability",
    "condizionamento": "conditioning", "cancellazione": "cancellation", "saturo": "saturated upper bound",
    "ramo": "branch", "rami": "branches", "microscopico": "microscopic", "polish": "polish", "seed": "seed",
    "lucidatura": "polish", "intrinseco": "intrinsic", "valore": "value", "temporale": "time",
    "precisione": "precision", "doppia": "double", "arrotondamento": "rounding", "garanzia": "guarantee",
    "garantisce": "guarantee guarantees", "tre": "three", "fisso": "fixed", "fissi": "fixed",
    "approssimazione": "approximation", "asintotica": "asymptotic", "espansione": "expansion",
    "bibliografia": "references", "hardware": "hardware", "dataset": "dataset", "incoerenza": "inconsistent",
}


def expand_query(query):
    words = query.lower().replace("'", " ").split()
    extra = [GLOSSARY[w.strip(".,;:?!()")] for w in words if w.strip(".,;:?!()") in GLOSSARY]
    return query + (" " + " ".join(extra) if extra else "")


def search(query, k=6, expand=True):
    results, words = index().search(expand_query(query) if expand else query, top_k=k)
    hits = [dict(id=r["chunk"]["id"], source=r["chunk"]["source"], page=r["chunk"]["page"],
                 page_method=r["chunk"]["page_method"], section=r["chunk"]["section"], file=r["chunk"]["file"],
                 lines=r["chunk"]["lines"], score=round(r["score"], 3), coverage=round(r["coverage"], 3),
                 matched=r["matched"], text=r["chunk"]["text"]) for r in results]
    diag = dict(query=query, query_terms=words, k=k, n_hits=len(hits),
                sources=sorted({h["source"] for h in hits}), pages=sorted({(h["source"], h["page"]) for h in hits}),
                top_coverage=hits[0]["coverage"] if hits else 0.0,
                weak_match=(not hits) or hits[0]["coverage"] < 0.5)
    return hits, diag


def format_hits(hits):
    return "\n".join(f"[{h['id']}] {h['source']} · PDF p. {h['page']} ({h['page_method']}) · {h['section']} · "
                     f"{h['file']} righe {h['lines'][0]}-{h['lines'][1]} · score {h['score']}\n{h['text']}\n" for h in hits)


def by_id(pid):
    return next((c for c in corpus() if c["id"] == pid), None)


def main():
    import argparse
    ap = argparse.ArgumentParser(description="Ricerca BM25 nelle fonti T1")
    ap.add_argument("query")
    ap.add_argument("--k", type=int, default=6)
    a = ap.parse_args()
    hits, diag = search(a.query, max(1, min(a.k, 10)))
    print(format_hits(hits) or "Nessun passaggio trovato.")
    print(json.dumps({k: v for k, v in diag.items() if k != "pages"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
