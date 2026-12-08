"""KAG per T2: grafo di conoscenza esplicito (networkx) su fonti, scheda, decisioni, codice e test di T2.

Stessa impostazione del KAG di T1 (t1_system/assistant/kag.py), che resta invariato:
  paper      M2023, MM2023, M2022, GJ2014, CRW2020
  passage    passaggi del corpus T2 (t2_grid/assistant_data/corpus_chunks.json), testo VERBATIM delle fonti
  result     Lemma/Proposition/Theorem/Remark/Definition/Example citati nella scheda, per paper
  spec       voci della scheda method_specs/T2_COORDINATES_GRID_SPEC.md (C1…D2): testo scritto dal progetto
  decision   T2-D1… (docs/T2_DECISIONS.md)
  code       funzioni e classi di t2_grid (AST)            test   funzioni di test (AST)
Archi: contains (paper->passage), evidenced_by (spec->passage che contiene la citazione verbatim), about
  (spec->result), part_of (result->paper), refers_to (spec/decision->spec citata), implements (code->spec che lo
  nomina), tests (test->code).
query(mode="paper"): semi BM25 sui passaggi + riconoscimento esplicito di risultati ("Lemma 2.1", "Remark 2.4"),
espansione di un passo: per i passaggi seme anche il passaggio precedente e successivo della stessa fonte; i
risultati richiamati portano ai passaggi della pagina citata. Uscita a strati separati; in modalità 'paper' NESSUN
contenuto prodotto dal progetto (solo testo delle fonti e relazioni). mode="full" aggiunge scheda, decisioni, codice.
"""
import ast
import json
import re
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

import networkx as nx

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT.parent):
    if str(p) not in sys.path:
        sys.path.append(str(p))
from retrieval.search import BM25Index  # noqa: E402

DATA = Path(__file__).resolve().parent / "assistant_data"
GRAPH_PATH = DATA / "kag_graph.json"
SPEC = ROOT / "method_specs/T2_COORDINATES_GRID_SPEC.md"
DECISIONS = ROOT / "docs/T2_DECISIONS.md"
CODE_FILES = sorted((ROOT / "t2_grid").glob("*.py"))
TEST_FILES = sorted((ROOT / "t2_grid/tests").glob("test_*.py"))
PAPERS = ("M2023", "MM2023", "M2022", "GJ2014", "CRW2020")
PAPER_RE = re.compile(r"\b(M2023|MM2023|M2022|GJ2014|CRW2020)\b")
RES_RE = re.compile(r"\b(Lemma|Proposition|Theorem|Remark|Definition|Example|Corollary)\s+(\d+(?:\.\d+)?)")
PAGE_RE = re.compile(r"\bpp?\.\s*(\d+)")
SPEC_ID_RE = re.compile(r"\*\*([A-Z]\d)\s+—")
QUOTE_RE = re.compile(r'"([^"]{12,300})"')


def _norm(s):
    s = unicodedata.normalize("NFKC", s)
    s = "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]", "", s.lower())


def build_graph():
    G = nx.MultiDiGraph()
    chunks = json.loads((DATA / "corpus_chunks.json").read_text(encoding="utf-8"))
    for p in PAPERS:
        G.add_node(p, type="paper", label=p, text=p)
    normtext = {}
    for c in chunks:
        G.add_node(c["id"], type="passage", label=f"{c['source']} p. {c['page']} · {c['section'][:60]}", text=c["text"],
                   source=c["source"], page=c["page"], lines=c["lines"])
        G.add_edge(c["source"], c["id"], type="contains")
        normtext[c["id"]] = _norm(c["text"])
    # voci della scheda
    spec = SPEC.read_text(encoding="utf-8")
    blocks = re.split(r"(?=\*\*[A-Z]\d\s+—)", spec)
    for b in blocks[1:]:
        sid = SPEC_ID_RE.match(b).group(1)
        text = b.split("\n## ")[0].strip()
        G.add_node(f"spec:{sid}", type="spec", label=f"{sid} — {text[2:90]}", text=text)
        papers = PAPER_RE.findall(text)
        for q in QUOTE_RE.findall(text):
            nq = _norm(q)
            for cid, t in normtext.items():
                if nq and nq in t:
                    G.add_edge(f"spec:{sid}", cid, type="evidenced_by", quote=q)
        for kind, num in RES_RE.findall(text):
            src = papers[0] if papers else None
            if src:
                rid = f"{src}:{kind} {num}"
                if rid not in G:
                    G.add_node(rid, type="result", label=f"{src} {kind} {num}", text=f"{src} {kind} {num}")
                    G.add_edge(rid, src, type="part_of")
                G.add_edge(f"spec:{sid}", rid, type="about")
                pg = PAGE_RE.search(text[text.find(f"{kind} {num}"):text.find(f"{kind} {num}") + 40])
                if pg:
                    for c in chunks:
                        if c["source"] == src and c["page"] == int(pg.group(1)):
                            G.add_edge(rid, c["id"], type="stated_on_page")
    # decisioni
    dec = DECISIONS.read_text(encoding="utf-8")
    for b in re.split(r"(?=^### T2-D\d+)", dec, flags=re.M)[1:]:
        did = re.match(r"### (T2-D\d+)", b).group(1)
        G.add_node(did, type="decision", label=b.splitlines()[0][4:100], text=b.strip())
        for p in set(PAPER_RE.findall(b)):
            G.add_edge(did, p, type="refers_to")
    # codice e test
    names = {}
    for f in CODE_FILES:
        tree = ast.parse(f.read_text(encoding="utf-8"))
        for n in tree.body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                cid = f"code:t2_grid/{f.name}::{n.name}"
                G.add_node(cid, type="code", label=cid, text=(ast.get_docstring(n) or "")[:600])
                names[n.name] = cid
                for p in set(PAPER_RE.findall(ast.get_docstring(n) or "")):
                    G.add_edge(cid, p, type="refers_to")
    for sid in [n for n in G if n.startswith("spec:")]:
        for name, cid in names.items():
            if f"`{name}`" in G.nodes[sid]["text"]:
                G.add_edge(cid, sid, type="implements")
    for f in TEST_FILES:
        src = f.read_text(encoding="utf-8")
        tree = ast.parse(src)
        for n in tree.body:
            if isinstance(n, ast.FunctionDef) and n.name.startswith("test_"):
                tid = f"test:t2_grid/tests/{f.name}::{n.name}"
                body = ast.get_source_segment(src, n) or ""
                G.add_node(tid, type="test", label=tid, text=(ast.get_docstring(n) or n.name)[:400])
                for name, cid in names.items():
                    if re.search(rf"\b{re.escape(name)}\b", body):
                        G.add_edge(tid, cid, type="tests")
    return G


