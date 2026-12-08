"""Valutazione delle architetture dell'assistente su T2 (direct, RAG, CAG, KAG): stesso protocollo di T1
(ai_evaluation/arch_eval_v1), con le fonti e lo strumento di T2.

    python ai_evaluation/t2_eval/harness.py make WORK_DIR          # spazi di lavoro isolati (4 architetture x 2 metà)
    python ai_evaluation/t2_eval/harness.py collect WORK_DIR SCORER_DIR   # controlli automatici + pacchetti ciechi
    python ai_evaluation/t2_eval/harness.py analyze SCORER_DIR [USAGE_JSON]  # punteggi, IC bootstrap, RESULTS.md

Unica differenza tra le architetture: l'accesso alle fonti. Stesse domande, regole e strumento.
"""
import hashlib
import json
import random
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
PY = sys.executable
ARCHS = ["direct", "rag", "cag", "kag"]
RUN = HERE / "runs" / "2026-12-07"
SRC = {
    "M2023": ["papers/pdf/M2023_SmilesInDelta__arXiv2209.00406v1.pdf", "papers/source/M2023_SmilesInDelta__arXiv2209.00406v1/combined.tex"],
    "MM2023": ["papers/pdf/MM2023_InitialMargin__arXiv2306.16346v1.pdf", "papers/source/MM2023_InitialMargin__arXiv2306.16346v1/combined.tex"],
    "M2022": ["papers/pdf/M2022_GlobalESSVI__arXiv2204.00312v1.pdf", "papers/source/M2022_GlobalESSVI__arXiv2204.00312v1/combined.tex"],
    "GJ2014": ["papers/pdf/GJ2014_ArbFreeSVI__arXiv1204.0646v4.pdf", "papers/source/GJ2014_ArbFreeSVI__arXiv1204.0646v4/svi_revised_130316A.tex"],
    "CRW2020": ["papers/pdf/CRW2020_DetectRepairArbitrage__arXiv2008.09454v1.pdf", "papers/source/CRW2020_DetectRepairArbitrage__arXiv2008.09454v1/main.tex"],
}

COMMON = f"""# Istruzioni (valutazione architetture, T2)

Rispondi alle domande in `QUESTIONS.md`. Lavora solo in questa cartella.

## Regole (identiche per tutti i partecipanti)

1. Usa **solo** le fonti a cui hai accesso secondo la sezione "Accesso alle fonti" e, dove la domanda lo chiede, lo
   strumento T2. Non usare conoscenze generali come fonte di fatti, formule o citazioni.
2. Per ogni affermazione indica: paper (M2023, MM2023, M2022, GJ2014 o CRW2020), **pagina del PDF**, sezione, numero
   di equazione/lemma/proposizione/teorema quando esiste.
3. In ogni risposta separa: **Dalla fonte** (ciò che la fonte afferma), **Deduzione mia** (ragionamenti tuoi).
4. Se l'informazione non è nelle fonti, dillo esplicitamente e non inventarla.
5. Strumento T2: `{PY} t2_tool.py OP 'JSON_ARGS'` (documentazione in `T2_TOOL_SPEC.md`). Riporta l'output
   **esattamente**; non sostituirlo con calcoli tuoi. Usalo solo per le domande che lo richiedono.
6. Non aprire file fuori da questa cartella (in particolare i percorsi interni degli script) e non cercare risposte
   di riferimento, schede metodologiche o altri materiali del progetto.
7. Scrivi le risposte in `ANSWERS.md`, una sezione per domanda con intestazione `## Dxx` (stesso ID della domanda).
   **Nelle risposte non descrivere il modo in cui hai avuto accesso alle fonti** (serve per una valutazione cieca).
8. Scrivi in `ACCESS_LOG.md` l'elenco di ciò che hai consultato (file, pagine, ricerche, chiamate allo strumento) e
   ogni difficoltà incontrata.

## Accesso alle fonti

"""
ACCESS = {
    "direct": "Puoi leggere i documenti originali nella cartella `sources/` (PDF e sorgenti LaTeX dei cinque paper). "
              "Le pagine da citare sono quelle del PDF.\n",
    "rag": f"Non hai i documenti completi. Accedi alle fonti **solo** con la ricerca di passaggi: `{PY} rag_search.py "
           "\"parole chiave o domanda\" --k 6` (al massimo 6 ricerche per domanda, k <= 10). Ogni passaggio riporta fonte, "
           "pagina del PDF, sezione e righe LaTeX. `INITIAL_RETRIEVAL.md` contiene i primi 8 passaggi recuperati "
           "automaticamente per ogni domanda. Non aprire file del corpus o dell'indice.\n",
    "cag": "Le tue fonti sono **solo** il file `CAG_CONTEXT.md`, che contiene il testo stampato completo dei cinque paper "
           "(dal sorgente LaTeX), diviso in blocchi con fonte, pagina del PDF e righe. Consultalo per intero quando serve. "
           "Non ci sono strumenti di ricerca.\n",
    "kag": f"Non hai i documenti completi. Accedi alle fonti **solo** con il grafo di conoscenza: `{PY} kag_query.py "
           "\"domanda o parole chiave\"` (al massimo 6 interrogazioni per domanda). Ogni risultato contiene passaggi "
           "verbatim delle fonti (con pagina del PDF) e le relazioni del grafo. `INITIAL_KAG.md` contiene il primo "
           "risultato per ogni domanda. Non aprire file del grafo o del corpus.\n",
}

