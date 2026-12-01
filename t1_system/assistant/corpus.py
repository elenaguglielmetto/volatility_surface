"""Corpus delle fonti T1 per l'assistente (derivato dal costruttore del pilota ai_evaluation/pilot_arch_v1): passaggi dai sorgenti LaTeX di LF2026 v3 e CHS2024 v2, con la pagina del PDF.

Esecuzione (dalla cartella del progetto):
    python -m t1_system.assistant.corpus
Scrive t1_system/assistant/data/corpus_chunks.json e corpus_stats.json.

Scelte (tutte dichiarate nel README del pilota):
  - Il testo viene dal LaTeX (parole pulite). Il testo per pagina del PDF (PDFKit) incolla le parole su alcune pagine,
    il che renderebbe BM25 inaffidabile. Il PDF serve solo a ASSEGNARE LA PAGINA, confrontando il testo senza spazi.
  - Si includono: il testo stampato dei due .tex (per LF2026 da \\Title, perché il template MDPI mette titolo e
    abstract prima di \\begin{document}) e la .bbl di CHS (bibliografia). I commenti LaTeX NON
    stampati sono conservati ma marcati "[commento LaTeX non stampato]" (l'agente con accesso diretto li vede nel .tex).
  - Passaggi: paragrafi separati da righe vuote, uniti fino a ~120 parole e spezzati oltre ~300; un cambio di
    sezione chiude il passaggio.
  - Pagina: prima finestra di 40 caratteri del passaggio (senza markup e spazi) trovata su una pagina del PDF; se non
    trovata (es. solo formule), si eredita la pagina del passaggio precedente e lo si dichiara (page_method).
"""
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "method_specs" / "tools"))
from check_spec import norm_text, pdf_pages  # noqa: E402

OUT = Path(__file__).resolve().parent / "data"
SRC = {
    "LF2026": dict(pdf=ROOT / "papers/pdf/LF2026_ThiopheneIV__arXiv2605.22427v3.pdf",
                   files=[ROOT / "papers/source/LF2026_ThiopheneIV__arXiv2605.22427v3/thiophene_iv_mdpi.tex"]),
    "CHS2024": dict(pdf=ROOT / "papers/pdf/CHS2024_TighterIVBounds__arXiv2302.08758v2.pdf",
                    files=[ROOT / "papers/source/CHS2024_TighterIVBounds__arXiv2302.08758v2/BSIV-Bounds.tex",
                           ROOT / "papers/source/CHS2024_TighterIVBounds__arXiv2302.08758v2/BSIV-Bounds.bbl"]),
}
MIN_WORDS, MAX_WORDS, WIN = 120, 300, 40


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def strip_acc(s):
    return "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))


def detex(s):
    s = re.sub(r"\\(cite|citet|citep|ref|eqref|label)\{[^}]*\}", "", s)
    s = re.sub(r"\\bibinfo\{[^}]*\}", "", s)
    s = re.sub(r"\\[\"'`^~]\{?([A-Za-z])\}?", r"\1", s)
    s = re.sub(r"\\[A-Za-z]+\*?", " ", s)
    return s.replace("$", "").replace("{", "").replace("}", "").replace("~", " ").replace("--", "-")


def split_comment(line):
    """(testo stampato, commento non stampato) per una riga LaTeX; '\\%' non è un commento."""
    m = re.search(r"(?<!\\)%", line)
    return (line, "") if not m else (line[:m.start()], line[m.start() + 1:])


def heading(line):
    if "\\begin{thebibliography}" in line:
        return "References"
    m = re.match(r"\s*\\(section|subsection|subsubsection)\*?\{(.+)\}", line)
    return m.group(2) if m else None


def chunks_for(sid, path, pages_norm):
    lines = path.read_text(encoding="utf-8").splitlines()
    start = 0
    if path.suffix == ".tex":
        begin = next((i + 1 for i, l in enumerate(lines) if "\\begin{document}" in l), 0)
        title = next((i for i, l in enumerate(lines[:begin]) if l.lstrip().startswith("\\Title{")), None)
        start = title if title is not None else begin     # MDPI: titolo e abstract stanno prima di \begin{document}
    paras, cur, section = [], [], "Front matter" if path.suffix == ".tex" else "References"
    for i in range(start, len(lines)):
        raw = lines[i]
        h = heading(raw)
        if h:
            if cur:
                paras.append((section, cur))
            cur, section = [], h
        if raw.strip() == "":
            if cur:
                paras.append((section, cur))
            cur = []
            continue
        cur.append((i + 1, raw))
    if cur:
        paras.append((section, cur))
    # unisci paragrafi piccoli della stessa sezione, spezza i grandi
    merged, buf, buf_sec = [], [], None
    for sec, para in paras:
        if buf and (sec != buf_sec or sum(len(r.split()) for _, r in buf) >= MIN_WORDS):
            merged.append((buf_sec, buf))
            buf = []
        buf_sec = sec
        buf += para
        while sum(len(r.split()) for _, r in buf) > MAX_WORDS:
            acc, n = [], 0
            for ln in buf:
                acc.append(ln)
                n += len(ln[1].split())
                if n >= MAX_WORDS // 2:
                    break
            merged.append((buf_sec, acc))
            buf = buf[len(acc):]
    if buf:
        merged.append((buf_sec, buf))
    out = []
    for sec, para in merged:
        printed, comments = [], []
        for _, raw in para:
            p, c = split_comment(raw)
            printed.append(p)
            if c.strip():
                comments.append(c.strip())
        text = "\n".join(printed).strip()
        if comments:
            text += "\n[commento LaTeX non stampato: " + " | ".join(comments) + "]"
        key = norm_text(strip_acc(detex("\n".join(printed))))
        page = None
        for off in range(0, max(1, len(key) - WIN), 25):
            win = key[off:off + WIN]
            if len(win) < 20:
                break
            hits = [j + 1 for j, pg in enumerate(pages_norm) if win in pg]
            if len(hits) == 1:
                page = hits[0]
                break
        out.append(dict(source=sid, file=path.name, lines=[para[0][0], para[-1][0]], section=sec,
                        page=page, text=text, title=sec))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    all_chunks, stats = [], {}
    for sid, cfg in SRC.items():
        pages_norm = [norm_text(strip_acc(p)) for p in pdf_pages(str(cfg["pdf"]))]
        prev = 1
        for f in cfg["files"]:
            ch = chunks_for(sid, f, pages_norm)
            if f.suffix == ".bbl":       # bibliografia: ultima pagina del PDF che la contiene
                prev = len(pages_norm)
            for c in ch:
                if c["page"] is None:
                    c["page"], c["page_method"] = prev, "ereditata dal passaggio precedente"
                else:
                    c["page_method"] = "corrispondenza con il testo del PDF"
                    prev = c["page"]
            all_chunks += ch
            stats[f.name] = dict(sha256=sha(f), n_chunks=len(ch),
                                 n_page_matched=sum(c["page_method"].startswith("corr") for c in ch),
                                 lines_covered=sum(c["lines"][1] - c["lines"][0] + 1 for c in ch))
        stats[cfg["pdf"].name] = dict(sha256=sha(cfg["pdf"]), pages=len(pages_norm))
    for i, c in enumerate(all_chunks):
        c["id"] = f"P{i:04d}"
    (OUT / "corpus_chunks.json").write_text(json.dumps(all_chunks, indent=1, ensure_ascii=False), encoding="utf-8")
    (OUT / "corpus_stats.json").write_text(json.dumps(stats, indent=1), encoding="utf-8")
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
