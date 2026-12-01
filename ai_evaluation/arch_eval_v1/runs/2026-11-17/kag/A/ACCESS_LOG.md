# Access log

## File letti (solo nella cartella di lavoro)
- `INSTRUCTIONS.md` (nota: menziona `QUESTIONS_PILOT.md`, che non esiste; ho usato `QUESTIONS.md`, come indicato nella richiesta)
- `QUESTIONS.md`
- `T1_TOOL_SPEC.md`
- `INITIAL_KAG.md` (letto per intero; contiene il primo risultato per ogni domanda D01–D14)
- `ls -la` della cartella di lavoro (per vedere i file disponibili)
- Non ho aperto `kag_query.py`, `t1_tool.py` né file del grafo o del corpus.

## Interrogazioni del grafo (`kag_query.py`), per domanda
Conto come prima interrogazione il risultato iniziale in `INITIAL_KAG.md`.

- **D01**: iniziale + 1 ("lefloc2024monotonicity reference bibliography ... monotonicity diagnostic caption"). La voce bibliografica completa non è stata trovata.
- **D02**: iniziale + 1 ("Lemma 1 price-to-delta ratio monotone in k and sigma, Tehranchi bounds redundancy L2 U2"), usata anche per D13.
- **D03**: solo iniziale.
- **D04**: solo iniziale.
- **D05**: iniziale + 6 chiamate. **Ho superato il limite di 6 interrogazioni per domanda (7 in totale).** Le chiamate:
  1. "Corners near-ATM S=100 K=100.5 T=0.01 sigma=0.05 seed App. A.3"
  2. "benchmark construction Corners dataset grid near-ATM short expiry low volatility" (un errore di pipe ha stampato l'output due volte; la chiamata è una sola)
  3. "Corners dataset: spot 100, strike 100.5, ... which seed does ThiopheneIV use"
  4. "Corners A.3 near-ATM seed"
  5. "adversarial corners benchmark appendix: microscopic Bachelier branch ..." (ha restituito P0045, App. A.3, p. 14)
  6. ripetizione identica della 5, solo per stampare il testo di P0045 che il mio filtro aveva nascosto
- **D06**: solo iniziale + 1 chiamata allo strumento T1 (vedi sotto).
- **D07**: iniziale + 3 ("figure convergence at fixed log-moneyness ...", "numerical illustration of monotone convergence ...", "fig-convergence fixed x relative error ..."). La figura non è stata trovata.
- **D08**: solo iniziale; ho usato anche passaggi già ottenuti per D05/D13 (P0048, P0052, P0059, P0090).
- **D09**: iniziale + 3 ("Choi Huh Su cite Jaeckel 2015 ...", "CHS2024 root-finding section: objective log c, as suggested by Jäckel ...", "CHS2024 introduction literature review ... jaeckel citep"). Il passaggio di CHS2024 che cita Jäckel non è stato trovato.
- **D10**: iniziale + 2 ("Halley map complementary objective equation number eq. (A28) ...", "We next show that the Schwarzian ..."). P0070 (dimostrazione del Theorem A2, p. 24) è stato restituito dalla prima query di D09.
- **D11**: solo iniziale.
- **D12**: iniziale + 4 ("Table accuracy max error ulp ... Market ...", "Section 5 results: input prices are multiprecision ...", "Let's Be Rational accuracy max error ulp Market column ...", e una ripetizione identica di quest'ultima per stampare P0033). La tabella principale `tab:accuracy` non è stata trovata.
- **D13**: iniziale + 1 ("inverse normal CDF rational approximation error may push L3 seed above root ...").
- **D14**: solo iniziale.

## Chiamate allo strumento T1
- D06: `python t1_tool.py put 97.0 100 200 0.01 0.97` → outcome `NOT_INVERTIBLE`, status `BELOW_INTRINSIC` (output riportato per intero in ANSWERS.md).

## Passaggi delle fonti usati (ID del grafo)
P0000, P0002, P0006, P0007, P0008, P0009, P0010, P0011, P0012, P0014, P0016, P0017, P0018, P0019, P0020, P0021, P0033, P0036, P0038, P0045, P0048, P0049, P0052, P0053, P0054, P0055, P0057, P0058, P0059, P0060, P0062, P0066, P0067, P0068, P0069, P0070, P0072, P0079, P0081, P0087, P0090, P0095, P0096.

## Difficoltà incontrate
1. **Informazioni assenti nelle fonti consultate**:
   - la figura di convergenza a log-moneyness fissata (D07);
   - la tabella principale di accuratezza `tab:accuracy` (D12; ho trovato solo la tabella dell'App. D);
   - il passaggio in cui CHS2024 citano Jäckel (D09);
   - la voce bibliografica completa di `lefloc2024monotonicity` (D01).
2. **Pagine discordanti** tra il passaggio verbatim e i metadati dei nodi: CHS2024 Proposition 1 (p. 2 vs p. 3) e Proposition 6 (p. 10 vs p. 9). Le ho segnalate entrambe nelle risposte.
3. **Numeri di equazione**: per la mappa di Halley dell'App. G (D10) le fonti danno solo l'intervallo (A25)–(A29). L'attribuzione (A28) è una mia ricostruzione per conteggio, dichiarata come tale.
4. **Etichette CHS2024**: i metadati usano "Corollary 5.2", "Remark 5.2", "Remark 5.4" per il corollario L₃ e le osservazioni che seguono. Ho riportato le etichette così come date.
5. **Limite di interrogazioni superato per D05** (7 invece di 6), per una ripetizione necessaria a visualizzare un passaggio già restituito.
6. Il file di istruzioni nomina `QUESTIONS_PILOT.md`; il file presente è `QUESTIONS.md`.
7. Un commento LaTeX non stampato (su SciPy erfcx, in P0011) **non** è stato usato come affermazione della fonte (D14).
