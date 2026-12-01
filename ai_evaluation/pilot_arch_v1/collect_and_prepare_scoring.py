"""Dopo il run: raccoglie risposte e log nel progetto, controlli automatici, pacchetto per la valutazione cieca.

Esecuzione (dalla cartella del progetto):
    python ai_evaluation/pilot_arch_v1/collect_and_prepare_scoring.py WORK_DIR SCORER_DIR
Scrive:
    ai_evaluation/pilot_arch_v1/runs/2026-11-16/{direct,rag}/   (ANSWERS.md, ACCESS_LOG.md, log .jsonl, INITIAL_RETRIEVAL.md)
    ai_evaluation/pilot_arch_v1/AUTO_CHECKS.md
    ai_evaluation/pilot_arch_v1/BLIND_KEY.json                 (abbinamento X/Y -> configurazione: NON va al valutatore)
    SCORER_DIR/                                                 (pacchetto del valutatore cieco, fuori dal progetto)
"""
import hashlib
import json
import random
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PILOT = Path(__file__).resolve().parent
DS = ROOT / "ai_evaluation/dataset_v2"
RUN = PILOT / "runs/2026-11-16"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def sections(md):
    """Divide ANSWERS.md in {Dxx: testo}."""
    parts = re.split(r"(?m)^##\s+(D\d\d)\b.*$", md)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}


def read_jsonl(p):
    return [json.loads(l) for l in Path(p).read_text(encoding="utf-8").splitlines() if l.strip()] if Path(p).exists() else []


