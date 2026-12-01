"""Banco di valutazione delle architetture AI (diretto, RAG, CAG, KAG) sul dataset v2.1 — spazi di lavoro isolati.

    python -m t1_system.assistant.eval_harness make WORK_DIR
    python -m t1_system.assistant.eval_harness verify WORK_DIR
Scrive ai_evaluation/arch_eval_v1/{WORKSPACE_MANIFEST.json, EQUIVALENCE_REPORT.md}.

Protocollo (identico per le 4 architetture): stesse 28 domande (27 eleggibili + AM05 come sensibilità; AS03/AS05
escluse), stessa divisione in due metà da 14, stesse regole, stesso strumento T1 (t1_core.api, quello con cui il
dataset v2.1 è stato costruito), stesse fonti con impronte. Cambia SOLO l'accesso alle fonti:
  direct  PDF + LaTeX in sources/
  rag     rag_search.py (BM25 + glossario IT->EN), max 6 ricerche per domanda, + recupero iniziale k=8
  cag     un solo file CAG_CONTEXT.md con il testo stampato completo dei due paper (contesto fisso)
  kag     kag_query.py (grafo, modalità 'paper'), max 6 interrogazioni per domanda, + risultato iniziale
"""
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ai_evaluation/arch_eval_v1"
DS = ROOT / "ai_evaluation/dataset_v2"
PILOT = ROOT / "ai_evaluation/pilot_arch_v1"
PY = sys.executable
ARCHS = ["direct", "rag", "cag", "kag"]
SOURCES = [ROOT / "papers/pdf/LF2026_ThiopheneIV__arXiv2605.22427v3.pdf",
           ROOT / "papers/source/LF2026_ThiopheneIV__arXiv2605.22427v3/thiophene_iv_mdpi.tex",
           ROOT / "papers/pdf/CHS2024_TighterIVBounds__arXiv2302.08758v2.pdf",
           ROOT / "papers/source/CHS2024_TighterIVBounds__arXiv2302.08758v2/BSIV-Bounds.tex",
           ROOT / "papers/source/CHS2024_TighterIVBounds__arXiv2302.08758v2/BSIV-Bounds.bbl"]

ACCESS = {
    "direct": "Puoi leggere i documenti originali nella cartella `sources/` (PDF e sorgenti LaTeX di LF2026 e CHS2024, "
              "più la bibliografia `BSIV-Bounds.bbl`). Le pagine da citare sono quelle del PDF.\n",
    "rag": f"Non hai i documenti completi. Accedi alle fonti **solo** con la ricerca di passaggi: `{PY} rag_search.py "
           "\"parole chiave o domanda\" --k 6` (al massimo 6 ricerche per domanda, k <= 10). Ogni passaggio riporta fonte, "
           "pagina del PDF, sezione e righe LaTeX. `INITIAL_RETRIEVAL.md` contiene i primi 8 passaggi recuperati "
           "automaticamente per ogni domanda. Non aprire file del corpus o dell'indice.\n",
    "cag": "Le tue fonti sono **solo** il file `CAG_CONTEXT.md`, che contiene il testo stampato completo dei due paper "
           "(dal sorgente LaTeX), diviso in blocchi con fonte, pagina del PDF e righe. Leggilo per intero prima di "
           "rispondere. Non ci sono strumenti di ricerca.\n",
    "kag": f"Non hai i documenti completi. Accedi alle fonti **solo** con il grafo di conoscenza: `{PY} kag_query.py "
           "\"domanda o parole chiave\"` (al massimo 6 interrogazioni per domanda). Ogni risultato contiene passaggi "
           "verbatim delle fonti (con pagina del PDF), nodi-affermazione con ancora testuale, risultati ed equazioni "
           "collegati e le relazioni tra di essi. `INITIAL_KAG.md` contiene il primo risultato per ogni domanda. Non "
           "aprire file del grafo o del corpus.\n",
}

RAG_CLI = '''"""Ricerca di passaggi (RAG) nelle fonti originali. Uso: python rag_search.py "query" [--k 6]"""
import argparse, datetime, json, sys
sys.path.insert(0, "__ROOT__")
from t1_system.assistant.rag import search, format_hits
ap = argparse.ArgumentParser(); ap.add_argument("query"); ap.add_argument("--k", type=int, default=6); a = ap.parse_args()
hits, diag = search(a.query, max(1, min(a.k, 10)))
print(format_hits(hits) or "Nessun passaggio trovato.")
with open("retrieval_log.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps({"time": datetime.datetime.now().isoformat(timespec="seconds"), "query": a.query,
                        "ids": [h["id"] for h in hits], "scores": [h["score"] for h in hits]}) + "\\n")
'''
KAG_CLI = '''"""Interrogazione del grafo di conoscenza (modalità paper). Uso: python kag_query.py "domanda" """
import datetime, json, sys
sys.path.insert(0, "__ROOT__")
from t1_system.assistant.kag import query, format_result
q = " ".join(sys.argv[1:])
r = query(q, mode="paper")
print(format_result(r))
with open("retrieval_log.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps({"time": datetime.datetime.now().isoformat(timespec="seconds"), "query": q, "seeds": r["seeds"],
                        "ids": [e["id"] for e in r["layers"]["source_evidence"]]}) + "\\n")
'''


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def questions():
    data = json.loads((DS / "dataset_v2.json").read_text(encoding="utf-8"))
    Q = [q for q in data["questions"] if q["id"] not in ("V2-AS03", "V2-AS05")]
    Q.sort(key=lambda q: q["agent_id"])
    return data, Q


