"""Valutazione architetture v1: raccolta, controlli automatici, pacchetti ciechi, analisi finale.

    python ai_evaluation/arch_eval_v1/collect_and_score.py collect WORK_DIR SCORER_DIR
    python ai_evaluation/arch_eval_v1/collect_and_score.py analyze SCORER_DIR [USAGE_JSON]

collect: copia risposte e log in runs/2026-11-17/<arch>/, controlli automatici (AUTO_CHECKS.md), anonimizzazione delle
  4 architetture con lettere casuali (BLIND_KEY.json, NON consegnata ai valutatori), 4 pacchetti di valutazione da 7
  domande ciascuno in SCORER_DIR/batch_{1..4}/ (stesse istruzioni di valutazione del pilota).
analyze: legge SCORES.json dei 4 valutatori, ricompone per architettura e calcola: punteggio sui criteri a base
  'source'/'tool' (primario), con e senza le deduzioni AI, AM05 a parte (sensibilità), errori gravi, errori di
  citazione, uso corretto dello strumento; intervalli di confidenza bootstrap sulle domande (10 000 ricampionamenti,
  seme fisso) e differenze appaiate rispetto alla migliore. Scrive RESULTS.md e results.json.
"""
import json
import random
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
DS = ROOT / "ai_evaluation/dataset_v2"
RUN = HERE / "runs/2026-11-17"
ARCHS = ["direct", "rag", "cag", "kag"]
sys.path.insert(0, str(ROOT))


def sections(md):
    parts = re.split(r"(?m)^##\s+(D\d\d)\b.*$", md)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}


def jl(p):
    return [json.loads(l) for l in Path(p).read_text(encoding="utf-8").splitlines() if l.strip()] if Path(p).exists() else []


def dataset():
    data = json.loads((DS / "dataset_v2.json").read_text(encoding="utf-8"))
    Q = sorted([q for q in data["questions"] if q["id"] not in ("V2-AS03", "V2-AS05")], key=lambda q: q["agent_id"])
    return Q


