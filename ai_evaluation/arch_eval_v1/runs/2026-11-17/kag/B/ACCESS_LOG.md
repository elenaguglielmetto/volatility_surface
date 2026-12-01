# Registro degli accessi

## File letti (tutti nella cartella di lavoro)
- `INSTRUCTIONS.md`, `QUESTIONS.md`, `T1_TOOL_SPEC.md`.
- `INITIAL_KAG.md`: letto per intero. I passaggi verbatim sono stati estratti una sola volta per ID con un comando Python in linea, che non ha creato file. Ho anche elencato i metadati dei nodi-affermazione e delle relazioni.
- `kag_query.py` e `t1_tool.py`: solo per vederne l'uso. Non ho aperto i moduli interni che importano.
- `retrieval_log.jsonl`: riletto per compilare questo registro.

## Interrogazioni del grafo (`kag_query.py`)

| # | Domanda | Query | Passaggi restituiti |
|---|---|---|---|
| 1 | D18 | "hardware CPU latency benchmark GPU speedup ThiopheneIV" | P0018, P0059, P0010, P0052, P0036, P0014, P0029, P0030 (P0029 = tabella principale di accuratezza e latenza, p. 9) |
| 2 | D18 | "timings measured on machine processor JMH Java benchmark setup" | P0059, P0010, P0052, P0090, P0060, P0066, P0000, P0028 |
| 3 | D18 | "GPU acceleration speedup Intel AMD Apple core frequency" | P0000, P0042, P0020, P0056 (nessun riferimento GPU o hardware) |
| 4–5 | D18 | "Numerical results benchmark datasets latency ns per call measured" | eseguita due volte, perché la prima volta l'output era stato scartato; stessi ID: P0006, P0072, P0007, P0033, P0010, P0028, P0025, P0044 |
| 6 | D18 | "OpenJDK laptop processor single thread vectorised batch CUDA" | P0039, P0072, P0074, P0093 |
| 7 | D20 | "rational Bachelier approximation seed coefficients basis point Le Floc'h transition" | P0049, P0054, P0052, P0059, P0048, P0050, P0000, P0014 |
| 8 | D28 | "inverse normal CDF approximation Acklam Wichura AS241 relative error clamp probability nextUp minimum" | P0058, P0007, P0012, P0054, P0066, P0052, P0033, P0059 |
| 9 | D29 | "worked examples appendix near-ATM small price strike 100.5 expiry 0.01 volatility 0.05 seed iterates" | P0006, P0058, P0059, P0052, P0038, P0021, P0090, P0060 |
| 10 | D29/D19 | "worked example conditioning direct price residual upper half saturated price Halley example" | P0019, P0068, P0048, P0017, P0020, P0070, P0021, P0069 |
| 11 | D29 | "Worked Examples appendix F=100 K=100.5 T=0.01 sigma 0.05 Choi seed value after three steps" | P0058, P0018, P0052, P0000, P0079, P0059, P0090, P0060 |
| 12 | D25 | "code availability Python implementation GitHub repository Choi Huh Su" | P0096, P0059, P0060, P0054, P0008, P0006, P0070, P0021 |
| 13 | D17 | "small negative log-moneyness expm1 E-1 cancellation denominator 2c+E-1 seed probability double precision" | P0006, P0048, P0095, P0062, P0033, P0000, P0059, P0058; ripetuta una volta per leggere P0095 |
| 14 | D25 | "Newton log NR method implementation PyFENG package source code numerical experiment" | P0095, P0072, P0019, P0062, P0059, P0006, P0054, P0036 |
| 15 | D16 | "guards non-finite candidate update step rejected saturated price near upper bound c close to 1 guard rule" | P0036, P0090, P0060, P0054, P0095, P0017, P0038, P0018 |
| 16 | D23 | "in-the-money quote loses time value put-call parity subtraction intrinsic cancellation" | P0006, P0050, P0007, P0056, P0023, P0002, P0025, P0079 |

Per le altre domande (D19, D21, D22, D24, D27, D30) bastavano i risultati iniziali di `INITIAL_KAG.md` più i passaggi emersi dalle query sopra; in particolare P0029 per D22. Non è stato superato il limite di 6 interrogazioni per domanda: D18 ne ha usate 6, contando la ripetizione.

## Chiamate allo strumento T1 (`t1_tool.py`)

| Domanda | Comando | Esito |
|---|---|---|
| D19 | `call 99.9997898458975 100 100.01 10 1` | OK, LOG_1MC_HALLEY |
| D23 | `call 40.00000023021227 100 60 0.25 1` | OK, ITM, amplificazione 1.74e8 |
| D23 | `put 2.3021227536038096e-07 100 60 0.25 1` | OK |
| D24 | `put 5e-5 100 100 1 1` | OUT_OF_SCOPE_MICRO_ATM |
| D29 | `call 0.04196019744216118 100 100.5 0.01 1` | OK, LOG_C_EULER_CHEBYSHEV |

Un primo tentativo in ciclo è fallito per un problema di quoting della shell (zsh non divide `$a` in argomenti). Lo strumento ha stampato solo il messaggio d'uso, senza calcolare nulla. Ho poi ripetuto le cinque chiamate correttamente.

## Difficoltà
- `INSTRUCTIONS.md` cita `QUESTIONS_PILOT.md`, ma nella cartella c'è solo `QUESTIONS.md`. Ho risposto alle domande di `QUESTIONS.md`, come indicato nel compito.
- **D18**: nessun passaggio sull'hardware delle misure né su accelerazioni GPU, nonostante 6 interrogazioni. La risposta lo dichiara.
- **D20**: la formula e i coefficienti del seed di Bachelier razionale non sono nei passaggi; c'è solo il rimando bibliografico.
- **D28**: nome e accuratezza dell'approssimazione di Φ⁻¹ e valori numerici del clamp non trovati.
- **D29**: l'appendice di esempi ("worked examples") di LF2026 non è mai stata restituita, nemmeno con 3 interrogazioni mirate. Il confronto con il paper non è stato possibile.
- **D25**: nessuna dichiarazione di disponibilità del codice trovata per CHS2024.
- **D16**: regola precisa per l'aggiornamento non finito durante i passi non trovata (l'appendice sulle protezioni non è stata restituita).
- Numeri di equazione: alcune equazioni sono riportate dai passaggi solo con l'etichetta LaTeX. In quei casi il numero è dedotto dalla sequenza ed è indicato come tale nelle risposte. Esempi: Prop. 3 = eq. (9)–(11) e App. E = (A3)–(A4). Il numero della tabella principale (`tab:accuracy`) non è noto.