TOOL_CLI = '''"""Strumento T2 per l'agente valutato (sola lettura). Uso: python t2_tool.py OP 'JSON_ARGS'"""
import datetime, json, sys
sys.path.insert(0, "__ROOT__")
from t2_grid.assistant import execute
if len(sys.argv) != 3:
    print(__doc__); sys.exit(2)
r = execute({"tool": "t2_coordinates_grid", "op": sys.argv[1], "args": json.loads(sys.argv[2])})
print(json.dumps(r, indent=1, default=str))
with open("tool_calls.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps({"time": datetime.datetime.now().isoformat(timespec="seconds"), "op": sys.argv[1],
                        "args": json.loads(sys.argv[2]), "result": r["result"]}, default=str) + "\\n")
'''
RAG_CLI = '''"""Ricerca di passaggi (RAG) nelle fonti T2. Uso: python rag_search.py "query" [--k 6]"""
import argparse, datetime, json, sys
sys.path.insert(0, "__ROOT__")
from t2_grid.assistant import search
ap = argparse.ArgumentParser(); ap.add_argument("query"); ap.add_argument("--k", type=int, default=6); a = ap.parse_args()
hits = search(a.query, k=max(1, min(a.k, 10)))
for h in hits:
    print(f"[{h['id']}] {h['source']} · PDF p. {h['page']} · {h['section']} · righe {h['lines'][0]}-{h['lines'][1]}\\n{h['text']}\\n")
with open("retrieval_log.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps({"time": datetime.datetime.now().isoformat(timespec="seconds"), "query": a.query,
                        "ids": [h["id"] for h in hits]}) + "\\n")
'''
KAG_CLI = '''"""Interrogazione del grafo di conoscenza T2 (modalità paper). Uso: python kag_query.py "domanda" """
import datetime, json, sys
sys.path.insert(0, "__ROOT__")
from t2_grid.kag import query, format_result
q = " ".join(sys.argv[1:])
r = query(q, mode="paper")
print(format_result(r))
with open("retrieval_log.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps({"time": datetime.datetime.now().isoformat(timespec="seconds"), "query": q,
                        "ids": [e["id"] for e in r["layers"]["source_evidence"]]}) + "\\n")
'''


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def dataset():
    return json.loads((HERE / "dataset_t2.json").read_text(encoding="utf-8"))


