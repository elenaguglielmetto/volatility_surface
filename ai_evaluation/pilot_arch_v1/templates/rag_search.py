"""Ricerca dei passaggi (RAG, BM25) sui documenti originali LF2026 v3 e CHS2024 v2.

Uso:
    python rag_search.py "domanda o parole chiave" [--k 6]
Stampa i k passaggi più pertinenti con fonte, pagina del PDF, sezione e righe del sorgente LaTeX.
Ogni ricerca è registrata in retrieval_log.jsonl (nella cartella di lavoro).
Motore: BM25Index del prototipo RAG esistente (AI_Derivatives_Assistant/retrieval/search.py), importato senza modifiche.
"""
import argparse
import datetime
import json
import sys
from pathlib import Path

RETRIEVAL_REPO = Path("__RETRIEVAL_REPO__")    # sostituito alla creazione dello spazio di lavoro
CORPUS = Path("__CORPUS_PATH__")
sys.path.insert(0, str(RETRIEVAL_REPO))
from retrieval.search import BM25Index  # noqa: E402

_INDEX = None


def index():
    global _INDEX
    if _INDEX is None:
        _INDEX = BM25Index(json.loads(CORPUS.read_text(encoding="utf-8")))
    return _INDEX


def search(query, k=6):
    results, words = index().search(query, top_k=k)
    return results, words


def format_results(results):
    out = []
    for r in results:
        c = r["chunk"]
        out.append(f"[{c['id']}] {c['source']} · PDF p. {c['page']} ({c['page_method']}) · sezione: {c['section']} · "
                   f"{c['file']} righe {c['lines'][0]}-{c['lines'][1]} · score {r['score']:.2f}\n{c['text']}\n")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("--k", type=int, default=6)
    a = ap.parse_args()
    k = max(1, min(a.k, 10))
    results, words = search(a.query, k)
    print(format_results(results) if results else "Nessun passaggio trovato.")
    with open(Path.cwd() / "retrieval_log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"time": datetime.datetime.now().isoformat(timespec="seconds"), "query": a.query, "k": k,
                            "ids": [r["chunk"]["id"] for r in results],
                            "scores": [round(r["score"], 3) for r in results]}, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