def common_rules():
    head = (PILOT / "make_workspaces.py").read_text(encoding="utf-8")
    m = re.search(r'COMMON = """(.*?)""".replace', head, re.S)
    return m.group(1).replace("{py}", PY).replace("10 domande", "domande")


def make(work):
    from t1_system.assistant import cag, kag, rag
    work = Path(work)
    if work.exists():
        shutil.rmtree(work)
    data, Q = questions()
    halves = {"A": Q[:14], "B": Q[14:]}
    head = (DS / "agent_package/QUESTIONS_v2.md").read_text(encoding="utf-8").split("**D01.**")[0]
    head = head.replace("# Domande — dataset v2 (T1)", "# Domande — valutazione architetture (dataset v2.1)")
    tool = (PILOT / "templates/t1_tool.py").read_text(encoding="utf-8").replace("__PROJECT_ROOT__", str(ROOT))
    ctx_text, ctx_hash = cag.build_context()
    files = {}
    for arch in ARCHS:
        for h, qs in halves.items():
            w = work / f"{arch}_{h}"
            w.mkdir(parents=True)
            (w / "QUESTIONS.md").write_text(head + "\n".join(f"**{q['agent_id']}.** {q['question']}\n" for q in qs),
                                            encoding="utf-8")
            (w / "INSTRUCTIONS.md").write_text(common_rules() + ACCESS[arch], encoding="utf-8")
            shutil.copy(DS / "agent_package/T1_TOOL_SPEC.md", w / "T1_TOOL_SPEC.md")
            (w / "t1_tool.py").write_text(tool, encoding="utf-8")
            if arch == "direct":
                (w / "sources").mkdir()
                for s in SOURCES:
                    shutil.copy(s, w / "sources" / s.name)
            elif arch == "rag":
                (w / "rag_search.py").write_text(RAG_CLI.replace("__ROOT__", str(ROOT)), encoding="utf-8")
                (w / "INITIAL_RETRIEVAL.md").write_text("\n".join(
                    f"## {q['agent_id']}\n\n" + rag.format_hits(rag.search(q["question"], 8)[0]) for q in qs), encoding="utf-8")
            elif arch == "cag":
                (w / "CAG_CONTEXT.md").write_text(ctx_text, encoding="utf-8")
            elif arch == "kag":
                (w / "kag_query.py").write_text(KAG_CLI.replace("__ROOT__", str(ROOT)), encoding="utf-8")
                (w / "INITIAL_KAG.md").write_text("\n".join(
                    f"## {q['agent_id']}\n\n" + kag.format_result(kag.query(q["question"], mode="paper")) for q in qs),
                    encoding="utf-8")
            files[w.name] = {str(p.relative_to(w)): sha(p) for p in sorted(w.rglob("*")) if p.is_file()}
    OUT.mkdir(parents=True, exist_ok=True)
    man = dict(dataset_sha256=sha(DS / "dataset_v2.json"), dataset_version=data["meta"]["version"],
               questions={h: [q["id"] for q in qs] for h, qs in halves.items()},
               agent_ids={q["id"]: q["agent_id"] for q in Q}, sensitivity_only=["V2-AM05"],
               excluded=["V2-AS03", "V2-AS05"], cag_context_sha256=ctx_hash, files=files,
               graph_sha256=sha(kag.GRAPH_PATH), corpus_sha256=sha(rag.CORPUS))
    (OUT / "WORKSPACE_MANIFEST.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    print(json.dumps({k: man[k] for k in ("dataset_version", "excluded", "sensitivity_only")}))


def verify(work):
    """Equivalenza dell'accesso: stesse fonti, informazione presente per ogni architettura, stesso strumento,
    nessuna fuga di materiale riservato, regole identiche."""
    sys.path.insert(0, str(ROOT / "method_specs/tools"))
    sys.path.insert(0, str(PILOT))
    from check_spec import norm_text  # noqa: E402
    from build_rag_corpus import detex, strip_acc  # noqa: E402
    from t1_system.assistant import rag
    work = Path(work)
    man = json.loads((OUT / "WORKSPACE_MANIFEST.json").read_text())
    data, Q = questions()
    problems, rep = [], ["# Valutazione architetture v1: verifica di equivalenza (prima del run)", ""]
    ok_ds = sha(DS / "dataset_v2.json") == "f3d0a402baf6a8c921bba58224a601928d8d89dcc774373c84386de61a275abc"
    rep.append(f"- Dataset v2.1 invariato: {'sì' if ok_ds else '**NO**'}.")
    problems += [] if ok_ds else ["dataset modificato"]
    ctx_raw = (work / "cag_A/CAG_CONTEXT.md").read_text(encoding="utf-8")
    # le righe di intestazione dei blocchi non fanno parte del testo: un'ancora a cavallo di due blocchi è presente
    ctx = norm_text(strip_acc(detex(re.sub(r"(?m)^=== .*===$", "", ctx_raw))))
    corpus_norm = norm_text(strip_acc(detex(" ".join(c["text"] for c in rag.corpus()))))
    tex_norm = norm_text(strip_acc(detex(" ".join(p.read_text(encoding="utf-8") for p in SOURCES if p.suffix in (".tex", ".bbl")))))
    n = miss_ctx = miss_corpus = miss_src = 0
    for q in Q:
        for s in q["supports"]:
            if s.get("tex", "") is None:
                continue
            n += 1
            a = norm_text(strip_acc(s["anchor"]))
            miss_ctx += a not in ctx
            miss_corpus += a not in corpus_norm
            miss_src += a not in tex_norm
    rep.append(f"- Ancore di riferimento (testo, {n}): assenti dalle fonti dirette {miss_src}, dal corpus RAG/KAG "
               f"{miss_corpus}, dal contesto CAG {miss_ctx}.")
    if miss_ctx or miss_corpus or miss_src:
        problems.append("informazione di riferimento non presente in tutte le architetture")
    tools = {sha(work / w / "t1_tool.py") for w in man["files"]}
    rules = {(work / w / "INSTRUCTIONS.md").read_text().split("## Accesso alle fonti")[0] for w in man["files"]}
    specs = {sha(work / w / "T1_TOOL_SPEC.md") for w in man["files"]}
    rep.append(f"- Strumento T1 identico in tutti gli spazi: {'sì' if len(tools) == 1 else '**NO**'}; regole comuni "
               f"identiche: {'sì' if len(rules) == 1 else '**NO**'}; documentazione strumento identica: "
               f"{'sì' if len(specs) == 1 else '**NO**'}.")
    if len(tools) != 1 or len(rules) != 1 or len(specs) != 1:
        problems.append("condizioni non identiche")
    src_text = " " + re.sub(r"\s+", " ", " ".join(c["text"] for c in rag.corpus()).lower()) + " "
    qtext = " " + " ".join(re.sub(r"\s+", " ", q["question"].lower()) for q in data["questions"]) + " "
    leaks = []
    for w in man["files"]:
        for p in (work / w).rglob("*"):
            if not (p.is_file() and p.suffix in (".md", ".py")):
                continue
            t = " " + re.sub(r"\s+", " ", p.read_text(encoding="utf-8", errors="ignore").lower()) + " "
            if re.search(r"v2-[a-z]{2}\d\d", t):
                leaks.append(f"{w}/{p.name}: ID interno")
            for q in data["questions"]:
                ref = " ".join(q["reference"]["supported"] + q["reference"]["deduction"] + q["reference"]["implementation"]
                               + q["reference"].get("provisional", [])).lower().split()
                for i in range(len(ref) - 7):
                    sh = " " + " ".join(ref[i:i + 8]) + " "
                    if sh in t and sh not in qtext and sh not in src_text:
                        leaks.append(f"{w}/{p.name}: {q['id']}")
                        break
    rep.append(f"- Frammenti di risposte di riferimento, ID interni: {sorted(set(leaks)) or 'nessuno'}.")
    if leaks:
        problems.append("fuga di materiale riservato")
    rep += ["", "## Limiti non uguagliabili", "",
            "- Isolamento per istruzione (non imposto): verificato a posteriori su log e dichiarazioni.",
            "- direct può vedere le figure dei PDF; rag/cag/kag solo testo dal LaTeX.",
            "- Esecutore: sottoagenti Claude della sessione (model='opus' per tutti); versione esatta non verificabile; "
            "nessun contatore di cache: per CAG l'uso della cache del provider NON è verificabile.",
            "- KAG: struttura del grafo derivata dalle schede curate (vantaggio di instradamento); in modalità paper "
            "restituisce solo testo verbatim delle fonti e metadati.",
            "- RAG: glossario IT->EN scritto conoscendo le domande (possibile bias ottimistico sul recupero iniziale).",
            "- Un run per architettura; incertezza stimata per bootstrap sulle domande; il pilota fornisce una seconda "
            "esecuzione per direct e rag su 10 domande.", "",
            f"**Problemi bloccanti:** {problems or 'nessuno'}."]
    (OUT / "EQUIVALENCE_REPORT.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    print("problemi:", problems or "nessuno")


if __name__ == "__main__":
    {"make": make, "verify": verify}[sys.argv[1]](sys.argv[2])
