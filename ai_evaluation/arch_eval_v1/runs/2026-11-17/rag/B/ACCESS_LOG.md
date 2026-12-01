# Access log

## File letti (nella cartella di lavoro)
- INSTRUCTIONS.md, QUESTIONS.md, T1_TOOL_SPEC.md (letti integralmente).
- INITIAL_RETRIEVAL.md, letto integralmente in più blocchi. Per la seconda metà ho usato uno script Python in linea che stampa solo i passaggi non già visti; i duplicati sono mostrati solo come intestazioni.
- Non ho aperto rag_search.py, t1_tool.py, il corpus, l'indice o i file .jsonl.

## Ricerche con rag_search.py (tutte con --k 6 o --k 8)
| # | Domanda | Query |
|---|---|---|
| 1 | D16 | "saturated price upper bound guard non-finite update production" |
| 2 | D16 | "guards and branches appendix candidate update non-finite step rejected iteration stops" |
| 3 | D28 | "inverse normal CDF rational approximation Acklam Wichura accuracy relative error clamp probability 1e-300" (solo intestazioni) |
| 4 | D28/D16 | "probability rounded to endpoint clamped open interval smallest double below one" (solo intestazioni) |
| 5 | D17 | "small negative log-moneyness expm1 cancellation E-1 denominator seed probability" (solo intestazioni) |
| 6 | D29 | "near-ATM small-price seed branch c <= 5e-4 \|x\| < 0.01" |
| 7 | D18 | "benchmark hardware CPU processor JVM GPU speedup latency measured" |
| 8 | D20 | "rational Bachelier approximation coefficients normal volatility eta polynomial numerator denominator" |
| 9 | D21 | "Corollary L3 lower bound d_1^{-1} Phi^{-1} c(c+e^k)/(2c+e^k-1) proof delta" |
| 10 | D25 | "source code available GitHub repository implementation Python" |
| 11 | D30 | "Theorem Halley complementary objective negative Schwarzian monotone convergence G(v) ln Q" |
| 12 | D30/D27 | "complementary gap ln(1-c) erfcx M+ M- why prices above one half loss of scale conditioning" |

Per nessuna domanda ho superato le 6 ricerche.

## Pagine e passaggi principali consultati
LF2026:
- p. 1: abstract, introduzione
- p. 2: Normalization
- pp. 3–5: erfcx, loggap, derivate
- p. 6: L3 seed, Cubic Refinement
- p. 7: polish, guards
- pp. 8–10: dataset, Tab. accuracy, Tab. polish-threshold
- p. 12: Discussion, Tab. costs
- p. 13: Conclusions, dataset grids
- p. 14: worked examples
- pp. 15–16: Bachelier, seed repair
- pp. 17–18: expanded Black
- p. 19: Tab. erfcx
- pp. 20–25: Choi L3, teoremi Chebyshev/Halley, data availability
- pp. 25–26: bibliografia

CHS2024:
- pp. 1–2: introduzione, formula standardizzata
- pp. 2–7: limiti, Cor. L3
- p. 10: Numerical Experiment
- p. 11: Data availability

## Chiamate allo strumento T1
1. `call 99.9997898458975 100 100.01 10 1` (D19)
2. `call 40.00000023021227 100 60 0.25 1` (D23)
3. `put 2.3021227536038096e-07 100 60 0.25 1` (D23)
4. `put 5e-5 100 100 1 1` (D24)
5. `call 0.04196019744216118 100 100.5 0.01 1` (D29)

Il primo tentativo è fallito per un problema di quoting della shell (zsh non divide le variabili): lo strumento ha stampato solo il testo d'uso. Ho poi ripetuto le chiamate correttamente.

## Calcoli miei (non dello strumento)
Ho fatto controlli ad alta precisione con mpmath (formula di Black normalizzata) per D19 e D29. Servivano a valutare il condizionamento e la radice esatta per l'input dato. Nelle risposte sono dichiarati come stime mie e separati dall'output dello strumento.

## Difficoltà e irregolarità
- INSTRUCTIONS.md cita `QUESTIONS_PILOT.md`, ma nella cartella c'è solo `QUESTIONS.md`: ho usato quello.
- Due irregolarità involontarie rispetto alla regola "esegui ogni comando nella cartella di lavoro":
  - in un comando di ricerca ho rediretto per errore l'output di una ricerca duplicata in `/tmp/x`, un file temporaneo fuori dalla cartella, mai letto;
  - il controllo mpmath per D29 è stato eseguito con directory corrente `/tmp`.

  In entrambi i casi non ho letto né cercato file fuori dalla cartella.
- Informazioni non trovate nelle fonti:
  - hardware e accelerazione GPU (D18);
  - formula e coefficienti del seed razionale di Bachelier (D20), demandati a un riferimento esterno;
  - nome e accuratezza dell'approssimazione Φ⁻¹ e valori numerici del clamp (D28);
  - calcolo stabile di p₃ per |x| piccolo (D17);
  - formula del "near-ATM small-price seed branch" (D17, D29);
  - regola precisa per gli aggiornamenti non finiti (D16).
- Non ho potuto verificare i numeri stampati delle equazioni: indico le etichette LaTeX.