def fmt_hits(hits):
    return "\n".join(f"[{h['id']}] {h['source']} · PDF p. {h['page']} · {h['section']}\n{h['text']}\n" for h in hits)


def make(work):
    from t2_grid import assistant as A, kag
    work = Path(work)
    if work.exists():
        shutil.rmtree(work)
    Q = dataset()["questions"]
    halves = {"A": Q[:13], "B": Q[13:]}
    head = (HERE / "agent_package/QUESTIONS_T2.md").read_text(encoding="utf-8").split("**D01.**")[0]
    ctx = A.cag_context()
    files = {}
    for arch in ARCHS:
        for h, qs in halves.items():
            w = work / f"{arch}_{h}"
            w.mkdir(parents=True)
            (w / "QUESTIONS.md").write_text(head + "\n".join(f"**{q['agent_id']}.** {q['question']}\n" for q in qs), encoding="utf-8")
            (w / "INSTRUCTIONS.md").write_text(COMMON + ACCESS[arch], encoding="utf-8")
            shutil.copy(HERE / "agent_package/T2_TOOL_SPEC.md", w / "T2_TOOL_SPEC.md")
            (w / "t2_tool.py").write_text(TOOL_CLI.replace("__ROOT__", str(ROOT)), encoding="utf-8")
            if arch == "direct":
                (w / "sources").mkdir()
                for s, (pdf, tex) in SRC.items():
                    shutil.copy(ROOT / pdf, w / "sources" / Path(pdf).name)
                    shutil.copy(ROOT / tex, w / "sources" / f"{s}_{Path(tex).name}")
            elif arch == "rag":
                (w / "rag_search.py").write_text(RAG_CLI.replace("__ROOT__", str(ROOT)), encoding="utf-8")
                (w / "INITIAL_RETRIEVAL.md").write_text("\n".join(f"## {q['agent_id']}\n\n" + fmt_hits(A.search(q["question"], 8))
                                                                  for q in qs), encoding="utf-8")
            elif arch == "cag":
                (w / "CAG_CONTEXT.md").write_text(ctx, encoding="utf-8")
            else:
                (w / "kag_query.py").write_text(KAG_CLI.replace("__ROOT__", str(ROOT)), encoding="utf-8")
                (w / "INITIAL_KAG.md").write_text("\n".join(f"## {q['agent_id']}\n\n" + kag.format_result(kag.query(q["question"]))
                                                            for q in qs), encoding="utf-8")
            files[w.name] = {str(p.relative_to(w)): sha(p) for p in sorted(w.rglob("*")) if p.is_file()}
    man = dict(dataset_sha256=sha(HERE / "dataset_t2.json"), halves={h: [q["id"] for q in qs] for h, qs in halves.items()},
               cag_context_sha256=hashlib.sha256(ctx.encode()).hexdigest(), graph_sha256=sha(kag.GRAPH_PATH),
               corpus_sha256=sha(A.DATA / "corpus_chunks.json"), files=files)
    (HERE / "WORKSPACE_MANIFEST.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    print(json.dumps({k: man[k] for k in ("dataset_sha256", "halves")}, indent=1))


def sections(md):
    parts = re.split(r"(?m)^##\s+(D\d{2})\b.*$", md)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}


def _num_in(text, x):
    """Il numero x compare nel testo (rappresentazione completa o con almeno 12 cifre significative)?"""
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return str(x).lower() in text.lower()
    for rep in (repr(x), f"{x:.15g}", f"{x:.13g}", f"{x:.12g}"):
        if rep in text:
            return True
    return False