def save(G=None):
    G = G or build_graph()
    data = nx.node_link_data(G, edges="links")
    GRAPH_PATH.write_text(json.dumps(data, indent=0, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    return G


@lru_cache(maxsize=1)
def load():
    return nx.node_link_graph(json.loads(GRAPH_PATH.read_text(encoding="utf-8")), edges="links", multigraph=True,
                              directed=True)


def stats(G=None):
    G = G or load()
    from collections import Counter
    return {"nodes": G.number_of_nodes(), "edges": G.number_of_edges(),
            "node_types": dict(Counter(d["type"] for _, d in G.nodes(data=True))),
            "edge_types": dict(Counter(d["type"] for *_, d in G.edges(data=True)))}


@lru_cache(maxsize=2)
def _index(mode):
    G = load()
    keep = ("passage",) if mode == "paper" else ("passage", "spec", "decision", "code")
    nodes = [n for n, d in G.nodes(data=True) if d["type"] in keep]
    return BM25Index([{"id": n, "text": G.nodes[n]["text"], "title": G.nodes[n]["label"]} for n in nodes])


def query(question, mode="paper", k_seeds=6, max_passages=10):
    from t2_grid.assistant import expand
    G = load()
    res, _ = _index(mode).search(expand(question), top_k=k_seeds)
    seeds = [r["chunk"]["id"] for r in res]
    passages, rel, other = [], [], []
    # risultati nominati esplicitamente -> passaggi della pagina citata
    for kind, num in RES_RE.findall(question):
        for rid in [n for n in G if G.nodes[n]["type"] == "result" and n.endswith(f"{kind} {num}")]:
            for _, cid, d in G.out_edges(rid, data=True):
                if d["type"] == "stated_on_page" and cid not in passages:
                    passages.append(cid)
                    rel.append(f"{G.nodes[rid]['label']} → enunciato a {G.nodes[cid]['label']}")
    by_src = {}
    for n, d in G.nodes(data=True):
        if d["type"] == "passage":
            by_src.setdefault(d["source"], []).append(n)
    for s in seeds:
        d = G.nodes[s]
        if d["type"] == "passage":
            lst = sorted(by_src[d["source"]], key=lambda n: G.nodes[n]["lines"][0])
            i = lst.index(s)
            for n in lst[max(0, i - 1):i + 2]:
                if n not in passages:
                    passages.append(n)
            for u, _, ed in G.in_edges(s, data=True):
                if ed["type"] == "evidenced_by" and mode == "full":
                    other.append(u)
        elif mode == "full":
            other.append(s)
    passages = passages[:max_passages]
    layers = {"source_evidence": [dict(id=n, source=G.nodes[n]["source"], page=G.nodes[n]["page"],
                                       section=G.nodes[n]["label"], text=G.nodes[n]["text"]) for n in passages],
              "relations": rel}
    if mode == "full":
        layers["project"] = [dict(id=n, type=G.nodes[n]["type"], label=G.nodes[n]["label"], text=G.nodes[n]["text"][:800])
                             for n in dict.fromkeys(other)]
    return {"question": question, "mode": mode, "seeds": seeds, "layers": layers}


def format_result(r):
    L = [f"### Prove testuali dalle fonti ({len(r['layers']['source_evidence'])} passaggi verbatim)"]
    for e in r["layers"]["source_evidence"]:
        L.append(f"[{e['id']}] {e['source']} · PDF p. {e['page']} · {e['section']}\n{e['text']}\n")
    if r["layers"]["relations"]:
        L.append("### Relazioni nel grafo")
        L += [f"- {x}" for x in r["layers"]["relations"]]
    if r["layers"].get("project"):
        L.append("### Contenuto del progetto (scheda, decisioni, codice: NON è testo delle fonti)")
        L += [f"- [{e['id']}] {e['label']}\n{e['text']}" for e in r["layers"]["project"]]
    return "\n".join(L)


if __name__ == "__main__":
    if sys.argv[1:] == ["build"]:
        save()
        print(json.dumps(stats(), indent=1))
    else:
        print(format_result(query(" ".join(sys.argv[1:]), mode="paper")))
