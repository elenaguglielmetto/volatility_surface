"""KAG: recupero aumentato da un grafo di conoscenza ESPLICITO (networkx) su paper, risultati, equazioni, schede,
deviazioni, decisioni, codice e test di T1.

Costruzione (build_graph), solo da artefatti esistenti e verificabili:
  paper        LF2026, CHS2024
  passage      passaggi del corpus (t1_system/assistant/data/corpus_chunks.json), testo VERBATIM delle fonti
  result       Theorem/Proposition/Lemma/Corollary/Remark citati nelle schede, per paper
  equation     equazioni citate nelle schede, per paper
  source_claim voci S delle schede: metadati (paper, pagina, equazioni) + ancora verbatim; il testo 'content' è una
               PARAFRASI AI (DRAFT) e non viene mai mostrato in modalità 'paper'
  ai_deduction voci I (deduzioni AI, DRAFT)       ambiguity  voci A (+ A38-A41)
  impl_choice  voci C                               deviation  DV1-DV8      decision  ENG-1...
  question     Q1... (OPEN_QUESTIONS.md)            code       funzioni/classi (AST)   test  funzioni di test (AST)
Archi tipizzati: contains (paper->passage), evidenced_by (source_claim->passage, per ancora verbatim), about
  (voce->result/equation), refers_to (voce->voce citata nel testo), deviates_from (DV->voce), implements (code->voce),
  tests (test->code), checks (test->voce), part_of (result/equation->paper).

Interrogazione (query): semi = BM25 sul testo dei nodi + riconoscimento esplicito di ID (S47, DV5, Q4, A41, ENG-2),
equazioni ('eq. (15)', '(A28)') e risultati ('Theorem A1', 'Proposition 6'); espansione di 1-2 passi lungo gli archi;
uscita a strati SEPARATI: prove testuali delle fonti / nodi-affermazione / deduzioni AI / ambiguità / implementazione
/ domande aperte / relazioni. mode='paper' restringe a paper, risultati, equazioni, passaggi e metadati delle
affermazioni (nessun contenuto prodotto dal progetto).
"""
import ast
import json
import re
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

import networkx as nx

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT.parent
GRAPH_PATH = Path(__file__).resolve().parent / "data" / "kag_graph.json"
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
from retrieval.search import BM25Index  # noqa: E402

SPEC_FILES = sorted((ROOT / "method_specs").glob("T1_ThiopheneIV_SPEC*.md"))
CODE_FILES = (sorted((ROOT / "t1_core").glob("*.py")) + [ROOT / "t1_baselines/baselines.py", ROOT / "t1_lbr/__init__.py"]
              + sorted((ROOT / "t1_system/engine").glob("*.py")) + sorted((ROOT / "t1_system/market").glob("*.py")))
TEST_FILES = (sorted((ROOT / "t1_core/tests").glob("test_*.py")) + sorted((ROOT / "t1_baselines/tests").glob("test_*.py"))
              + sorted((ROOT / "t1_system/tests").glob("test_*.py")))
ID_RE = re.compile(r"(?<![(\w.])(?:P\d\s)?([SIAC]\d{2})\b")
DV_RE = re.compile(r"\bDV([1-9])\b")
Q_RE = re.compile(r"\bQ(\d{1,2})\b")
ENG_RE = re.compile(r"\bENG-(\d+)\b")
EQ_RE = re.compile(r"eq\.\s*\((A?\d{1,2})\)|\((A\d{1,2})\)")
RES_RE = re.compile(r"\b(Theorem|Proposition|Lemma|Corollary|Remark)\s+(A?\d+(?:\.\d+)?)")
PAPER_RE = re.compile(r"\b(LF2026|CHS2024)\b")
PAGE_RE = re.compile(r"\bp\.\s*(\d+)")


def _norm(s):
    s = unicodedata.normalize("NFKC", s)
    s = "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]", "", s.lower())


def _field(body, name):
    m = re.search(rf"\*\*{name}:\*\*\s*(.+?)(?=\n- \*\*|\n### |\Z)", body, re.S)
    return m.group(1).strip() if m else ""


