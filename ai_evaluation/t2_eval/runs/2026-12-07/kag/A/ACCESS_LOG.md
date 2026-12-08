# Access log

## File letti (solo nella cartella di lavoro)
- INSTRUCTIONS.md, QUESTIONS.md, T2_TOOL_SPEC.md
- INITIAL_KAG.md (letto per intero, sezioni D01–D13)
- kag_query.py (solo per vedere la sintassi d'uso; non ho aperto i percorsi interni che importa)

## Interrogazioni al grafo (kag_query.py) (output salvato temporaneamente in file q*.txt nella cartella, poi rimossi)
1. D01: "Gatheral Jacquier SSVI theorem sufficient conditions free of butterfly arbitrage theta phi(theta) (1+|rho|)" -> GJ2014 p. 13–14 (Teorema 4.2, T2P0235–0237)
2. D06: "Gatheral Jacquier slice free of butterfly arbitrage function g(k) density non-negative lemma" -> GJ2014 p. 4 (T2P0215–0216)
3. D05: "eSSVI interpolation between two calibrated maturities linear interpolation parameters theta psi rho" -> M2022 p. 16 (T2P0199–0201), p. 5, p. 17
4. D10: "Cohen Reisinger Wang normalised call price forward discount factor normalized strike" -> CRW2020 p. 5–6 (T2P0282–0283), MM2023 p. 8
5. D08: "theorem parametrization smiles in delta weak no arbitrage real number three positive functions" -> M2023 p. 2, p. 13 (Teorema theoParamT1), p. 19
6. D10: "shape constraints normalised call function non-increasing convex bounded calendar Cohen Reisinger Wang" -> CRW2020 p. 6–7 (T2P0284–0287)

Per D02, D04, D07, D09, D12, D13 è bastato il primo risultato in INITIAL_KAG.md.

## Chiamate allo strumento T2
- D03: `parity_forward` con i dati della domanda, method "interval_trimmed", discount 0.997529 (execution_id 6412128ed5f58ff3)
- D11: `strike_from_delta` con delta 0.25, sigma 0.15, maturity 0.1643835616438356, forward 6400 (execution_id 950bb8a9cdb5460d)

## Difficoltà
- I risultati iniziali di INITIAL_KAG.md ripetevano spesso gli stessi passaggi di M2022 p. 3–4 per domande diverse (D01, D05, D06, D12, D13); per D01 e D06 mancava il testo di GJ2014 e per D05 la sezione di interpolazione: risolto con interrogazioni mirate.
- Alcuni passaggi sono troncati o vuoti (per es. T2P0174, T2P0181, T2P0211).
- Le pagine sono quelle del PDF riportate dal grafo; i numeri delle sezioni sono a volte dedotti dalle etichette LaTeX (per es. "2.1", "2.2.1" in M2022 sono una mia ricostruzione dall'ordine delle sezioni).
- Non ho trovato nelle fonti il dettaglio numerico della stima del forward con la parità (tipo di regressione) né l'elenco esplicito dei 17 punti di delta.
- Un output lungo di un comando è stato salvato dall'ambiente in un file temporaneo della sessione fuori dalla cartella; l'ho letto solo perché conteneva l'output del mio comando su INITIAL_KAG.md.
