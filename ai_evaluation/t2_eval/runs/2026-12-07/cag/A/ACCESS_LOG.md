# Access log

## File consultati (solo nella cartella di lavoro)
- `INSTRUCTIONS.md`, `QUESTIONS.md`, `T2_TOOL_SPEC.md`, `t2_tool.py` (letti integralmente con `cat`).
- `CAG_CONTEXT.md` (6575 righe), letto a blocchi sequenziali con lo strumento di lettura file:
  - righe 1-40 (intestazione, inizio M2023);
  - righe 40-1339 (M2023 completo, inizio MM2023);
  - righe 1340-2639 (MM2023, pp. 1-18);
  - righe 2640-3439 (MM2023, pp. 19-32);
  - righe 3440-4189 (fine MM2023, M2022 pp. 1-10);
  - righe 4190-4889 (M2022 pp. 10-17 completo, GJ2014 pp. 1-11);
  - righe 4890-5489 (GJ2014 pp. 11-21);
  - righe 5490-5909 (fine GJ2014, CRW2020 pp. 1-8 fino alla tabella dei vincoli ridotti).
  - Righe 5910-6575 (resto di CRW2020: metodo di riparazione LP, esperimenti numerici) **non lette**: non servivano per D10, che è coperta da CRW2020 pp. 6-8.
- Nessuna ricerca testuale (grep o simili) nel contesto; nessun file aperto fuori dalla cartella.

## Chiamate allo strumento T2
1. `parity_forward` (D03): strikes [6350..6475], call/put bid/ask come da domanda, discount 0.997529, method `interval_trimmed` → F = 6412.373236768054, interval [6411.1511043789205, 6413.595369157188], feasible true, share_pairs_consistent 1.0, trimmed_per_side 0, dispersion_mad 0.022154744373438007.
2. `strike_from_delta` (D11): delta 0.25, sigma 0.15, maturity 0.1643835616438356, forward 6400 → k = 0.04286932926842735, strike = 6680.329546459674.
(Entrambe registrate automaticamente in `tool_calls.jsonl`.)

## Difficoltà
- Il contesto riporta le etichette LaTeX (es. `thm:Butterfly`, `lem:NoButterflyArb`, `eq:gBut`) ma non i numeri stampati di teoremi, lemmi ed equazioni. Il "Teorema 4.2" di GJ2014 è preso dalla citazione in M2022 (p. 2 e p. 3); il numero del lemma butterfly di GJ2014 (verosimilmente 2.2) è segnato come deduzione.
- Alcuni blocchi hanno intestazioni di sezione ereditate o imprecise (es. in M2023 molte sezioni hanno l'etichetta "Assumptions" o "Symmetric transformation"); per la sezione mi sono basato sui titoli `\section`/`\subsection` presenti nel testo.
- Due letture sono state rifiutate perché il blocco era troppo grande; le ho ripetute con intervalli più piccoli.
- Nella prima chiamata ho eseguito insieme le due operazioni T2 (D03 e D11), prima di finire di leggere il contesto; questo non cambia l'output.
