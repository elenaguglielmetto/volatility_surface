# Access log

## File letti nella cartella di lavoro
- INSTRUCTIONS.md, QUESTIONS.md, T2_TOOL_SPEC.md (lettura completa)
- CAG_CONTEXT.md (6575 righe), letto per blocchi:
  - righe 1–40 (intestazione e primi blocchi M2023)
  - righe 38–637: M2023 p. 1–10 (Introduzione, Sez. 2–5, inizio Sez. 6)
  - righe 1305–1904: MM2023 p. 1–8 (Introduzione, survey IM, FHS, neural-SDE)
  - righe 2929–3568: MM2023 p. 24–33 (Numerical experiments, conclusioni, appendici)
  - righe 3566–3865: M2022 p. 1–5 (Introduzione, condizioni di non arbitraggio, condizioni finali)
  - righe 4274–4423: M2022 p. 16–17 (Interpolazione ed estrapolazione)
  - righe 4424–4623: GJ2014 p. 1–5 (Introduzione, Sez. 2 arbitraggio statico, calendario, butterfly)
  - righe 5501–5575: GJ2014 p. 21–23 (Interpolazione ed estrapolazione delle slice)
  - righe 5714–5973: CRW2020 p. 1–10 (Introduzione, Sez. 2 vincoli di arbitraggio, Proposizione di Cousot, Tabella 1, inizio Sez. 3)

## Comandi di ricognizione su CAG_CONTEXT.md
- `head` e `wc -l` per conoscere la struttura del file.
- `grep -n "^=== \["` sulle intestazioni dei blocchi, per costruire un indice fonte/pagina/sezione e decidere quali intervalli di righe leggere. Il primo tentativo ha prodotto un output troppo lungo, salvato automaticamente dal sistema in un file fuori dalla cartella di lavoro. Quel file non è stato aperto. L'indice è stato poi rigenerato in forma compatta.
- Un `grep -n` mirato (pattern "0.015", "17", "equally/equidist/spaced", "Cousot") per verificare se il contesto contenesse altrove la spaziatura della griglia delta di MM2023 (D22) e altre menzioni di Cousot. Esito: la spaziatura non compare da nessuna parte.

## Chiamate allo strumento T2
- `python t2_tool.py coordinates '{"strike": 6600, "forward": 6400, "sigma": 0.1245827980015196, "maturity": 0.0821917808219178}'` (solo per D18). execution_id a7de64782f8d2d54. L'output è riportato senza modifiche in ANSWERS.md.

## Difficoltà
- Le intestazioni dei blocchi di M2023 riportano "Assumptions" anche per le Sez. 3–5 (artefatto di parsing). La numerazione delle sezioni è stata ricostruita dai comandi `\section` nel testo.
- Il testo sorgente riporta solo le etichette LaTeX di equazioni, lemmi e proposizioni (per esempio `PropEqualSets`, `prop:cousot`), non i numeri stampati. Dove indico un numero lo segnalo come "presumibilmente".
- D22: la spaziatura dei 17 punti delta non è indicata nella fonte.
- Le parti di MM2023 alle righe 1905–2928 (formula model-free e dettagli del neural-SDE) e la maggior parte di GJ2014 (SVI/SSVI) e di CRW2020 (sezioni empiriche e appendici) non sono state lette per intero, perché non pertinenti alle domande D14–D25.
