# Access log

## File letti (solo nella cartella di lavoro)
- INSTRUCTIONS.md, QUESTIONS.md, T2_TOOL_SPEC.md
- INITIAL_RETRIEVAL.md (sezioni D14–D25, letto per intero)

## Ricerche `rag_search.py`
1. "Table 1 reduced constraints localise Cousot redundancies" --k 6 (D14) -> CRW2020 p. 8, p. 17
2. "C2 vertical spread C3 vertical butterfly C4 calendar spread C5 calendar vertical spread reduced constraints" --k 5 (D14) -> CRW2020 p. 8, pp. 26-27, 29
3. "extrapolation before the first maturity eSSVI theta zero" --k 6 (D23) -> M2022 pp. 16-17, GJ2014 p. 23
4. "Fukasawa necessary conditions no arbitrage d1 d2 decreasing" --k 6 (D24) -> M2023 pp. 1, 4, 7, 12, 15, 19
5. "delta points equally spaced 0.015 0.985 grid" --k 5 (D22) -> MM2023 pp. 5, 26; M2023 pp. 1, 5
6. "Durrleman condition density non-negative convexity implied volatility" --k 5 (D25) -> M2023 p. 3; GJ2014 pp. 2-4
7. "smile in strike transformed into smile in delta d1 decreasing surjective proposition Sigma k to delta" --k 6 (D17) -> M2023 pp. 7-9, 15, 19

D15, D16, D19, D20, D21: risposte basate su INITIAL_RETRIEVAL.md (più passaggi delle ricerche sopra).

## Chiamate strumento T2
- `t2_tool.py coordinates '{"strike": 6600, "forward": 6400, "sigma": 0.1245827980015196, "maturity": 0.0821917808219178}'` (D18), execution_id a7de64782f8d2d54.

## Difficoltà
- I passaggi riportano solo le label LaTeX (es. `lem:noCalendarArb`, `prop:cousot`, `PropEqualSets`) e non i numeri stampati di lemmi/proposizioni/equazioni; nelle risposte ho indicato le label.
- D22: la spaziatura dei 17 punti di delta non compare in alcun passaggio recuperato.
- D14: l'acronimo "NDCO" non è definito nei passaggi recuperati.
- INITIAL_RETRIEVAL contiene molti passaggi ripetuti e poco pertinenti (es. M2022 p. 3 per quasi tutte le domande).