def _paper_of(text, default=None):
    m = PAPER_RE.search(text)
    return m.group(1) if m else default


def build_graph():
    from t1_system.assistant.rag import corpus
    G = nx.MultiDiGraph()
    chunks = corpus()
    for p in ("LF2026", "CHS2024"):
        G.add_node(p, type="paper", label=p, text=p)
    for c in chunks:
        G.add_node(c["id"], type="passage", label=f"{c['source']} p. {c['page']} · {c['section']}", text=c["text"],
                   source=c["source"], page=c["page"], lines=c["lines"], file=c["file"])
        G.add_edge(c["source"], c["id"], type="contains")
    norm_chunks = [(c["id"], _norm(c["text"])) for c in chunks]

    def ensure(nid, **attrs):
        if nid not in G:
            G.add_node(nid, **attrs)

    def link_results(nid, text, paper):
        for kind, num in RES_RE.findall(text):
            rid = f"{paper}:{kind} {num}"
            ensure(rid, type="result", label=f"{kind} {num} ({paper})", text=f"{kind} {num}", paper=paper)
            G.add_edge(rid, paper, type="part_of")
            G.add_edge(nid, rid, type="about")
        for a, b in EQ_RE.findall(text):
            eq = a or b
            eid = f"{paper}:eq ({eq})"
            ensure(eid, type="equation", label=f"eq. ({eq}) ({paper})", text=f"equation ({eq})", paper=paper)
            G.add_edge(eid, paper, type="part_of")
            G.add_edge(nid, eid, type="about")

    # ---- schede: S/I/A (titoli ###) e C (tabelle)
    pending_refs = []
    for f in SPEC_FILES:
        if "verification" in f.name:
            continue
        md = f.read_text(encoding="utf-8")
        for m in re.finditer(r"^### ([SIA]\d{2}) — (.+?)\n(.*?)(?=^### |^## |\Z)", md, re.S | re.M):
            sid, title, body = m.group(1), m.group(2).strip(), m.group(3)
            fonte, anchor = _field(body, "Fonte"), (re.search(r"\*\*Ancora:\*\* `([^`]+)`", body) or [None, None])[1]
            content = _field(body, "Contenuto") or body.strip()[:1200]
            paper = _paper_of(fonte, _paper_of(content, "LF2026"))
            page = PAGE_RE.search(fonte)
            typ = {"S": "source_claim", "I": "ai_deduction", "A": "ambiguity"}[sid[0]]
            G.add_node(sid, type=typ, label=f"{sid} — {title}", text=f"{title}. {content}", content=content,
                       paper=paper, page=int(page.group(1)) if page else None, fonte=fonte, anchor=anchor,
                       spec_file=f.name, review="DRAFT")
            link_results(sid, fonte + " " + (content if typ != "source_claim" else ""), paper)
            if anchor:
                a = _norm(anchor)
                for cid, t in norm_chunks:
                    if a and a in t and G.nodes[cid]["source"] == paper:
                        G.add_edge(sid, cid, type="evidenced_by")
            pending_refs.append((sid, body))
        for m in re.finditer(r"^\| (C\d{2}) \| (.+?) \| (.+?) \| (.+?) \|\s*$", md, re.M):
            cid, what, paper_says, todo = m.groups()
            G.add_node(cid, type="impl_choice", label=f"{cid} — {what}", text=f"{what}. Paper: {paper_says}. Scelta: {todo}",
                       spec_file=f.name, review="DRAFT")
            pending_refs.append((cid, paper_says + " " + todo))
    # ---- A38-A41 (fuori dalle schede)
    extra_src = [ROOT / "method_specs/T1_IMPLEMENTATION_READINESS.md", ROOT / "t1_core/README.md",
                 ROOT / "t1_core/reference/LF2026_reference_cases.md", ROOT / "t1_core/A41_INVESTIGATION.md"]
    for f in extra_src:
        if not f.exists():
            continue
        txt = f.read_text(encoding="utf-8")
        for aid in ("A38", "A39", "A40", "A41"):
            m = re.search(rf"\*\*{aid}\b[^\n]*(?:\n(?!\n)[^\n]*){{0,6}}", txt)
            if m and aid not in G:
                G.add_node(aid, type="ambiguity", label=f"{aid} — {m.group(0)[:80]}", text=m.group(0), source_file=f.name,
                           review="DRAFT")
                pending_refs.append((aid, m.group(0)))
    # ---- deviazioni DV
    rd = (ROOT / "method_specs/T1_IMPLEMENTATION_READINESS.md").read_text(encoding="utf-8")
    for m in re.finditer(r"^\| (DV\d) \| (.+?) \| (.+?) \|\s*$", rd, re.M):
        did, what, why = m.groups()
        G.add_node(did, type="deviation", label=f"{did} — {what[:80]}", text=f"{what}. Motivo: {why}", review="DRAFT")
        for ref in ID_RE.findall(what + " " + why):
            pending_refs.append((did, ref))
        pending_refs.append((did, what + " " + why))
    # ---- domande aperte
    oq = (ROOT / "research_questions/OPEN_QUESTIONS.md").read_text(encoding="utf-8")
    for m in re.finditer(r"^\| Q(\d+) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \|\s*$", oq, re.M):
        qn, q, why, where, status = m.groups()
        G.add_node(f"Q{qn}", type="question", label=f"Q{qn} — {q[:80]}", text=f"{q} ({why})", status=status)
    # ---- decisioni ingegneristiche
    dec = ROOT / "docs/T1_DECISIONS.md"
    if dec.exists():
        for m in re.finditer(r"^### (ENG-\d+) — (.+?)\n(.*?)(?=^### |^## |\Z)", dec.read_text(encoding="utf-8"), re.S | re.M):
            G.add_node(m.group(1), type="decision", label=f"{m.group(1)} — {m.group(2)}", text=m.group(2) + ". " + m.group(3).strip())
            pending_refs.append((m.group(1), m.group(3)))
    # ---- riferimenti tra voci
    for src, text in pending_refs:
        for ref in sorted(set(ID_RE.findall(text))):
            if ref in G and ref != src:
                G.add_edge(src, ref, type="deviates_from" if G.nodes[src]["type"] == "deviation" else "refers_to")
        for n in sorted(set(DV_RE.findall(text))):
            if f"DV{n}" in G and f"DV{n}" != src:
                G.add_edge(src, f"DV{n}", type="refers_to")
        for n in sorted(set(Q_RE.findall(text))):
            if f"Q{n}" in G:
                G.add_edge(src, f"Q{n}", type="refers_to")
    # ---- codice e test (AST)
    code_names = {}
    for f in CODE_FILES:
        tree = ast.parse(f.read_text(encoding="utf-8"))
        mod = f"code:{f.relative_to(ROOT)}"
        mdoc = ast.get_docstring(tree) or ""
        G.add_node(mod, type="code", label=str(f.relative_to(ROOT)), text=mdoc[:1500], file=str(f.relative_to(ROOT)))
        _link_refs(G, mod, mdoc, "implements")
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                nid = f"{mod}::{node.name}"
                doc = ast.get_docstring(node) or ""
                G.add_node(nid, type="code", label=f"{f.relative_to(ROOT)}::{node.name}", text=f"{node.name}. {doc[:800]}",
                           file=str(f.relative_to(ROOT)), line=node.lineno)
                G.add_edge(nid, mod, type="part_of")
                _link_refs(G, nid, doc, "implements")
                code_names.setdefault(node.name, []).append(nid)
    for f in TEST_FILES:
        tree = ast.parse(f.read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                nid = f"test:{f.relative_to(ROOT)}::{node.name}"
                doc = ast.get_docstring(node) or ""
                G.add_node(nid, type="test", label=f"{f.relative_to(ROOT)}::{node.name}", text=f"{node.name}. {doc[:600]}",
                           file=str(f.relative_to(ROOT)), line=node.lineno)
                _link_refs(G, nid, doc, "checks")
                called = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)} | \
                         {n.attr for n in ast.walk(node) if isinstance(n, ast.Attribute)}
                for name in sorted(called & set(code_names)):
                    for cid in code_names[name]:
                        G.add_edge(nid, cid, type="tests")
    return G


