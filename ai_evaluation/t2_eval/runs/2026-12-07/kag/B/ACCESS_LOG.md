# Access log

## File letti (nella cartella di lavoro)
- INSTRUCTIONS.md, QUESTIONS.md, T2_TOOL_SPEC.md
- INITIAL_KAG.md (sezioni D14–D25; letto per intero salvo la sezione D18-D19 scorsa parzialmente e la sezione D22 filtrata con grep)
- Gli script kag_query.py e t2_tool.py sono stati solo eseguiti, non aperti.

## Interrogazioni al grafo (kag_query.py) — 9 in tutto
1. D14: "Cousot proposition no-arbitrage constraints reduced Table 1 CRW2020" → CRW2020 p. 7–9 (Prop. di Cousot, Tabella 1, Prop. reducedConstraint, arbitrage repair)
2. D14: "NDCO non-decreasing convex order risk-neutral measures Kellerer martingale" → CRW2020 p. 6–8; GJ2014 p. 1–2
3. D15/D16: "Mingone smiles in delta definition of delta call N(d1) d1 d2 log-forward moneyness k eqDefDelta notations" → M2023 p. 1–2, p. 18
4. D17: "characterization Sigma delta to k function l(delta) strictly increasing surjective smile in delta to smile in strike proposition" → M2023 p. 5–6, 8, 10–11
5. D22: "17 delta points grid spacing equally spaced 0.015 0.985 delta grid anchor points" → MM2023 p. 5, 26; M2023 p. 1 (output filtrato con grep)
6. D22: "delta grid spacing of the 17 delta anchor points Martini Mingone" → nessuna informazione sulla spaziatura (output filtrato con grep)
7. D20 (usato anche per D21): "Gatheral Jacquier calendar spread arbitrage free if and only if total variance non-decreasing in t ..." → GJ2014 p. 3; M2022 p. 1
8. D23 (usato anche per D21): "extrapolation before the first maturity eSSVI theta zero ..." → GJ2014 p. 22–23; M2022 p. 16–17
9. D24: "Fukasawa necessary conditions no butterfly arbitrage d1 d2 decreasing Mingone smiles in delta" → M2023 p. 1, 4, 19

(In totale 9 chiamate; nessuna domanda ha superato 6 interrogazioni: D14 2, D15/D16 1, D17 1, D20 1, D22 2, D23 1, D24 1. D18, D19, D21 e D25 si basano su INITIAL_KAG.md e sui risultati delle interrogazioni elencate.)

## Chiamate allo strumento T2
- D18: `t2_tool.py coordinates '{"strike": 6600, "forward": 6400, "sigma": 0.1245827980015196, "maturity": 0.0821917808219178}'` → execution_id a7de64782f8d2d54 (output riportato verbatim in ANSWERS.md)

## Difficoltà
- I numeri stampati di equazioni, lemmi e proposizioni spesso non sono visibili: i passaggi riportano solo le etichette LaTeX (es. `prop:cousot`, `eqDefDelta`, `lem:noCalendarArb`). Ho citato le etichette.
- Le intestazioni di sezione dei passaggi M2023/MM2023 a volte indicano la sezione precedente (es. "Introduction" per testo che sta in "Notations and preliminaries"); ho indicato la sezione in base al contenuto del passaggio.
- D22: nessun passaggio indica la spaziatura dei 17 punti di delta; l'ho dichiarato come non presente nelle fonti.
- D21 e D23: il collegamento tra le fonti è una mia deduzione; le fonti non lo affermano esplicitamente.
- Alcuni output del grafo erano lunghi; li ho troncati (cut/head/grep) per la lettura.
