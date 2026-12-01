"""Verifiche automatiche delle risposte dell'assistente: citazioni e numeri dello strumento.

check_citations: trova le citazioni "LF2026 ... p. N" / "CHS2024 ... p. N" e le frasi tra virgolette; controlla che la
  pagina esista e che ogni frase citata compaia davvero nella fonte (testo senza spazi, confrontato con il testo
  della pagina del PDF ±1 e con il sorgente LaTeX). NON verifica che la citazione sostenga l'affermazione (serve un
  giudizio): è un controllo di esistenza/fedeltà testuale.
check_numbers: ogni numero con almeno 8 cifre significative nella risposta deve comparire negli output di
  esecuzioni registrate dello strumento (altrimenti è segnalato come numero non tracciabile).
"""
import json
import re
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "method_specs" / "tools"))
PDFS = {"LF2026": ROOT / "papers/pdf/LF2026_ThiopheneIV__arXiv2605.22427v3.pdf",
        "CHS2024": ROOT / "papers/pdf/CHS2024_TighterIVBounds__arXiv2302.08758v2.pdf"}
NPAGES = {"LF2026": 26, "CHS2024": 12}


def _norm(s):
    s = unicodedata.normalize("NFKC", s)
    s = "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))
    s = s.replace("’", "'").replace("–", "-").replace("—", "-").replace("−", "-")
    return re.sub(r"\s+", "", s).lower()


@lru_cache(maxsize=1)
def _pages():
    from check_spec import pdf_pages
    return {k: [_norm(p) for p in pdf_pages(str(v))] for k, v in PDFS.items()}


@lru_cache(maxsize=1)
def _corpus_text():
    from t1_system.assistant.rag import corpus
    out = {}
    for c in corpus():
        out.setdefault(c["source"], []).append(_norm(c["text"]))
    return {k: "".join(v) for k, v in out.items()}


CIT = re.compile(r"(LF2026|CHS2024)[^.;\n]{0,80}?\bp(?:p|ag)?\.\s*(\d+)(?:\s*[-–]\s*(\d+))?", re.I)
QUOTE = re.compile(r"[\"“«]([^\"”»]{12,200})[\"”»]")


def check_citations(answer):
    cites, quotes = [], []
    for m in CIT.finditer(answer):
        src = m.group(1).upper()
        p1 = int(m.group(2))
        p2 = int(m.group(3)) if m.group(3) else p1
        cites.append(dict(source=src, pages=[p1, p2], page_exists=1 <= p1 <= NPAGES[src] and 1 <= p2 <= NPAGES[src]))
    pages, ctext = _pages(), _corpus_text()
    for m in QUOTE.finditer(answer):
        q = _norm(m.group(1))
        if len(q) < 12:
            continue
        found = [(s, i + 1) for s, pl in pages.items() for i, p in enumerate(pl) if q in p]
        in_src = [s for s, t in ctext.items() if q in t]
        quotes.append(dict(quote=m.group(1)[:120], found_in_pdf=found[:3], found_in_latex=in_src,
                           verified=bool(found or in_src)))
    return dict(citations=cites, n_citations=len(cites), n_bad_pages=sum(not c["page_exists"] for c in cites),
                quotes=quotes, n_quotes=len(quotes), n_unverified_quotes=sum(not q["verified"] for q in quotes))


NUM = re.compile(r"(?<![\w.])-?\d+\.\d{7,}(?:e-?\d+)?|(?<![\w.])-?\d\.\d{7,}e-?\d+")


def _tool_floats(obj, out):
    if isinstance(obj, float):
        out.append(obj)
    elif isinstance(obj, dict):
        for v in obj.values():
            _tool_floats(v, out)
    elif isinstance(obj, list):
        for v in obj:
            _tool_floats(v, out)
    return out


def check_numbers(answer, tool_records):
    """Un numero lungo è tracciabile se coincide con un output dello strumento troncato o arrotondato alle sue cifre."""
    vals = _tool_floats([r.get("result") for r in tool_records], [])
    nums = set(NUM.findall(answer))
    untraced = []
    for n in nums:
        x = float(n)
        mant = n.lower().split("e")[0]
        dec = len(mant.split(".")[1]) if "." in mant else 0
        exp = int(n.lower().split("e")[1]) if "e" in n.lower() else 0
        half = 10.0 ** (exp - dec)          # un'unità sull'ultima cifra (tolleranza di troncamento/arrotondamento)
        if not any(abs(x - v) <= half for v in vals):
            untraced.append(n)
    return dict(n_long_numbers=len(nums), untraced=sorted(untraced))