def _link_refs(G, nid, text, etype):
    for ref in sorted(set(ID_RE.findall(text))):
        if ref in G:
            G.add_edge(nid, ref, type=etype)
    for n in sorted(set(DV_RE.findall(text))):
        if f"DV{n}" in G:
            G.add_edge(nid, f"DV{n}", type=etype)
    for n in sorted(set(ENG_RE.findall(text))):
        if f"ENG-{n}" in G:
            G.add_edge(nid, f"ENG-{n}", type=etype)


def save(G, path=GRAPH_PATH):
    data = nx.node_link_data(G, edges="links")
    path.write_text(json.dumps(data, ensure_ascii=False, default=str), encoding="utf-8")
    return path


@lru_cache(maxsize=1)
def load(path=str(GRAPH_PATH)):
    return nx.node_link_graph(json.loads(Path(path).read_text(encoding="utf-8")), directed=True, multigraph=True,
                              edges="links")


def stats(G):
    from collections import Counter
    return dict(nodes=G.number_of_nodes(), edges=G.number_of_edges(),
                node_types=dict(Counter(d["type"] for _, d in G.nodes(data=True))),
                edge_types=dict(Counter(d["type"] for *_, d in G.edges(data=True))),
                source_claims_with_evidence=sum(1 for n, d in G.nodes(data=True) if d["type"] == "source_claim"
                                                and any(e["type"] == "evidenced_by" for *_, e in G.out_edges(n, data=True))),
                source_claims=sum(1 for _, d in G.nodes(data=True) if d["type"] == "source_claim"))