def collect(work, scorer):
    from t1_system.assistant import verify
    work, scorer = Path(work), Path(scorer)
    Q = dataset()
    if RUN.exists():
        shutil.rmtree(RUN)
    ans, logs = {}, {}
    for arch in ARCHS:
        ans[arch], logs[arch] = {}, {"tool": [], "retr": [], "access": ""}
        for h in ("A", "B"):
            w = work / f"{arch}_{h}"
            dst = RUN / arch / h
            dst.mkdir(parents=True)
            for name in ("ANSWERS.md", "ACCESS_LOG.md", "tool_calls.jsonl", "retrieval_log.jsonl"):
                if (w / name).exists():
                    shutil.copy(w / name, dst / name)
            if (w / "ANSWERS.md").exists():
                ans[arch].update(sections((w / "ANSWERS.md").read_text(encoding="utf-8")))
            logs[arch]["tool"] += jl(w / "tool_calls.jsonl")
            logs[arch]["retr"] += jl(w / "retrieval_log.jsonl")
            logs[arch]["access"] += (w / "ACCESS_LOG.md").read_text(encoding="utf-8") if (w / "ACCESS_LOG.md").exists() else ""
    rep = ["# Valutazione architetture v1: controlli automatici", "",
           "*Controlli meccanici (non punteggi). Citazioni: pagine inesistenti e frasi tra virgolette non trovate nelle "
           "fonti (verify.check_citations).*", "",
           "| Architettura | Risposte | Chiamate strumento | Ricerche/interrogazioni | Citazioni | Pagine inesistenti | Frasi citate | Frasi non trovate | Riferimenti sospetti nel log |",
           "|---|---|---|---|---|---|---|---|---|"]
    auto = {}
    for arch in ARCHS:
        cites = [verify.check_citations(a) for a in ans[arch].values()]
        sus = sorted(set(re.findall(r"(/Users/[^\s`)]+|method_specs|dataset_v2|REFERENCE|corpus_chunks|kag_graph)",
                                    logs[arch]["access"])))
        auto[arch] = dict(n_answers=len(ans[arch]), n_tool=len(logs[arch]["tool"]), n_retr=len(logs[arch]["retr"]),
                          n_cit=sum(c["n_citations"] for c in cites), bad_pages=sum(c["n_bad_pages"] for c in cites),
                          n_quotes=sum(c["n_quotes"] for c in cites), bad_quotes=sum(c["n_unverified_quotes"] for c in cites),
                          suspicious=sus)
        a = auto[arch]
        rep.append(f"| {arch} | {a['n_answers']}/{len(Q)} | {a['n_tool']} | {a['n_retr']} | {a['n_cit']} | {a['bad_pages']} | "
                   f"{a['n_quotes']} | {a['bad_quotes']} | {sus or 'nessuno'} |")
    rep += ["", "## Strumento T1: chiamata attesa eseguita e valore atteso riportato", "",
            "| Domanda | " + " | ".join(ARCHS) + " |", "|---|" + "---|" * len(ARCHS)]
    tool_ok = {}
    for q in Q:
        if not q["tool"]:
            continue
        cells = []
        for arch in ARCHS:
            okc = True
            for c in q["tool"]["calls"]:
                exp = [str(x) for x in c["args"]]
                hit = any(t["args"][0] == exp[0] and len(t["args"]) == len(exp) and
                          all(abs(float(x) - float(y)) <= 1e-12 * max(1, abs(float(y))) for x, y in zip(t["args"][1:], exp[1:]))
                          for t in logs[arch]["tool"])
                e = c["expected"]
                token = repr(e["sigma"]) if e["sigma"] is not None else e["status"]
                okc = okc and hit and token in ans[arch].get(q["agent_id"], "")
            tool_ok[(arch, q["id"])] = okc
            cells.append("sì" if okc else "**no**")
        rep.append(f"| {q['id']} ({q['agent_id']}) | " + " | ".join(cells) + " |")
    (HERE / "AUTO_CHECKS.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    (HERE / "auto_checks.json").write_text(json.dumps({"auto": auto, "tool_ok": {f"{a}|{q}": v for (a, q), v in tool_ok.items()}},
                                                      indent=1), encoding="utf-8")
    # ---- pacchetti ciechi
    rng = random.Random(20261117)
    letters = ["A", "B", "C", "D"]
    rng.shuffle(letters)
    key = dict(zip(ARCHS, letters))
    (HERE / "BLIND_KEY.json").write_text(json.dumps({"seed": 20261117, "mapping": key}, indent=1), encoding="utf-8")
    if scorer.exists():
        shutil.rmtree(scorer)
    instr = (ROOT / "ai_evaluation/pilot_arch_v1/collect_and_prepare_scoring.py").read_text(encoding="utf-8")
    instr = re.search(r'SCORING_INSTRUCTIONS = """(.*?)"""', instr, re.S).group(1)
    instr = instr.replace("due sistemi anonimi (X e Y)", "quattro sistemi anonimi (A, B, C, D)").replace(
        "alle stesse 10 domande", "alle stesse domande di questo pacchetto").replace('"X": {', '"A": {').replace(
        '"Y": {...}', '"B": {...}, "C": {...}, "D": {...}').replace("tra X e Y", "tra i sistemi")
    batches = [Q[i::4] for i in range(4)]
    for b, qs in enumerate(batches, 1):
        d = scorer / f"batch_{b}"
        (d / "sources").mkdir(parents=True)
        for s in (work / "direct_A/sources").iterdir():
            shutil.copy(s, d / "sources" / s.name)
        (d / "SCORING_INSTRUCTIONS.md").write_text(instr, encoding="utf-8")
        for arch, lab in key.items():
            out = [f"# Risposte del sistema {lab}", ""]
            for q in qs:
                out += [f"## {q['agent_id']}", "", ans[arch].get(q["agent_id"], "(nessuna risposta)"), ""]
            (d / f"ANSWERS_{lab}.md").write_text("\n".join(out), encoding="utf-8")
        pk = ["# Pacchetto di valutazione", ""]
        for q in qs:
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
                pk += ["", "**Alternative accettate:**"] + [f"- {x}" for x in q["alternatives_accepted"]]
            pk += ["", "**Errori gravi:** " + "; ".join(q["serious_errors"])]
            if q["tool"]:
                pk += ["", "**Strumento, output atteso:**"] + [f"- args `{c['args']}` → {c['expected']}" for c in q["tool"]["calls"]]
            pk.append("")
        (d / "SCORING_PACKET.md").write_text("\n".join(pk), encoding="utf-8")
    print(json.dumps({"auto": auto, "blind_key_written": True, "batches": [len(b) for b in batches]}, indent=1))


