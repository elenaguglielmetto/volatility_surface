# Valutazione dell'assistente AI per T2

Stesso protocollo di T1, applicato alle 5 fonti di T2.

- `build_dataset_t2.py` scrive `dataset_t2.json`: 25 domande con ancore verificate sul PDF, rubriche ed errori gravi. Scrive anche `REFERENCE_ANSWERS_T2.md` e `agent_package/`.
- `harness.py make WORK_DIR` prepara 8 cartelle isolate: direct, rag, cag e kag, ciascuna in due metà (A con 13 domande, B con 12).
- `PROMPTS.md`: i prompt esatti usati per i sottoagenti.
- `harness.py collect WORK_DIR SCORER_DIR`:
  - copia le risposte in `runs/2026-12-07/`;
  - esegue i controlli automatici (`auto_checks.json`);
  - assegna le lettere cieche (`BLIND_KEY.json`, seed 20261207);
  - prepara 4 pacchetti per i valutatori.
- `harness.py analyze SCORER_DIR usage.json` scrive `results.json` e `RESULTS.md`.
- `quote_check_filtered.json`: il controllo delle citazioni senza i falsi positivi del verificatore (nomi di campi, numeri dello strumento, testo su più righe).

## Esito (2026-12-07)

| Architettura | Primario | Token |
|---|---|---|
| direct | 1.000 | 280 k |
| RAG | 1.000 | 284 k |
| CAG | 0.992 | 456 k |
| KAG | 0.958 | 304 k |

- Nessun errore grave.
- Strumento esatto 12/12.
- Le architetture non sono separabili (effetto tetto).
- RAG è il default di T2 per costo; vedi la decisione T2-D8 in `docs/T2_DECISIONS.md`.
- I punteggi dei valutatori (`runs/2026-12-07/SCORES_batch_*.json`) vanno controllati dall'autrice.
