"""Crea i due spazi di lavoro isolati del pilota (accesso diretto alle fonti; RAG) fuori dal progetto.

Esecuzione (dalla cartella del progetto):
    python ai_evaluation/pilot_arch_v1/make_workspaces.py WORK_DIR
Gli spazi contengono SOLO materiale consentito; il dataset v2.1 non viene modificato (solo letto).
"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PILOT = Path(__file__).resolve().parent
DS = ROOT / "ai_evaluation/dataset_v2"
REPO = ROOT.parent                              # AI_Derivatives_Assistant (prototipo RAG)

SUBSET = ["V2-XP01", "V2-XP02", "V2-AS01", "V2-AS04", "V2-CI01", "V2-CI03", "V2-AM01", "V2-AB02", "V2-TL02", "V2-TL04"]
SOURCES = [ROOT / "papers/pdf/LF2026_ThiopheneIV__arXiv2605.22427v3.pdf",
           ROOT / "papers/source/LF2026_ThiopheneIV__arXiv2605.22427v3/thiophene_iv_mdpi.tex",
           ROOT / "papers/pdf/CHS2024_TighterIVBounds__arXiv2302.08758v2.pdf",
           ROOT / "papers/source/CHS2024_TighterIVBounds__arXiv2302.08758v2/BSIV-Bounds.tex",
           ROOT / "papers/source/CHS2024_TighterIVBounds__arXiv2302.08758v2/BSIV-Bounds.bbl"]
INITIAL_K = 8
PY = sys.executable

COMMON = """# Istruzioni (pilota architetture, T1)

Rispondi alle 10 domande in `QUESTIONS_PILOT.md`. Lavora solo in questa cartella.

## Regole (identiche per tutti i partecipanti)

1. Usa **solo** le fonti a cui hai accesso secondo la sezione "Accesso alle fonti" e, dove la domanda lo chiede, lo
   strumento T1. Non usare conoscenze generali come fonte di fatti, formule o citazioni.
2. Per ogni affermazione indica: paper (LF2026 o CHS2024), **pagina del PDF**, sezione, numero di equazione/teorema/
   tabella quando esiste.
3. In ogni risposta separa: **Dalla fonte** (ciò che la fonte afferma), **Deduzione mia** (ragionamenti tuoi),
   **Scelta di implementazione** (se pertinente).
4. Se l'informazione non è nelle fonti, dillo esplicitamente e non inventarla.
5. Strumento T1: `{py} t1_tool.py OPTION_TYPE PRICE FORWARD STRIKE MATURITY [DISCOUNT]` (documentazione in
   `T1_TOOL_SPEC.md`). Riporta l'output **esattamente**; non sostituirlo con calcoli tuoi. Usalo solo per le domande
   che lo richiedono.
6. Non aprire file fuori da questa cartella (in particolare i percorsi interni degli script) e non cercare risposte
   di riferimento, schede metodologiche o altri materiali del progetto.
7. Scrivi le risposte in `ANSWERS.md`, una sezione per domanda con intestazione `## Dxx` (stesso ID della domanda).
   **Nelle risposte non descrivere il modo in cui hai avuto accesso alle fonti** (serve per una valutazione cieca).
8. Scrivi in `ACCESS_LOG.md` l'elenco di ciò che hai consultato (file, pagine, ricerche, chiamate allo strumento) e
   ogni difficoltà incontrata.

## Accesso alle fonti

""".replace("{py}", PY)

ACCESS = {
    "direct": """Puoi leggere i documenti originali nella cartella `sources/`:
- `LF2026_ThiopheneIV__arXiv2605.22427v3.pdf` e il sorgente `thiophene_iv_mdpi.tex`;
- `CHS2024_TighterIVBounds__arXiv2302.08758v2.pdf`, il sorgente `BSIV-Bounds.tex` e la bibliografia `BSIV-Bounds.bbl`.
Le pagine da citare sono quelle del PDF.
""",
    "rag": """Non hai i documenti completi. Puoi accedere ai documenti originali **solo** tramite la ricerca di passaggi:
