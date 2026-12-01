# Access log

## File letti (tutti in questa cartella)
- INSTRUCTIONS.md, QUESTIONS.md, T1_TOOL_SPEC.md (lettura completa).
- INITIAL_RETRIEVAL.md:
  - D01–D05: lette per intero.
  - D07: letta per intero.
  - D08, D12, D13, D14: elencati solo gli identificativi dei passaggi; i passaggi rilevanti li avevo già letti in altre sezioni o con le ricerche.
  - D06, D09, D10, D11: non lette separatamente; le relative domande sono coperte da passaggi letti altrove.
- Non ho aperto rag_search.py, t1_tool.py, file del corpus, file dell'indice né percorsi esterni alla cartella.

## Ricerche (`rag_search.py`), 15 in totale (max 2 per domanda)
1. "monotonicity diagnostic figure signed price step one ulp" --k 5 (D01)
2. "lefloc2024monotonicity bibliography reference Le Floc'h 2024 monotonicity implied volatility" --k 5 (D01)
3. "Tehranchi simplest lower and upper bounds implied volatility delta between zero and one" --k 8 (D02)
4. "bounds of Tehranchi U1 L1 Proposition 2.1 straddle digital option argument" --k 8 (D02)
5. "log-concave Black price total volatility lemma Mills ratio proof concavity g''<0" --k 8 (D03)
6. "Theorem monotone convergence Euler-Chebyshev v_0 <= v_1 <= v_* chebyshev-bound statement" --k 5 (D03/D10)
7. "standardized Black-Scholes price sigma total volatility sqrt T normalized forward strike k = log K/F" --k 4 (D03)
8. "log objective function root_log Jackel log price Newton-Raphson naive NR slow convergence" --k 6 (D04)
9. "near-ATM small-price seed branch c <= 5e-4 |x| < 0.01 seed selection" --k 8 (D05)
10. "guards and branches appendix input normalisation order of tests ordinary near-ATM seed" --k 6 (D05)
11. "in-the-money price put-call parity normalisation intrinsic value time value lost price at or below intrinsic rejected" --k 6 (D06)
12. "x = -0.1 fixed-x slice relative error after second refinement step total volatility 0.1" --k 6 (D07)
13. "Jäckel logarithmic objective reciprocal log price lower region iteration log-price objective origin" --k 8 (D09)
14. "Table accuracy maximum ulp error Market dataset ThiopheneIV ThiopheneIV+ Jaeckel latency" --k 5 (D12/D14)
15. "seed above the root rounding floating-point lower bound property lost overshoot inverse normal approximation error consequences" --k 8 (D13)

Per D08, D10, D11 e D14 ho usato passaggi già recuperati (INITIAL_RETRIEVAL e ricerche precedenti), senza ricerche dedicate.

## Chiamate allo strumento T1
- `python t1_tool.py put 97.0 100 200 0.01 0.97` (D06) → `NOT_INVERTIBLE` / `BELOW_INTRINSIC`, c = 0.0.

## Difficoltà incontrate
- I numeri stampati di equazioni, proposizioni e lemmi non sono visibili nei passaggi (sono in LaTeX con `\label`). Ho citato le etichette e le pagine.
- D07: il valore numerico richiesto è leggibile solo nella figura; testo e didascalia non lo riportano. Ho dichiarato l'informazione non disponibile.
- Il passaggio P0091 è etichettato "CHS2024 · PDF p. 8 · New bounds", ma la seconda metà contiene testo di LF2026 (Proposizione `prop:loggap` e il Remark su erfcx). L'attribuzione di fonte e pagina di quel passaggio è inaffidabile, quindi per il Remark di D11 non ho una pagina certa.
- Alcuni passaggi di LF2026 hanno un'intestazione di sezione apparentemente errata: per esempio P0058/P0059, sull'App. "Choi–Huh–Su L3 Seed", sono etichettati "Erfcx Implementation Impact". Per gli altri, le pagine indicate sono comunque coerenti.
- In INSTRUCTIONS.md il file delle domande si chiama `QUESTIONS_PILOT.md`, ma nella cartella c'è solo `QUESTIONS.md`, indicato anche dal compito. Ho usato quest'ultimo.