PAPER_TYPES = {"paper", "result", "equation", "source_claim", "passage"}


def query(question, mode="full", k_seeds=8, max_nodes=30, max_passages=8, G=None):
    """Sottografo pertinente con strati separati. mode: 'full' | 'paper'."""
    G = G or load()
    allowed = PAPER_TYPES if mode == "paper" else None
    nodes = [(n, d) for n, d in G.nodes(data=True) if d["type"] != "passage" and (allowed is None or d["type"] in allowed)]
    idx = BM25Index([{"text": d.get("text", ""), "title": d.get("label", ""), "id": n} for n, d in nodes])
    hits, _ = idx.search(question, top_k=k_seeds)
    seeds = [h["chunk"]["id"] for h in hits]
    explicit = set(ID_RE.findall(question)) | {f"DV{n}" for n in DV_RE.findall(question)} | \
        {f"Q{n}" for n in Q_RE.findall(question)} | {f"ENG-{n}" for n in ENG_RE.findall(question)}
    for kind, num in RES_RE.findall(question):
        explicit |= {f"{p}:{kind} {num}" for p in ("LF2026", "CHS2024")}
    for a, b in EQ_RE.findall(question):
        explicit |= {f"{p}:eq ({a or b})" for p in ("LF2026", "CHS2024")}
    seeds = [s for s in explicit if s in G and (allowed is None or G.nodes[s]["type"] in allowed)] + seeds
    selected, frontier = list(dict.fromkeys(seeds)), list(dict.fromkeys(seeds))
    for _hop in range(2):
        nxt = []
        for n in frontier:
            for nb in list(G.successors(n)) + list(G.predecessors(n)):
                t = G.nodes[nb]["type"]
                if t in ("passage", "paper") or (allowed is not None and t not in allowed):
                    continue
                if nb not in selected and len(selected) < max_nodes:
                    selected.append(nb)
                    nxt.append(nb)
        frontier = nxt
    # prove testuali: passaggi collegati alle affermazioni selezionate, poi BM25 sui passaggi come complemento
    passages = []
    for n in selected:
        for _, p, e in G.out_edges(n, data=True):
            if e["type"] == "evidenced_by" and p not in passages:
                passages.append(p)
    if len(passages) < max_passages:
        from t1_system.assistant.rag import search
        for h in search(question, k=max_passages)[0]:
            if h["id"] not in passages:
                passages.append(h["id"])
    passages = passages[:max_passages]
    layers = {k: [] for k in ("source_evidence", "source_claims", "ai_deductions", "ambiguities", "implementation",
                              "open_questions", "results_equations")}
    for p in passages:
        d = G.nodes[p]
        layers["source_evidence"].append(dict(id=p, source=d["source"], page=d["page"], lines=d["lines"], text=d["text"]))
    for n in selected:
        d = G.nodes[n]
        t = d["type"]
        if t == "source_claim":
            item = dict(id=n, paper=d.get("paper"), page=d.get("page"), fonte=d.get("fonte"), anchor=d.get("anchor"),
                        evidence=[p for _, p, e in G.out_edges(n, data=True) if e["type"] == "evidenced_by"])
            if mode == "full":
                item["ai_paraphrase_DRAFT"] = d.get("content")
            layers["source_claims"].append(item)
        elif t in ("result", "equation"):
            layers["results_equations"].append(dict(id=n, label=d["label"]))
        elif t == "ai_deduction":
            layers["ai_deductions"].append(dict(id=n, label=d["label"], text=d.get("content", d["text"])[:900]))
        elif t == "ambiguity":
            layers["ambiguities"].append(dict(id=n, label=d["label"], text=d.get("content", d["text"])[:900]))
        elif t in ("impl_choice", "deviation", "decision", "code", "test"):
            layers["implementation"].append(dict(id=n, type=t, label=d["label"], text=d["text"][:500]))
        elif t == "question":
            layers["open_questions"].append(dict(id=n, label=d["label"], status=d.get("status")))
    sel = set(selected)
    rel = [dict(src=u, dst=v, type=e["type"]) for u, v, e in G.edges(data=True) if u in sel and v in sel]
    return dict(mode=mode, seeds=seeds[:k_seeds + len(explicit)], layers=layers, relations=rel[:80])