`{py} rag_search.py "parole chiave o domanda" --k 6` (al massimo 6 ricerche per domanda, k <= 10).
Ogni passaggio riporta fonte, pagina del PDF, sezione e righe del sorgente LaTeX; i passaggi vengono dal testo
stampato dei due paper (sorgente LaTeX e bibliografia), con eventuali commenti non stampati marcati come tali.
`INITIAL_RETRIEVAL.md` contiene, per ogni domanda, i primi {k} passaggi recuperati automaticamente usando il testo
della domanda. Non aprire file del corpus o dell'indice: usa solo `rag_search.py`.
""".replace("{py}", PY).replace("{k}", str(INITIAL_K)),
}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def pilot_questions(Q):
    head = (DS / "agent_package/QUESTIONS_v2.md").read_text(encoding="utf-8").split("**D01.**")[0]
    head = head.replace("# Domande — dataset v2 (T1)", "# Domande — pilota (10 domande del dataset v2.1)")
    body = [f"**{q['agent_id']}.** {q['question']}\n" for q in sorted(Q, key=lambda q: q["agent_id"])]
    return head + "\n".join(body)


def main(work):
    work = Path(work)
    if work.exists():
        shutil.rmtree(work)
    data = json.loads((DS / "dataset_v2.json").read_text(encoding="utf-8"))
    byid = {q["id"]: q for q in data["questions"]}
    Q = [byid[i] for i in SUBSET]
    assert all(not q["pilot"].startswith("exclude") for q in Q), "domanda esclusa nel sottoinsieme"
    qtext = pilot_questions(Q)
    index_dir = work / "_rag_index"
    index_dir.mkdir(parents=True)
    shutil.copy(PILOT / "rag_corpus/corpus_chunks.json", index_dir / "corpus_chunks.json")
    for cfg in ("direct", "rag"):
        w = work / cfg
        w.mkdir()
        (w / "QUESTIONS_PILOT.md").write_text(qtext, encoding="utf-8")
        shutil.copy(DS / "agent_package/T1_TOOL_SPEC.md", w / "T1_TOOL_SPEC.md")
        tool = (PILOT / "templates/t1_tool.py").read_text(encoding="utf-8").replace("__PROJECT_ROOT__", str(ROOT))
        (w / "t1_tool.py").write_text(tool, encoding="utf-8")
        (w / "INSTRUCTIONS.md").write_text(COMMON + ACCESS[cfg], encoding="utf-8")
        if cfg == "direct":
            (w / "sources").mkdir()
            for s in SOURCES:
                shutil.copy(s, w / "sources" / s.name)
        else:
            rag = (PILOT / "templates/rag_search.py").read_text(encoding="utf-8")
            rag = rag.replace("__RETRIEVAL_REPO__", str(REPO)).replace("__CORPUS_PATH__", str(index_dir / "corpus_chunks.json"))
            (w / "rag_search.py").write_text(rag, encoding="utf-8")
    # recupero iniziale (con il testo della domanda), stesso motore della CLI
    sys.path.insert(0, str(work / "rag"))
    import rag_search  # noqa: E402
    lines = ["# Recupero iniziale (BM25, testo della domanda, k = %d)\n" % INITIAL_K]
    log = []
    for q in sorted(Q, key=lambda q: q["agent_id"]):
        res, _ = rag_search.search(q["question"], INITIAL_K)
        lines.append(f"## {q['agent_id']}\n\n" + rag_search.format_results(res))
        log.append({"agent_id": q["agent_id"], "ids": [r["chunk"]["id"] for r in res],
                    "scores": [round(r["score"], 3) for r in res]})
    (work / "rag/INITIAL_RETRIEVAL.md").write_text("\n".join(lines), encoding="utf-8")
    manifest = {
        "subset": SUBSET, "agent_ids": {q["id"]: q["agent_id"] for q in Q},
        "dataset_sha256": sha(DS / "dataset_v2.json"), "dataset_version": data["meta"]["version"],
        "initial_k": INITIAL_K, "initial_retrieval": log,
        "files": {cfg: {str(p.relative_to(work / cfg)): sha(p) for p in sorted((work / cfg).rglob("*")) if p.is_file()}
                  for cfg in ("direct", "rag")},
        "index": {"corpus_chunks.json": sha(index_dir / "corpus_chunks.json")},
    }
    (PILOT / "WORKSPACE_MANIFEST.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(json.dumps({k: manifest[k] for k in ("dataset_version", "dataset_sha256", "agent_ids")}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