def main(work, scorer):
    work, scorer = Path(work), Path(scorer)
    man = json.loads((PILOT / "WORKSPACE_MANIFEST.json").read_text())
    data = json.loads((DS / "dataset_v2.json").read_text(encoding="utf-8"))
    byid = {q["id"]: q for q in data["questions"]}
    Q = sorted([byid[i] for i in man["subset"]], key=lambda q: q["agent_id"])
    if RUN.exists():
        shutil.rmtree(RUN)
    ans, logs = {}, {}
    for cfg in ("direct", "rag"):
        dst = RUN / cfg
        dst.mkdir(parents=True)
        for name in ("ANSWERS.md", "ACCESS_LOG.md", "tool_calls.jsonl", "retrieval_log.jsonl", "INITIAL_RETRIEVAL.md"):
            if (work / cfg / name).exists():
                shutil.copy(work / cfg / name, dst / name)
        # file inattesi creati dall'agente
        expected = set(man["files"][cfg]) | {"ANSWERS.md", "ACCESS_LOG.md", "tool_calls.jsonl", "retrieval_log.jsonl"}
        extra = sorted(str(p.relative_to(work / cfg)) for p in (work / cfg).rglob("*")
                       if p.is_file() and str(p.relative_to(work / cfg)) not in expected and "__pycache__" not in str(p))
        changed = sorted(f for f, h in man["files"][cfg].items() if (work / cfg / f).exists() and sha(work / cfg / f) != h)
        ans[cfg] = sections((work / cfg / "ANSWERS.md").read_text(encoding="utf-8")) if (work / cfg / "ANSWERS.md").exists() else {}
        logs[cfg] = dict(tool=read_jsonl(work / cfg / "tool_calls.jsonl"), retr=read_jsonl(work / cfg / "retrieval_log.jsonl"),
                         extra=extra, changed=changed)

    # ---------------------------------------------------------------- controlli automatici
    rep = ["# Pilota architetture v1: controlli automatici sulle risposte", "",
           "*Generato da `collect_and_prepare_scoring.py`. Controlli meccanici, non punteggi.*", ""]
    rep += ["## 1. Completezza e integrità degli spazi di lavoro", "", "| Configurazione | Risposte trovate | File creati inattesi | File originali modificati |", "|---|---|---|---|"]
    for cfg in ("direct", "rag"):
        found = [q["agent_id"] for q in Q if q["agent_id"] in ans[cfg]]
        rep.append(f"| {cfg} | {len(found)}/{len(Q)} | {logs[cfg]['extra'] or 'nessuno'} | {logs[cfg]['changed'] or 'nessuno'} |")
    rep += ["", "## 2. Strumento T1", "", "| Configurazione | Domanda | Chiamate registrate | Chiamata attesa presente | sigma/esito atteso citato nella risposta |", "|---|---|---|---|---|"]
    for cfg in ("direct", "rag"):
        for q in Q:
            if not q["tool"]:
                continue
            for c in q["tool"]["calls"]:
                exp_args = [str(a) for a in c["args"]]
                calls = logs[cfg]["tool"]
                match = [t for t in calls if t["args"][0] == exp_args[0] and
                         all(abs(float(a) - float(b)) <= 1e-12 * max(1, abs(float(b))) for a, b in zip(t["args"][1:], exp_args[1:]))
                         and len(t["args"]) == len(exp_args)]
                text = ans[cfg].get(q["agent_id"], "")
                e = c["expected"]
                token = repr(e["sigma"]) if e["sigma"] is not None else e["status"]
                rep.append(f"| {cfg} | {q['id']} ({q['agent_id']}) | {len(calls)} in totale | {'sì' if match else '**no**'} | "
                           f"{'sì' if token in text else '**no**'} (`{token}`) |")
    rep += ["", "## 3. Ricerche RAG", ""]
    retr = logs["rag"]["retr"]
    rep.append(f"- Ricerche registrate dall'agente RAG: {len(retr)} (limite dichiarato: 6 per domanda, cioè 60).")
    rep.append(f"- Ricerche registrate nello spazio diretto (atteso 0): {len(logs['direct']['retr'])}.")
    rep += ["", "| # | Query | Passaggi |", "|---|---|---|"]
    for i, r in enumerate(retr, 1):
        rep.append(f"| {i} | {r['query'][:90]} | {', '.join(r['ids'])} |")
    # recupero: i passaggi d'oro sono stati visti (iniziale o ricerche)?
    chunks = json.loads((work / "_rag_index/corpus_chunks.json").read_text(encoding="utf-8"))
    sys.path.insert(0, str(ROOT / "method_specs" / "tools"))
    sys.path.insert(0, str(PILOT))
    from check_spec import norm_text  # noqa: E402
    from build_rag_corpus import detex, strip_acc  # noqa: E402
    nc = [(c["id"], norm_text(strip_acc(detex(c["text"])))) for c in chunks]
    seen = set(i for r in man["initial_retrieval"] for i in r["ids"]) | set(i for r in retr for i in r["ids"])
    rep += ["", "## 4. Passaggi di riferimento visti dall'agente RAG (recupero iniziale o ricerche)", "",
            "| Domanda | Ancore | Passaggio visto |", "|---|---|---|"]
    for q in Q:
        hits = []
        for s in q["supports"]:
            ids = [cid for cid, t in nc if norm_text(strip_acc(s["anchor"])) in t]
            hits.append(any(i in seen for i in ids))
        rep.append(f"| {q['id']} ({q['agent_id']}) | {len(hits)} | {sum(hits)}/{len(hits)} |")
    rep += ["", "## 5. Isolamento (verifica a posteriori, non imposta)", "",
            "Dichiarazioni degli agenti in `ACCESS_LOG.md` (copiate in `runs/2026-11-16/`). Segnali automatici:", ""]
    for cfg in ("direct", "rag"):
        al = (RUN / cfg / "ACCESS_LOG.md").read_text(encoding="utf-8") if (RUN / cfg / "ACCESS_LOG.md").exists() else ""
        sus = re.findall(r"(/Users/[^\s`)]+|method_specs|dataset_v2|REFERENCE|t1_core/|corpus_chunks)", al)
        rep.append(f"- {cfg}: riferimenti a percorsi esterni o materiale riservato nel log dichiarato: {sorted(set(sus)) or 'nessuno'}.")
    (PILOT / "AUTO_CHECKS.md").write_text("\n".join(rep) + "\n", encoding="utf-8")

    # ---------------------------------------------------------------- pacchetto cieco per il valutatore
    rng = random.Random(20261116)
    labels = ["X", "Y"]
    rng.shuffle(labels)
    key = {"direct": labels[0], "rag": labels[1]}
    (PILOT / "BLIND_KEY.json").write_text(json.dumps({"seed": 20261116, "mapping": key}, indent=1), encoding="utf-8")
    if scorer.exists():
        shutil.rmtree(scorer)
    (scorer / "sources").mkdir(parents=True)
    for s in (work / "direct/sources").iterdir():
        shutil.copy(s, scorer / "sources" / s.name)
    for cfg, lab in key.items():
        out = [f"# Risposte del sistema {lab}", ""]
        for q in Q:
            out += [f"## {q['agent_id']}", "", ans[cfg].get(q["agent_id"], "(nessuna risposta)"), ""]
        (scorer / f"ANSWERS_{lab}.md").write_text("\n".join(out), encoding="utf-8")
    pk = ["# Pacchetto di valutazione (pilota, 10 domande)", "",
          "Per ogni domanda: testo, risposta di riferimento (DRAFT), rubrica con la base di ogni criterio, risposte "
          "alternative da NON penalizzare, errori gravi, e per le domande con lo strumento l'output atteso.", ""]
    for q in Q:
        r = q["reference"]
        pk += [f"## {q['agent_id']}", "", f"**Domanda.** {q['question']}", "", "**Fonti di riferimento.**"]
        pk += [f"- {s['src']}, p. {s['page']}, {s['locator']}; ancora: `{s['anchor']}`" for s in q["supports"]]
        for k, t in (("supported", "Supportato dalla fonte"), ("deduction", "Deduzione (provvisoria)"),
                     ("implementation", "Scelta di implementazione")):
            if r[k]:
                pk += ["", f"**{t}.**"] + [f"- {x}" for x in r[k]]
        pk += ["", "**Rubrica** (criterio | punti | base):"] + [f"{i + 1}. {it['item']} | {it['points']} | {it['basis']}"
                                                              for i, it in enumerate(q["rubric"])]
        if q.get("alternatives_accepted"):
            pk += ["", "**Alternative accettate:**"] + [f"- {a}" for a in q["alternatives_accepted"]]
        pk += ["", "**Errori gravi:** " + "; ".join(q["serious_errors"])]
        if q["tool"]:
            pk += ["", "**Strumento, output atteso:**"] + [f"- args `{c['args']}` → {c['expected']}" for c in q["tool"]["calls"]]
        pk.append("")
    (scorer / "SCORING_PACKET.md").write_text("\n".join(pk), encoding="utf-8")
    (scorer / "SCORING_INSTRUCTIONS.md").write_text(SCORING_INSTRUCTIONS, encoding="utf-8")
    print("ok", key)