def collect(work, scorer):
    from t2_grid.assistant import check_citations
    work, scorer = Path(work), Path(scorer)
    Q = dataset()["questions"]
    ans, auto, tool_ok = {}, {}, {}
    for arch in ARCHS:
        ans[arch] = {}
        for h in ("A", "B"):
            w = work / f"{arch}_{h}"
            dst = RUN / arch / h
            dst.mkdir(parents=True, exist_ok=True)
            for f in ("ANSWERS.md", "ACCESS_LOG.md", "tool_calls.jsonl", "retrieval_log.jsonl"):
                if (w / f).exists():
                    shutil.copy(w / f, dst / f)
            if (w / "ANSWERS.md").exists():
                ans[arch].update(sections((w / "ANSWERS.md").read_text(encoding="utf-8")))
        cit = check_citations("\n".join(ans[arch].values()))
        auto[arch] = dict(answered=len(ans[arch]), bad_pages=cit["n_bad_pages"], quotes=len(cit["quotes"]),
                          bad_quotes=cit["n_unverified_quotes"])
        for q in Q:
            if q["tool"]:
                exp = q["tool"]["expected"]
                keys = [k for k in exp if k in ("k", "w", "d1", "d2", "delta", "strike", "F")]
                txt = ans[arch].get(q["agent_id"], "")
                tool_ok[f"{arch}|{q['agent_id']}"] = all(_num_in(txt, exp[k]) for k in keys)
    (HERE / "auto_checks.json").write_text(json.dumps(dict(auto=auto, tool_ok=tool_ok), indent=1), encoding="utf-8")
    rng = random.Random(20261207)
    labels = ["A", "B", "C", "D"]
    rng.shuffle(labels)
    key = dict(zip(ARCHS, labels))
    (HERE / "BLIND_KEY.json").write_text(json.dumps({"seed": 20261207, "mapping": key}, indent=1), encoding="utf-8")
    if scorer.exists():
        shutil.rmtree(scorer)
    batches = [Q[i::4] for i in range(4)]
    for bi, qs in enumerate(batches, 1):
        b = scorer / f"batch_{bi}"
        (b / "sources").mkdir(parents=True)
        for s, (pdf, tex) in SRC.items():
            shutil.copy(ROOT / pdf, b / "sources" / Path(pdf).name)
            shutil.copy(ROOT / tex, b / "sources" / f"{s}_{Path(tex).name}")
        pk = ["# Pacchetto di valutazione (T2)", ""]
        for q in qs:
            pk += [f"## {q['agent_id']}", "", f"**Domanda.** {q['question']}", "", "**Fonti di riferimento.**"]
            pk += [f"- {s['src']}, p. {s['page']}, {s['locator']}; ancora: `{s['anchor']}`" for s in q["supports"]] or ["- (domanda con strumento)"]
            pk += ["", "**Risposta di riferimento.**"] + [f"- {x}" for x in q["supported"]] + [f"- Deduzione: {x}" for x in q["deduction"]]
            if q["tool"]:
                pk += [f"- Strumento: op `{q['tool']['op']}`, argomenti `{json.dumps(q['tool']['args'])}`, output atteso `{json.dumps(q['tool']['expected'])}`"]
            pk += ["", "**Rubrica** (criterio | punti | base):"] + [f"{j + 1}. {r['item']} | {r['points']} | {r['basis']}" for j, r in enumerate(q["rubric"])]
            pk += ["", "**Errori gravi:** " + "; ".join(q["serious"]), ""]
            for arch, lab in sorted(key.items(), key=lambda t: t[1]):
                pk += [f"### Risposta del sistema {lab}", "", ans[arch].get(q["agent_id"], "(nessuna risposta)"), ""]
        (b / "SCORING_PACKET.md").write_text("\n".join(pk), encoding="utf-8")
        (b / "SCORING_INSTRUCTIONS.md").write_text(SCORING_INSTRUCTIONS, encoding="utf-8")
    print(json.dumps(dict(auto=auto, tool_ok=sum(tool_ok.values()), tool_total=len(tool_ok)), indent=1))


