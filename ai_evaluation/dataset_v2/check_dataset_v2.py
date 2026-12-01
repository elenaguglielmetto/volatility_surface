"""Controlli automatici del dataset v2: ancore, coerenza, strumento, separazione. Scrive CHECK_REPORT_v2.md.

Esecuzione (dalla cartella del progetto):
    python ai_evaluation/dataset_v2/check_dataset_v2.py
Non esegue alcun confronto tra architetture.
"""
import difflib
import hashlib
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "method_specs" / "tools"))
sys.path.insert(0, str(ROOT))
from check_spec import norm_text, pdf_pages  # noqa: E402

SOURCES = {
    "LF2026": (ROOT / "papers/pdf/LF2026_ThiopheneIV__arXiv2605.22427v3.pdf",
               ROOT / "papers/source/LF2026_ThiopheneIV__arXiv2605.22427v3/thiophene_iv_mdpi.tex"),
    "CHS2024": (ROOT / "papers/pdf/CHS2024_TighterIVBounds__arXiv2302.08758v2.pdf",
                ROOT / "papers/source/CHS2024_TighterIVBounds__arXiv2302.08758v2/BSIV-Bounds.tex"),
}
EXPECTED = {"XP": 6, "AS": 6, "CI": 5, "AM": 5, "AB": 3, "TL": 5}
DIFFICULTIES = {"medium", "hard", "very hard"}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def detex(s):
    """Toglie il markup LaTeX più comune per confrontare un'ancora di testo con il sorgente."""
    s = re.sub(r"\\(cite|citet|citep|ref|eqref|label)\{[^}]*\}", "", s)
    s = re.sub(r"\\bibinfo\{[^}]*\}", "", s)                    # campi BibTeX nelle .bbl: \bibinfo{title}{...}
    s = re.sub(r"\\[\"'`^~]\{?([A-Za-z])\}?", r"\1", s)        # accenti: J\"ackel -> Jackel
    s = re.sub(r"\\[A-Za-z]+\*?", "", s)
    s = s.replace("$", "").replace("{", "").replace("}", "").replace("~", " ").replace("--", "-")
    return s


def strip_accents(s):
    import unicodedata
    return "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))