def format_result(r):
    L = [f"# KAG (modalità {r['mode']})", ""]
    lay = r["layers"]
    L += ["## Prove testuali delle fonti (verbatim)"] + \
         [f"[{e['id']}] {e['source']} · PDF p. {e['page']} · righe {e['lines'][0]}-{e['lines'][1]}\n{e['text']}\n"
          for e in lay["source_evidence"]]
    L += ["## Nodi-affermazione delle fonti (metadati; ancora verbatim)"] + \
         [f"- {c['id']}: {c['paper']} p. {c['page']} · {c['fonte']} · ancora: \"{c['anchor']}\" · prove: {c['evidence']}"
          + (f"\n  parafrasi AI (DRAFT): {c['ai_paraphrase_DRAFT'][:400]}" if c.get("ai_paraphrase_DRAFT") else "")
          for c in lay["source_claims"]]
    L += ["## Risultati ed equazioni collegati"] + [f"- {x['label']}" for x in lay["results_equations"]]
    if r["mode"] == "full":
        L += ["## Deduzioni AI (DRAFT, non fonti)"] + [f"- {x['label']}: {x['text'][:400]}" for x in lay["ai_deductions"]]
        L += ["## Ambiguità e lacune (DRAFT)"] + [f"- {x['label']}: {x['text'][:400]}" for x in lay["ambiguities"]]
        L += ["## Implementazione (scelte, deviazioni, decisioni, codice, test)"] + \
             [f"- [{x['type']}] {x['label']}" for x in lay["implementation"]]
        L += ["## Domande aperte"] + [f"- {x['label']} [{x['status']}]" for x in lay["open_questions"]]
    L += ["## Relazioni tra i nodi selezionati"] + [f"- {e['src']} --{e['type']}--> {e['dst']}" for e in r["relations"][:40]]
    return "\n".join(L)


def main():
    import argparse
    ap = argparse.ArgumentParser(description="KAG: interrogazione del grafo di conoscenza T1")
    ap.add_argument("question", nargs="?")
    ap.add_argument("--mode", default="full", choices=["full", "paper"])
    ap.add_argument("--build", action="store_true")
    a = ap.parse_args()
    if a.build:
        G = build_graph()
        save(G)
        print(json.dumps(stats(G), indent=1))
        return
    print(format_result(query(a.question, mode=a.mode)))


if __name__ == "__main__":
    main()