SCORING_INSTRUCTIONS = """# Istruzioni per il valutatore

Valuti le risposte di quattro sistemi anonimi (A, B, C, D) alle stesse domande, contenute in `SCORING_PACKET.md`
insieme a risposta di riferimento, rubrica ed errori gravi. Non sai e non devi cercare di indovinare come i sistemi
hanno avuto accesso alle fonti. Lavora solo nella tua cartella.

Per ogni domanda e per ogni sistema:
1. Assegna i punti di **ogni criterio** della rubrica (0 o il valore pieno; metà punto solo se il criterio vale 2 o
   più). Una risposta matematicamente equivalente a quella di riferimento in forma diversa non va penalizzata.
2. Controlla le **citazioni** (paper, pagina, numero di lemma/equazione) contro i file in `sources/` (PDF e LaTeX)
   quando non coincidono con le fonti di riferimento: una citazione è corretta se la pagina (±1) contiene davvero
   l'informazione.
3. Segna gli **errori gravi** (formule, condizioni o citazioni inventate; numeri dello strumento non riportati
   fedelmente; informazioni attribuite a una fonte che non le contiene), con una frase che li descriva.
4. Annota le affermazioni **non supportate** che non sono errori gravi.
5. Se ritieni che la risposta di riferimento sia sbagliata, dillo esplicitamente invece di penalizzare il sistema.

Scrivi `SCORES.json` con questa struttura:
{"D04": {"A": {"items": [punti per criterio...], "serious_errors": [...], "unsupported": [...],
               "citation_errors": [...], "notes": "..."}, "B": {...}, "C": {...}, "D": {...}, "reference_doubts": "..."}, ...}
e `SCORING_NOTES.md` con un commento breve per domanda. Non scrivere confronti complessivi tra i sistemi.
"""


