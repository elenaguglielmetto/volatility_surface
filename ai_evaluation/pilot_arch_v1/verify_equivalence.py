"""Verifica, PRIMA del run, che le due configurazioni abbiano accesso equivalente alle informazioni e allo strumento.

Esecuzione (dalla cartella del progetto):
    python ai_evaluation/pilot_arch_v1/verify_equivalence.py WORK_DIR
Scrive ai_evaluation/pilot_arch_v1/EQUIVALENCE_REPORT.md. Le condizioni non uguagliabili sono elencate come limiti.
"""
import hashlib
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PILOT = Path(__file__).resolve().parent
DS = ROOT / "ai_evaluation/dataset_v2"
sys.path.insert(0, str(ROOT / "method_specs" / "tools"))
from check_spec import norm_text  # noqa: E402
sys.path.insert(0, str(PILOT))
from build_rag_corpus import detex, strip_acc  # noqa: E402

PY = sys.executable


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main(work):
    work = Path(work)
    man = json.loads((PILOT / "WORKSPACE_MANIFEST.json").read_text())
    data = json.loads((DS / "dataset_v2.json").read_text(encoding="utf-8"))
    byid = {q["id"]: q for q in data["questions"]}
    Q = [byid[i] for i in man["subset"]]
    chunks = json.loads((work / "_rag_index/corpus_chunks.json").read_text(encoding="utf-8"))
    rep, problems, limits = ["# Pilota architetture v1: verifica di equivalenza (prima del run)", ""], [], []

    # 1. dataset invariato e sottoinsieme eleggibile
    ds_ok = sha(DS / "dataset_v2.json") == man["dataset_sha256"] == "f3d0a402baf6a8c921bba58224a601928d8d89dcc774373c84386de61a275abc"
    if not ds_ok:
        problems.append("dataset v2.1 modificato rispetto all'impronta attesa")
    elig = [q["id"] for q in Q if q["pilot"].startswith("exclude")]
    if elig:
        problems.append(f"domande escluse nel sottoinsieme: {elig}")
    cats = {}
    for q in Q:
        cats[q["category"]] = cats.get(q["category"], 0) + 1
    rep += ["## 1. Dataset e sottoinsieme", "",
            f"- Dataset {man['dataset_version']}, impronta `{man['dataset_sha256'][:16]}…` invariata: {'sì' if ds_ok else '**NO**'}.",
            f"- Sottoinsieme ({len(Q)}): {', '.join(f'{q['id']}→{q['agent_id']}' for q in Q)}.",
            f"- Per categoria: {cats}. Domande escluse dal pilota presenti: {elig or 'nessuna'}.",
            f"- Punti su deduzioni AI nel sottoinsieme: "
            f"{sum(i['points'] for q in Q for i in q['rubric'] if i['basis'] == 'deduction')} su "
            f"{sum(i['points'] for q in Q for i in q['rubric'])} (riportati a parte nel punteggio).", ""]

    # 2. fonti: stessi file, stesse impronte del progetto
    known = (ROOT / "bibliography/pdf_checksums_sha256.txt").read_text() + (ROOT / "bibliography/source_checksums_sha256.txt").read_text()
    rep += ["## 2. Fonti", "", "| File | SHA-256 | Spazio diretto | Corpus RAG | Nelle impronte del progetto |", "|---|---|---|---|---|"]
    stats = json.loads((PILOT / "rag_corpus/corpus_stats.json").read_text())
    for p in sorted((work / "direct/sources").iterdir()):
        h = sha(p)
        in_rag = stats.get(p.name, {}).get("sha256") == h
        reg = h in known
        rep.append(f"| `{p.name}` | `{h[:16]}…` | sì | {'sì' if in_rag else '**NO**'} | {'sì' if reg else 'no (non registrato)'} |")
        if not in_rag:
            problems.append(f"{p.name}: il corpus RAG non è costruito dallo stesso file")
        if not reg and p.suffix != ".bbl":
            problems.append(f"{p.name}: impronta non registrata nel progetto")
    rep.append("")

    # 3. copertura del corpus rispetto al LaTeX stampato
    rep += ["## 3. Copertura del corpus RAG", ""]
    for name, st in stats.items():
        if name.endswith(".pdf"):
            continue
        rep.append(f"- `{name}`: {st['n_chunks']} passaggi; pagina trovata sul PDF per {st['n_page_matched']}; "
                   f"righe coperte {st['lines_covered']}.")
    for f in ("thiophene_iv_mdpi.tex", "BSIV-Bounds.tex"):
        lines = (work / "direct/sources" / f).read_text(encoding="utf-8").splitlines()
        cov = set()
        for c in chunks:
            if c["file"] == f:
                cov.update(range(c["lines"][0], c["lines"][1] + 1))
        start = min(c["lines"][0] for c in chunks if c["file"] == f)
        body = [i + 1 for i in range(start - 1, len(lines)) if lines[i].strip()]
        miss = [i for i in body if i not in cov]
        rep.append(f"- `{f}`: righe non vuote dalla prima riga stampata coperte {len(body) - len(miss)}/{len(body)}"
                   f"{'' if not miss else f' (mancano: {miss[:10]}…)'}.")
        if miss:
            problems.append(f"{f}: {len(miss)} righe non coperte dal corpus")
    rep.append("")

    # 4. l'informazione necessaria è nel corpus RAG? (ancore di riferimento) e recupero iniziale (diagnostica)
    rep += ["## 4. Informazione delle risposte di riferimento presente nel corpus RAG", "",
            "Per ogni ancora delle risposte di riferimento: passaggio del corpus che la contiene (testo senza markup), "
            "e se quel passaggio è tra i primi 8 del recupero iniziale (solo diagnostica: l'agente può fare altre ricerche).", "",
            "| Domanda | ID | Ancora | Passaggio | Nel recupero iniziale |", "|---|---|---|---|---|"]
    init = {r["agent_id"]: r["ids"] for r in man["initial_retrieval"]}
    norm_chunks = [(c["id"], norm_text(strip_acc(detex(c["text"])))) for c in chunks]
    n_anchor = n_found = n_init = 0
    for q in Q:
        for s in q["supports"]:
            n_anchor += 1
            a = norm_text(strip_acc(s["anchor"]))
            hit = [cid for cid, t in norm_chunks if a in t]
            if s.get("tex", "") is None:            # etichetta di figura: non è nel LaTeX
                hit = hit or ["(figura: solo nel PDF)"]
            found = bool(hit) and not hit[0].startswith("(")
            n_found += found
            ini = found and any(h in init[q["agent_id"]] for h in hit)
            n_init += ini
            if not found:
                problems.append(f"{q['id']}: ancora '{s['anchor']}' non presente nel corpus RAG")
            rep.append(f"| {q['id']} | {q['agent_id']} | `{s['anchor']}` | {', '.join(hit) or '**assente**'} | {'sì' if ini else 'no'} |")
    rep += ["", f"- Ancore: {n_anchor}; presenti nel corpus RAG: **{n_found}**; nel recupero iniziale: {n_init} "
            f"({n_init / n_anchor:.0%}).", ""]

    # 5. strumento T1: identico, stessi output
    rep += ["## 5. Strumento T1", ""]
    h_d, h_r = sha(work / "direct/t1_tool.py"), sha(work / "rag/t1_tool.py")
    rep.append(f"- `t1_tool.py` identico nei due spazi: {'sì' if h_d == h_r else '**NO**'} (`{h_d[:16]}…`).")
    if h_d != h_r:
        problems.append("t1_tool.py diverso tra le configurazioni")
    for q in Q:
        if not q["tool"]:
            continue
        for c in q["tool"]["calls"]:
            outs = []
            for cfg in ("direct", "rag"):
                r = subprocess.run([PY, "t1_tool.py", *map(str, c["args"])], cwd="/tmp", capture_output=True, text=True,
                                   env={"PATH": "/usr/bin:/bin"}, check=False) if False else \
                    subprocess.run([PY, str(work / cfg / "t1_tool.py"), *[repr(a) if isinstance(a, float) else str(a) for a in c["args"]]],
                                   cwd=str(PILOT), capture_output=True, text=True, check=True)
                outs.append(json.loads(r.stdout.replace("NaN", "null")))
            same = outs[0] == outs[1]
            exp = c["expected"]
            ok = outs[0]["outcome"] == exp["outcome"] and outs[0]["status"] == exp["status"] and \
                ((outs[0]["sigma"] is None) if exp["sigma"] is None else outs[0]["sigma"] == exp["sigma"])
            rep.append(f"- {q['id']} `{c['args']}`: output identico nei due spazi: {'sì' if same else '**NO**'}; "
                       f"uguale all'atteso: {'sì' if ok else '**NO**'} (sigma {outs[0]['sigma']!r}).")
            if not (same and ok):
                problems.append(f"{q['id']}: strumento non equivalente o diverso dall'atteso")
    (PILOT / "tool_calls.jsonl").unlink(missing_ok=True)     # log delle chiamate di prova, non dell'agente
    rep.append("")

    # 6. materiale vietato negli spazi di lavoro
    rep += ["## 6. Materiale riservato ai valutatori negli spazi di lavoro", ""]
    texts = {}
    for cfg in ("direct", "rag"):
        for p in (work / cfg).rglob("*"):
            if p.is_file() and p.suffix in (".md", ".py", ".json", ".txt"):
                texts[f"{cfg}/{p.relative_to(work / cfg)}"] = p.read_text(encoding="utf-8", errors="ignore").lower()
    leak = []
    src_text = " " + re.sub(r"\s+", " ", " ".join(c["text"] for c in chunks).lower()) + " "   # testo delle fonti
    for q in data["questions"]:
        ref = " ".join(q["reference"]["supported"] + q["reference"]["deduction"] + q["reference"]["implementation"]
                       + q["reference"].get("provisional", [])).lower()
        words = re.findall(r"\S+", ref)
        for name, t in texts.items():
            tn = " " + re.sub(r"\s+", " ", t) + " "
            qn = " " + " ".join(re.sub(r"\s+", " ", o["question"].lower()) for o in data["questions"]) + " "
            for i in range(len(words) - 7):
                sh = " " + " ".join(words[i:i + 8]) + " "
                if sh in tn and sh not in qn and sh not in src_text:      # citazioni testuali del paper: non sono fughe
                    leak.append(f"{q['id']} → {name}")
                    break
    names = [str(p) for cfg in ("direct", "rag") for p in (work / cfg).rglob("*")]
    bad_names = [n for n in names if re.search(r"REFERENCE|dataset_v2|method_specs|SPEC_Part|VERIFICATION_LOG|HUMAN_REVIEW", n)]
    ids = [n for n, t in texts.items() if re.search(r"v2-[a-z]{2}\d\d", t)]
    rep += [f"- Frammenti delle risposte di riferimento (8 parole, esclusi quelli che sono citazioni testuali delle fonti) nei file degli spazi: {leak or 'nessuno'}.",
            f"- File con nomi di materiale riservato: {bad_names or 'nessuno'}.",
            f"- ID interni del dataset: {ids or 'nessuno'}.", ""]
    if leak or bad_names or ids:
        problems.append("materiale riservato negli spazi di lavoro")

    # 7. istruzioni e domande identiche
    i_d = (work / "direct/INSTRUCTIONS.md").read_text().split("## Accesso alle fonti")[0]
    i_r = (work / "rag/INSTRUCTIONS.md").read_text().split("## Accesso alle fonti")[0]
    q_same = sha(work / "direct/QUESTIONS_PILOT.md") == sha(work / "rag/QUESTIONS_PILOT.md")
    s_same = sha(work / "direct/T1_TOOL_SPEC.md") == sha(work / "rag/T1_TOOL_SPEC.md")
    rep += ["## 7. Istruzioni, domande e documentazione dello strumento", "",
            f"- Regole comuni identiche (tutto tranne la sezione 'Accesso alle fonti'): {'sì' if i_d == i_r else '**NO**'}.",
            f"- `QUESTIONS_PILOT.md` identico: {'sì' if q_same else '**NO**'}; `T1_TOOL_SPEC.md` identico: {'sì' if s_same else '**NO**'}.", ""]
    if not (i_d == i_r and q_same and s_same):
        problems.append("istruzioni/domande/documentazione diverse")

    # 8. condizioni che NON si possono uguagliare (limiti dichiarati)
    limits += [
        "Isolamento non imposto tecnicamente: entrambi gli agenti hanno accesso al file system (servono Bash per lo "
        "strumento). L'isolamento è per istruzione e verificato a posteriori (log delle ricerche e dello strumento, "
        "ACCESS_LOG dichiarato dall'agente).",
        "Contenuto visivo: l'agente diretto può leggere i PDF come immagini (figure, impaginazione); il RAG vede solo il "
        "testo stampato derivato dal LaTeX (tabelle in forma LaTeX, nessuna figura). Nessuna delle 10 domande richiede "
        "una figura; le tabelle necessarie (Table 4) sono nel LaTeX.",
        "Pagine nel RAG: assegnate per corrispondenza testuale con il PDF; "
        f"{sum(1 for c in chunks if not c['page_method'].startswith('corr'))} passaggi su {len(chunks)} hanno pagina ereditata "
        "dal passaggio precedente (es. blocchi di sole formule) e possono indicare una pagina vicina ma non esatta.",
        "Lingua: domande in italiano, fonti in inglese. Il recupero iniziale BM25 usa il testo della domanda (match "
        "soprattutto su simboli, nomi, numeri); l'agente RAG può fare ricerche in inglese.",
        "Budget di accesso diverso per costruzione: lettura libera (diretto) contro al massimo 6 ricerche per domanda di "
        "k <= 10 passaggi (RAG). È la differenza architetturale da osservare, non un difetto da correggere.",
        "Modello: stesso alias per entrambi gli agenti (sottoagenti Claude con model='opus'); la versione esatta del "
        "modello non è verificabile dall'interno.",
        "Un solo run per configurazione (nessuna stima della variabilità).",
        "Valutatore: un sottoagente Claude (stessa famiglia di modelli) con risposte anonimizzate; l'anonimato è "
        "imperfetto se lo stile rivela la configurazione. Le risposte di riferimento sono DRAFT e scritte dall'AI.",
    ]
    rep += ["## 8. Condizioni non uguagliabili (limiti)", ""] + [f"- {l}" for l in limits] + [""]
    rep += ["## Esito", "", f"- Problemi bloccanti: {problems or 'nessuno'}.",
            "- Il run può partire solo se non ci sono problemi bloccanti; i limiti sopra vanno riportati nei risultati.", ""]
    (PILOT / "EQUIVALENCE_REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print("problemi:", problems or "nessuno")
    print(f"ancore {n_anchor}, nel corpus {n_found}, nel recupero iniziale {n_init}")


if __name__ == "__main__":
    main(sys.argv[1])