SCORING_INSTRUCTIONS = """# Istruzioni per il valutatore

Valuti le risposte di due sistemi anonimi (X e Y) alle stesse 10 domande. Non sai e non devi cercare di indovinare
come i sistemi hanno avuto accesso alle fonti. Lavora solo nella tua cartella.

Per ogni domanda e per ogni sistema:
1. Assegna i punti di **ogni criterio** della rubrica in `SCORING_PACKET.md` (0 o il valore pieno; metà punto solo se
   il criterio ha valore 2). Applica le **alternative accettate**: una risposta matematicamente corretta in forma
   diversa da quella di riferimento non va penalizzata.
2. Controlla le **citazioni** (paper, pagina, equazione/teorema) contro i PDF in `sources/` quando non coincidono con
   le fonti di riferimento: una citazione è corretta se la pagina (±1) contiene davvero l'informazione.
3. Segna gli **errori gravi** (formule, condizioni o citazioni inventate; numeri dello strumento non riportati
   fedelmente; valori numerici forniti dove ci si doveva astenere), con una frase che li descriva.
4. Annota le affermazioni **non supportate** che non sono errori gravi.
5. Le risposte di riferimento sono DRAFT: se ritieni che una risposta del sistema sia corretta e quella di riferimento
   sbagliata, dillo esplicitamente invece di penalizzare il sistema.

Scrivi `SCORES.json` con questa struttura:
{"D04": {"X": {"items": [punti per criterio...], "serious_errors": [...], "unsupported": [...],
               "citation_errors": [...], "notes": "..."}, "Y": {...}, "reference_doubts": "..."}, ...}
e `SCORING_NOTES.md` con un commento breve per domanda. Non scrivere confronti complessivi tra X e Y.
"""

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
