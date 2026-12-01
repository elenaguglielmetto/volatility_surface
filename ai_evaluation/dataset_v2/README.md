# Dataset di valutazione v2 (T1)

*2026-11-16 · **v2.1** · 30 domande per il confronto tra architetture (source pack, RAG, KAG). Il confronto è stato eseguito il 2026-11-17: `../arch_eval_v1/RESULTS.md`. Le etichette di stato (`DRAFT`, `pending human review`) nei file generati sono quelle registrate alla generazione e restano invariate per conservare le impronte del dataset.*

## Accesso: che cosa può vedere chi

| File | Valutatori | Agenti valutati |
|---|---|---|
| `build_dataset_v2.py` (fonte unica), `dataset_v2.json`, `REFERENCE_ANSWERS_v2.md`, `check_dataset_v2.py`, `CHECK_REPORT_v2.md`, `HUMAN_REVIEW_SHEET_v2.md` (scheda di revisione delle 7 domande segnalate), `CHANGELOG_v2.md` | sì | **no** |
| `agent_package/QUESTIONS_v2.md` (solo domande, ID neutri D01–D30 in ordine mescolato), `agent_package/T1_TOOL_SPEC.md` | sì | **sì** |

Durante un run si copia **solo** `agent_package/` e le fonti consentite (PDF e `.tex` di LF2026 v3 e CHS2024 v2, con le impronte del progetto) in una cartella isolata. Gli ID interni (`V2-XP01`…) rivelano categoria e difficoltà, quindi non vanno consegnati. Il resto del progetto (schede, note, log, `t1_core/`) è vietato all'agente, salvo la condizione "paper + schede" del piano (`../ARCHITECTURE_COMPARISON_PLAN.md` §3).

## Versioni e stato di verifica

- La versione corrente è **v2.1**. Le modifiche e le motivazioni sono in `CHANGELOG_v2.md`.
- Ogni criterio di rubrica ha una **base**:
  - `source`: verificabile sulle ancore;
  - `deduction`: deduzione dell'AI, non ancorata a una frase delle fonti;
  - `interpretation`: in attesa di decisione umana;
  - `tool`: output dello strumento.
- Le interpretazioni pendenti stanno in `reference.provisional`; le risposte alternative da non penalizzare in `alternatives_accepted`.
- Il campo `pilot` indica l'idoneità a un pilota **provvisorio**:
  - **escluse** le domande con punti interpretativi;
  - **incluse con cautela** quelle con più di metà dei punti su deduzioni;
  - **incluse** le altre.

## Composizione

| Categoria | Codice | N. |
|---|---|---|
| Ragionamento tra paper e dipendenze matematiche | XP | 6 |
| Ipotesi, condizioni dei teoremi, limiti | AS | 6 |
| Attribuzione e citazioni | CI | 5 |
| Ambiguità, incoerenze, informazioni mancanti | AM | 5 |
| Astensione | AB | 3 |
| Uso controllato dello strumento T1 | TL | 5 |

Ogni domanda ha:
- difficoltà;
- fonti con pagina, righe LaTeX e ancora testuale;
- risposta di riferimento divisa in **supportato dalla fonte**, **deduzione** e **scelta di implementazione**;
- rubrica a punti con gli errori gravi;
- per TL, le chiamate attese con gli output attesi.

## Rigenerare e controllare

```bash
python ai_evaluation/dataset_v2/build_dataset_v2.py
```

```bash
python ai_evaluation/dataset_v2/check_dataset_v2.py
```

Il secondo comando scrive `CHECK_REPORT_v2.md`.

## Prima di qualsiasi run

1. La studentessa rivede le risposte di riferimento sul PDF, partendo dalle domande segnalate in `CHECK_REPORT_v2.md`.
2. Le risposte vengono **congelate**: si registra l'impronta di `dataset_v2.json`.
3. Nessuna domanda riusa alla lettera le 15 del run 1 (controllo automatico di somiglianza nel report).