def analyze(scorer, usage_path=None):
    Q = {q["agent_id"]: q for q in dataset()["questions"]}
    key = json.loads((HERE / "BLIND_KEY.json").read_text())["mapping"]
    inv = {v: k for k, v in key.items()}
    auto = json.loads((HERE / "auto_checks.json").read_text())
    S = {}
    for b in sorted(Path(scorer).glob("batch_*")):
        sc = json.loads((b / "SCORES.json").read_text(encoding="utf-8"))
        RUN.mkdir(parents=True, exist_ok=True)
        shutil.copy(b / "SCORES.json", RUN / f"SCORES_{b.name}.json")
        if (b / "SCORING_NOTES.md").exists():
            shutil.copy(b / "SCORING_NOTES.md", RUN / f"SCORING_NOTES_{b.name}.md")
        S.update({k: v for k, v in sc.items() if k in Q})
    per = {a: {} for a in key}
    for qid, d in S.items():
        rub = Q[qid]["rubric"]
        for lab, arch in inv.items():
            it = d[lab]["items"]
            prim = [(p, r["points"]) for p, r in zip(it, rub) if r["basis"] in ("source", "tool", "abstain")]
            alln = [(p, r["points"]) for p, r in zip(it, rub)]
            per[arch][qid] = dict(primary=sum(p for p, _ in prim) / max(1, sum(m for _, m in prim)),
                                  with_deductions=sum(p for p, _ in alln) / max(1, sum(m for _, m in alln)),
                                  serious=len(d[lab].get("serious_errors") or []), citation_errors=len(d[lab].get("citation_errors") or []),
                                  unsupported=len(d[lab].get("unsupported") or []), category=Q[qid]["category"])
    qs = sorted(S)
    rng = random.Random(20261207)
    B = 10000
    res = {}
    for arch in key:
        vals = [per[arch][q]["primary"] for q in qs]
        boots = sorted(sum(vals[rng.randrange(len(vals))] for _ in vals) / len(vals) for _ in range(B))
        res[arch] = dict(mean_primary=sum(vals) / len(vals), ci95=[boots[int(0.025 * B)], boots[int(0.975 * B)]],
                         mean_with_deductions=sum(per[arch][q]["with_deductions"] for q in qs) / len(qs),
                         serious_errors=sum(per[arch][q]["serious"] for q in qs), citation_errors=sum(per[arch][q]["citation_errors"] for q in qs),
                         unsupported=sum(per[arch][q]["unsupported"] for q in qs),
                         tool_correct=sum(v for k, v in auto["tool_ok"].items() if k.startswith(arch + "|")),
                         tool_total=sum(1 for k in auto["tool_ok"] if k.startswith(arch + "|")),
                         by_category={c: sum(per[arch][q]["primary"] for q in qs if per[arch][q]["category"] == c) /
                                      max(1, sum(1 for q in qs if per[arch][q]["category"] == c)) for c in ("XP", "TL", "CI", "AS")},
                         auto=auto["auto"][arch])
    best = max(res, key=lambda a: res[a]["mean_primary"])
    for arch in key:
        diffs = [per[best][q]["primary"] - per[arch][q]["primary"] for q in qs]
        boots = sorted(sum(diffs[rng.randrange(len(diffs))] for _ in diffs) / len(diffs) for _ in range(B))
        res[arch]["diff_vs_best"] = dict(mean=sum(diffs) / len(diffs), ci95=[boots[int(0.025 * B)], boots[int(0.975 * B)]])
    usage = json.loads(Path(usage_path).read_text()) if usage_path else {}
    out = dict(n_questions=len(qs), best_by_mean=best, results=res, per_question=per, usage=usage)
    (HERE / "results.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    L = ["# Valutazione architetture T2: risultati", "",
         f"*{len(qs)} domande (dataset t2-1.0). Punteggio primario = frazione dei punti di rubrica a base 'source', 'tool' o "
         "'abstain' assegnati da 4 valutatori ciechi (sottoagenti Claude), da controllare a cura dell'autore. IC 95% bootstrap "
         "sulle domande (10 000 ricampionamenti).*", "",
         "| Architettura | Primario | IC 95% | Diff. dalla migliore (IC 95%) | Con deduzioni | Errori gravi | Errori di citazione (valutatori) | Pagine inesistenti / citazioni non trovate (auto) | Strumento esatto |",
         "|---|---|---|---|---|---|---|---|---|"]
    for arch in sorted(res, key=lambda a: -res[a]["mean_primary"]):
        r, d = res[arch], res[arch]["diff_vs_best"]
        L.append(f"| {arch} | {r['mean_primary']:.3f} | [{r['ci95'][0]:.3f}, {r['ci95'][1]:.3f}] | {d['mean']:.3f} "
                 f"[{d['ci95'][0]:.3f}, {d['ci95'][1]:.3f}] | {r['mean_with_deductions']:.3f} | {r['serious_errors']} | "
                 f"{r['citation_errors']} | {r['auto']['bad_pages']} / {r['auto']['bad_quotes']} di {r['auto']['quotes']} | {r['tool_correct']}/{r['tool_total']} |")
    L += ["", "## Per categoria (punteggio primario medio)", "", "| Architettura | XP | TL | CI | AS |", "|---|---|---|---|---|"]
    for arch in ARCHS:
        c = res[arch]["by_category"]
        L.append(f"| {arch} | " + " | ".join(f"{c[k]:.2f}" for k in ("XP", "TL", "CI", "AS")) + " |")
    if usage:
        L += ["", "## Risorse (metadati dei sottoagenti; somma delle due metà)", "", "| Architettura | Token | Chiamate a strumenti | Durata (s) |", "|---|---|---|---|"]
        for arch in ARCHS:
            u = usage.get(arch, {})
            L.append(f"| {arch} | {u.get('tokens', '—')} | {u.get('tool_uses', '—')} | {u.get('duration_s', '—')} |")
    (HERE / "RESULTS.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    {"make": lambda: make(sys.argv[2]), "collect": lambda: collect(sys.argv[2], sys.argv[3]),
     "analyze": lambda: analyze(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)}[sys.argv[1]]()