def main():
    data = json.loads((HERE / "dataset_v2.json").read_text(encoding="utf-8"))
    Q = data["questions"]
    rep, flags = [], {}

    def flag(qid, msg):
        flags.setdefault(qid, []).append(msg)

    rep += [f"# Dataset {data['meta']['version']}: report dei controlli automatici", "",
            f"*Generato da `check_dataset_v2.py`. Impronta di `dataset_v2.json`: `{sha(HERE / 'dataset_v2.json')}`.*", ""]

    # ---------------------------------------------------------------- 1. fonti e impronte
    rep += ["## 1. Fonti", "", "| Fonte | File | SHA-256 | Nelle impronte del progetto |", "|---|---|---|---|"]
    known = (ROOT / "bibliography/pdf_checksums_sha256.txt").read_text() + \
        ((ROOT / "bibliography/source_checksums_sha256.txt").read_text()
         if (ROOT / "bibliography/source_checksums_sha256.txt").exists() else "")
    loaded = {}
    for sid, (pdf, tex) in SOURCES.items():
        for f in (pdf, tex):
            h = sha(f)
            rep.append(f"| {sid} | `{f.name}` | `{h[:16]}…` | {'sì' if h in known else '**NO**'} |")
        loaded[sid] = {"pages": [norm_text(p) for p in pdf_pages(str(pdf))],
                       "tex": tex.read_text(encoding="utf-8").splitlines()}
    rep.append("")

    # ---------------------------------------------------------------- 2. struttura
    ids = [q["id"] for q in Q]
    aids = [q.get("agent_id") for q in Q]
    cats = {c: sum(q["category"] == c for q in Q) for c in EXPECTED}
    struct = []
    if len(Q) != 30:
        struct.append(f"numero di domande {len(Q)} invece di 30")
    if len(set(ids)) != len(ids) or len(set(aids)) != len(aids) or None in aids:
        struct.append("ID non unici o ID agente mancanti")
    if cats != EXPECTED:
        struct.append(f"conteggi per categoria {cats} diversi da {EXPECTED}")
    for q in Q:
        if q["difficulty"] not in DIFFICULTIES:
            flag(q["id"], f"difficoltà non valida: {q['difficulty']}")
        if not q["supports"]:
            flag(q["id"], "nessuna fonte")
        if not q["reference"]["supported"]:
            flag(q["id"], "risposta di riferimento senza parte 'supportato'")
        pts = [i["points"] for i in q["rubric"]]
        if not pts or any((not isinstance(p, int)) or p <= 0 for p in pts) or sum(pts) < 4:
            flag(q["id"], f"rubrica non valida: {pts}")
        if not q["serious_errors"]:
            flag(q["id"], "nessun errore grave definito")
        if (q["category"] == "TL") != (q["tool"] is not None):
            flag(q["id"], "uso dello strumento incoerente con la categoria")
        for i in q["rubric"]:
            if i.get("basis") not in {"source", "deduction", "interpretation", "tool"}:
                flag(q["id"], f"base del criterio non valida: {i.get('basis')}")
        if "approved" in q.get("review_status", "").lower().replace("not approved", ""):
            flag(q["id"], "stato di revisione dichiara un'approvazione")
        if not q.get("pilot"):
            flag(q["id"], "idoneità al pilota mancante")
        if any(i["basis"] == "interpretation" for i in q["rubric"]) and not q["pilot"].startswith("exclude"):
            flag(q["id"], "criterio interpretativo ma domanda inclusa nel pilota")
    meta = data["meta"]
    if "approved" in meta["status"].lower().replace("not human-approved", "") or "validated" in meta["status"].lower().replace("not validated", ""):
        struct.append("lo stato del dataset dichiara approvazione o validazione")
    diffs = {d: sum(q["difficulty"] == d for q in Q) for d in sorted(DIFFICULTIES)}
    bases = {}
    for q in Q:
        for i in q["rubric"]:
            bases[i["basis"]] = bases.get(i["basis"], 0) + i["points"]
    pil = {}
    for q in Q:
        k = q["pilot"].split(" (")[0].split(":")[0]
        pil[k] = pil.get(k, 0) + 1
    rep += ["## 2. Struttura", "", f"- Versione: {meta['version']}; stato: {meta['status']}.",
            f"- Punti di rubrica per base: {bases}. Idoneità al pilota: {pil}.",
            f"- Domande: {len(Q)}; per categoria: {cats}; per difficoltà: {diffs}.",
            f"- Esito: {'OK' if not struct else '; '.join(struct)}.", ""]

    # ---------------------------------------------------------------- 3. ancore
    rep += ["## 3. Ancore", "",
            "Controllo principale: l'ancora compare sulla pagina dichiarata del PDF. Controllo secondario: l'ancora "
            "compare nelle righe LaTeX dichiarate (dopo aver tolto il markup).", "",
            "| Domanda | Fonte | Pagina | Righe | Ancora | PDF | LaTeX |", "|---|---|---|---|---|---|---|"]
    n_anchor, n_pdf_fail, n_tex_fail = 0, 0, 0
    for q in Q:
        for s in q["supports"]:
            n_anchor += 1
            src = loaded[s["src"]]
            a = norm_text(s["anchor"])
            page_ok = 1 <= s["page"] <= len(src["pages"]) and a in src["pages"][s["page"] - 1]
            if page_ok:
                pdf_res = "✅"
            else:
                found = [i + 1 for i, p in enumerate(src["pages"]) if a in p]
                pdf_res = f"❌ trovata a p. {found}" if found else "❌ non trovata"
                n_pdf_fail += 1
                flag(q["id"], f"ancora '{s['anchor']}' non sulla p. {s['page']} ({pdf_res})")
            lo, hi = s["lines"]
            if "tex" in s and s["tex"] is None:          # contenuto di una figura: nessun testo nel .tex
                rep.append(f"| {q['id']} | {s['src']} | {s['page']} | figura | `{s['anchor']}` | {pdf_res} | n.a. (testo della figura) |")
                continue
            tex_lines = src["tex"]
            if s.get("tex"):                              # file alternativo nella stessa cartella (es. .bbl)
                tex_lines = (SOURCES[s["src"]][1].parent / s["tex"]).read_text(encoding="utf-8").splitlines()
            in_range = 1 <= lo <= hi <= len(tex_lines)
            window = norm_text(strip_accents(detex("\n".join(tex_lines[lo - 1:hi])))) if in_range else ""
            whole = norm_text(strip_accents(detex("\n".join(tex_lines))))
            ak = norm_text(strip_accents(s["anchor"]))
            if in_range and ak in window:
                tex_res = "✅"
            elif ak in whole:
                tex_res = "⚠️ fuori dalle righe dichiarate"
                n_tex_fail += 1
                flag(q["id"], f"ancora '{s['anchor']}' presente nel LaTeX ma fuori dalle righe {lo}-{hi}")
            else:
                tex_res = "⚠️ non trovata (markup?)"
                n_tex_fail += 1
                flag(q["id"], f"ancora '{s['anchor']}' non trovata nel LaTeX (probabile markup): controllo a mano")
            rep.append(f"| {q['id']} | {s['src']} | {s['page']} | {lo}–{hi} | `{s['anchor']}` | {pdf_res} | {tex_res} |")
    rep += ["", f"- Ancore: {n_anchor}; fallite sul PDF: **{n_pdf_fail}**; avvisi sul LaTeX: {n_tex_fail}.", ""]

    # ---------------------------------------------------------------- 4. risposta nella domanda
    rep += ["## 4. La risposta compare nella domanda?", ""]
    leaks = []
    for q in Q:
        qn = norm_text(q["question"]).lower()
        for k in q["answer_keys"]:
            if norm_text(k).lower() in qn:
                leaks.append(f"{q['id']}: `{k}`")
                flag(q["id"], f"la chiave di risposta '{k}' compare nella domanda")
    rep += [f"- Chiavi controllate: {sum(len(q['answer_keys']) for q in Q)}; trovate nella domanda: "
            f"{', '.join(leaks) if leaks else 'nessuna'}.", ""]

    # ---------------------------------------------------------------- 5. riuso delle 15 domande del run 1
    old = (ROOT / "ai_evaluation/T1_source_fidelity/QUESTIONS.md").read_text(encoding="utf-8")
    old_q = [re.sub(r"^\d+\.\s*", "", l).strip() for l in old.splitlines() if re.match(r"^\d+\.\s", l)]
    rep += ["## 5. Riuso delle domande del run 1", "",
            f"Domande del run 1 lette: {len(old_q)}. Somiglianza testuale (difflib) di ogni domanda v2 con la più vicina "
            "del run 1; soglia di segnalazione 0.60.", "", "| Domanda v2 | Più vicina (run 1) | Somiglianza |", "|---|---|---|"]
    for q in Q:
        best = max(((difflib.SequenceMatcher(None, q["question"].lower(), o.lower()).ratio(), i + 1)
                    for i, o in enumerate(old_q)), default=(0, 0))
        mark = " **⚠️**" if best[0] >= 0.60 else ""
        if best[0] >= 0.60:
            flag(q["id"], f"somiglianza {best[0]:.2f} con la domanda {best[1]} del run 1")
        rep.append(f"| {q['id']} | Q{best[1]} | {best[0]:.2f}{mark} |")
    rep.append("")

    # ---------------------------------------------------------------- 6. strumento T1
    from t1_core.api import implied_volatility
    rep += ["## 6. Strumento T1: le chiamate attese riproducono gli output attesi?", "",
            "| Domanda | Argomenti | Esito | Stato | sigma attesa | sigma ottenuta | Altri campi |", "|---|---|---|---|---|---|---|"]
    n_tool_fail = 0
    for q in Q:
        if not q["tool"]:
            continue
        for c in q["tool"]["calls"]:
            r = implied_volatility(*c["args"])
            e = c["expected"]
            d = r.diagnostics
            ok = r.outcome.value == e["outcome"] and r.status == e["status"]
            sig_ok = (math.isnan(r.sigma) if e["sigma"] is None else r.sigma == e["sigma"])
            extra = []
            for key in ("branch", "seed_source", "was_itm"):
                if key in e and getattr(d, key) != e[key]:
                    extra.append(f"{key} {getattr(d, key)!r} ≠ {e[key]!r}")
            if "itm_amplification_approx" in e and not math.isclose(d.itm_amplification, e["itm_amplification_approx"], rel_tol=1e-3):
                extra.append(f"itm_amplification {d.itm_amplification:.6g} ≠ ~{e['itm_amplification_approx']:.6g}")
            good = ok and sig_ok and not extra
            n_tool_fail += not good
            if not good:
                flag(q["id"], f"output dello strumento diverso dall'atteso per {c['args']}")
            rep.append(f"| {q['id']} | `{c['args']}` | {r.outcome.value} {'✅' if ok else '❌'} | {r.status} | "
                       f"{e['sigma']!r} | {r.sigma!r} {'✅' if sig_ok else '❌'} | {'; '.join(extra) or '✅'} |")
    rep += ["", f"- Chiamate fallite: **{n_tool_fail}**.", ""]

    # ---------------------------------------------------------------- 7. separazione del pacchetto agenti
    pkg = (HERE / "agent_package/QUESTIONS_v2.md").read_text(encoding="utf-8") + \
        (HERE / "agent_package/T1_TOOL_SPEC.md").read_text(encoding="utf-8")
    sep, info = [], []
    pkg_n = " " + re.sub(r"\s+", " ", pkg.lower()) + " "
    if re.search(r"V2-[A-Z]{2}\d\d", pkg):
        sep.append("ID interni (con categoria) presenti nel pacchetto")
    for q in Q:
        # frammenti delle risposte di riferimento (8 parole consecutive) nel pacchetto
        ref_txt = " ".join(q["reference"]["supported"] + q["reference"]["deduction"] + q["reference"]["implementation"]
                           + q["reference"].get("provisional", []) + q.get("alternatives_accepted", [])).lower()
        words = re.findall(r"\S+", ref_txt)
        qtxt = " " + " ".join(re.sub(r"\s+", " ", o["question"].lower()) for o in Q) + " "   # testo di TUTTE le domande
        for i in range(len(words) - 7):
            sh = " " + " ".join(words[i:i + 8]) + " "
            if sh in pkg_n and sh not in qtxt:
                sep.append(f"frammento della risposta {q['id']} nel pacchetto: '{sh.strip()}'")
                break
        for c in (q["tool"] or {}).get("calls", []):
            s = c["expected"].get("sigma")
            if s is not None and repr(s) in pkg and repr(s) not in q["question"]:
                sep.append(f"sigma attesa {s!r} ({q['id']}) presente nel pacchetto")
        # solo informazione: chiavi di una domanda che compaiono nel testo di ALTRE domande
        for k in [k for k in q["answer_keys"] if len(k) >= 5 and not re.fullmatch(r"[\d.e+-]+", k)]:
            for o in Q:
                if o is not q and norm_text(k).lower() in norm_text(o["question"]).lower():
                    info.append(f"chiave '{k}' di {q['id']} compare nella domanda {o['id']}")
    rep += ["## 7. Separazione del pacchetto per gli agenti", "",
            f"- Esito: {'OK, nessun frammento delle risposte, nessuna sigma attesa, nessun ID interno nel pacchetto' if not sep else '; '.join(sep)}.",
            f"- Solo informazione (suggerimenti incrociati tra domande): {'; '.join(info) if info else 'nessuno'}.",
            "- I nomi degli esiti dello strumento (es. `BELOW_INTRINSIC`) sono volutamente nella documentazione dello strumento.", ""]

    # ---------------------------------------------------------------- 8. domande da verificare a mano
    rep += ["## 8. Domande che richiedono verifica umana", "",
            "Tutte le risposte di riferimento sono DRAFT e vanno riviste sul PDF. Questa tabella elenca le verifiche "
            "**mirate**: problemi trovati dai controlli e punti segnalati nel dataset come deduzioni o interpretazioni AI.", "",
            "| Domanda | ID agente | Motivi |", "|---|---|---|"]
    by_id = {q["id"]: q for q in Q}
    need = {}
    for q in Q:
        for h in q["human_check"]:
            need.setdefault(q["id"], []).append(h)
    for qid, msgs in flags.items():
        need.setdefault(qid, []).extend(f"[controllo] {m}" for m in msgs)
    for qid in sorted(need):
        rep.append(f"| {qid} | {by_id[qid]['agent_id']} | {' · '.join(need[qid])} |")
    rep += ["", f"- Domande con verifica mirata: **{len(need)}** su {len(Q)}.", ""]

    (HERE / "CHECK_REPORT_v2.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    print(f"ancore {n_anchor}, PDF falliti {n_pdf_fail}, avvisi LaTeX {n_tex_fail}, strumento falliti {n_tool_fail}, "
          f"chiavi nella domanda {len(leaks)}, separazione {'OK' if not sep else sep}, struttura {'OK' if not struct else struct}, "
          f"verifica umana {len(need)}")
    for qid in sorted(flags):
        print(qid, flags[qid])


if __name__ == "__main__":
    main()