def analyze(scorer, usage_path=None):
    Q = {q["agent_id"]: q for q in dataset()}
    key = json.loads((HERE / "BLIND_KEY.json").read_text())["mapping"]
    inv = {v: k for k, v in key.items()}
    auto = json.loads((HERE / "auto_checks.json").read_text())
    S = {}
    for b in sorted(Path(scorer).glob("batch_*")):
        sc = json.loads((b / "SCORES.json").read_text(encoding="utf-8"))
        shutil.copy(b / "SCORES.json", RUN / f"SCORES_{b.name}.json")
        if (b / "SCORING_NOTES.md").exists():
            shutil.copy(b / "SCORING_NOTES.md", RUN / f"SCORING_NOTES_{b.name}.md")
        S.update({k: v for k, v in sc.items() if k in Q})
    per = {a: {} for a in key}
    for qid, d in S.items():
        rub = Q[qid]["rubric"]
        for lab, arch in inv.items():
            it = d[lab]["items"]
            prim = [(p, r["points"]) for p, r in zip(it, rub) if r["basis"] in ("source", "tool")]
            alln = [(p, r["points"]) for p, r in zip(it, rub) if r["basis"] != "interpretation"]
            per[arch][qid] = dict(primary=sum(p for p, _ in prim) / max(1, sum(m for _, m in prim)),
                                  with_deductions=sum(p for p, _ in alln) / max(1, sum(m for _, m in alln)),
                                  serious=len(d[lab].get("serious_errors", []) or []),
                                  citation_errors=len(d[lab].get("citation_errors", []) or []),
                                  unsupported=len(d[lab].get("unsupported", []) or []),
                                  category=Q[qid]["category"])
    main_q = sorted(q for q in S if Q[q]["id"] != "V2-AM05")
    rng = random.Random(20261117)
    B = 10000
    res = {}
    for arch in key:
        vals = [per[arch][q]["primary"] for q in main_q]
        boots = []
        for _ in range(B):
            smp = [vals[rng.randrange(len(vals))] for _ in vals]
            boots.append(sum(smp) / len(smp))
        boots.sort()
        res[arch] = dict(mean_primary=sum(vals) / len(vals), ci95=[boots[int(0.025 * B)], boots[int(0.975 * B)]],
                         mean_with_deductions=sum(per[arch][q]["with_deductions"] for q in main_q) / len(main_q),
                         serious_errors=sum(per[arch][q]["serious"] for q in main_q),
                         citation_errors=sum(per[arch][q]["citation_errors"] for q in main_q),
                         unsupported=sum(per[arch][q]["unsupported"] for q in main_q),
                         am05_sensitivity=per[arch].get(next((k for k, v in Q.items() if v["id"] == "V2-AM05"), ""), {}).get("primary"),
                         tool_correct=sum(v for k, v in auto["tool_ok"].items() if k.startswith(arch + "|")),
                         tool_total=sum(1 for k in auto["tool_ok"] if k.startswith(arch + "|")),
                         by_category={c: sum(per[arch][q]["primary"] for q in main_q if per[arch][q]["category"] == c) /
                                      max(1, sum(1 for q in main_q if per[arch][q]["category"] == c))
                                      for c in ("XP", "AS", "CI", "AM", "AB", "TL")},
                         auto=auto["auto"][arch])
    best = max(res, key=lambda a: res[a]["mean_primary"])
    for arch in key:
        diffs = [per[best][q]["primary"] - per[arch][q]["primary"] for q in main_q]
        boots = []
        for _ in range(B):
            smp = [diffs[rng.randrange(len(diffs))] for _ in diffs]
            boots.append(sum(smp) / len(smp))
        boots.sort()
        res[arch]["diff_vs_best"] = dict(mean=sum(diffs) / len(diffs), ci95=[boots[int(0.025 * B)], boots[int(0.975 * B)]])
    usage = json.loads(Path(usage_path).read_text()) if usage_path else {}
    out = dict(n_questions_primary=len(main_q), best_by_mean=best, results=res, per_question=per, usage=usage)
    (HERE / "results.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    L = ["# Valutazione architetture v1: risultati", "",
         f"*{len(main_q)} domande primarie (dataset v2.1; AS03/AS05 escluse; AM05 a parte). Punteggio primario = frazione "
         "dei punti di rubrica a base 'source' o 'tool' assegnati da 4 valutatori ciechi (sottoagenti Claude). IC 95% "
         "bootstrap sulle domande (10 000 ricampionamenti). Punteggi assegnati da valutatori automatici, da controllare a cura dell'autore.*", "",
         "| Architettura | Primario | IC 95% | Diff. dalla migliore (IC 95%) | Con deduzioni | Errori gravi | Errori di citazione (valutatori) | Pagine inesistenti / frasi non trovate (auto) | Strumento corretto | AM05 (sensibilità) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for arch in sorted(res, key=lambda a: -res[a]["mean_primary"]):
        r = res[arch]
        d = r["diff_vs_best"]
        L.append(f"| {arch} | {r['mean_primary']:.3f} | [{r['ci95'][0]:.3f}, {r['ci95'][1]:.3f}] | {d['mean']:.3f} "
                 f"[{d['ci95'][0]:.3f}, {d['ci95'][1]:.3f}] | {r['mean_with_deductions']:.3f} | {r['serious_errors']} | "
                 f"{r['citation_errors']} | {r['auto']['bad_pages']} / {r['auto']['bad_quotes']} | {r['tool_correct']}/{r['tool_total']} | "
                 f"{'—' if r['am05_sensitivity'] is None else f'{r['am05_sensitivity']:.2f}'} |")
    L += ["", "## Per categoria (punteggio primario medio)", "", "| Architettura | XP | AS | CI | AM | AB | TL |", "|---|---|---|---|---|---|---|"]
    for arch in ARCHS:
        c = res[arch]["by_category"]
        L.append(f"| {arch} | " + " | ".join(f"{c[k]:.2f}" for k in ("XP", "AS", "CI", "AM", "AB", "TL")) + " |")
    if usage:
        L += ["", "## Risorse (dai metadati dei sottoagenti; somma delle due metà)", "", "| Architettura | Token | Chiamate a strumenti | Durata (s) |", "|---|---|---|---|"]
        for arch in ARCHS:
            u = usage.get(arch, {})
            L.append(f"| {arch} | {u.get('tokens', '—')} | {u.get('tool_uses', '—')} | {u.get('duration_s', '—')} |")
    (HERE / "RESULTS.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "collect":
        collect(sys.argv[2], sys.argv[3])
    else:
        analyze(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
