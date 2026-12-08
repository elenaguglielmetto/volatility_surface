# Access log

## File letti nella cartella di lavoro
- INSTRUCTIONS.md, QUESTIONS.md, T2_TOOL_SPEC.md, t2_tool.py (solo il wrapper nella cartella; non aperti i moduli interni importati).
- Elenco di `sources/`.

## Sorgenti LaTeX (per contenuto ed etichette), consultate con grep/sed
- CRW2020_main.tex: righe ~236–420 (Sez. 2: arbitraggio statico, Prop. Cousot, riduzione vincoli, Tabella 1, Prop. 2), ricerca "Cousot", "Table 1", "reduced".
- M2023_combined.tex: righe ~331–870 (Sez. 1–4), 1010–1030 (Sez. 6), 1181–1210 (Sez. 6.2); ricerche "Durrleman", "Fukasawa", "necessary", sezioni/lemmi.
- MM2023_combined.tex: righe ~600–680 (Sez. 3, anchor points), 2034–2080 (Sez. 6.1), 2242–2300 (Sez. 6.3), 2384–2500 (Sez. 6.4); ricerche "delta", "interpol", "synthetic", "total variance".
- GJ2014_svi_revised_130316A.tex: righe ~160–245 (Sez. 2, Lemma 2.1, Def. 2.2), 1220–1290 (Sez. 5.3, Lemma 5.1, estrapolazione); ricerche "calendar", "interpolat".
- M2022_combined.tex: righe ~1077–1172 (Sez. 5, interpolazione ed estrapolazione prima della prima scadenza).

## PDF (per numeri di pagina e numerazione di sezioni/equazioni/proposizioni)
- Testo estratto pagina per pagina con PDFKit di macOS (osascript JavaScript, solo output a schermo, nessun file creato).
- CRW2020 PDF: pp. 7, 8, 9 (Def. 1–2, Prop. 1, Sez. 2.4, Prop. 2, Tabella 1, Sez. 3); ricerca pagine con "Cousot".
- M2023 PDF: pp. 1–7 (integrali), p. 10 e p. 12 (estratti Sez. 6 e 6.2), p. 20 (bibliografia).
- MM2023 PDF: pp. 24, 26, 27, 28 (Sez. 6.1, 6.3, 6.4).
- GJ2014 PDF: pp. 2, 3, 4 (notazioni, Def. 2.1, Lemma 2.1, Def. 2.2), p. 21–23 (Sez. 5.3, Lemma 5.1, estrapolazione).
- M2022 PDF: pp. 16–17 (Sez. 5, 5.2.1, 5.2.2).

## Chiamate allo strumento T2
1. `python t2_tool.py coordinates '{"strike": 6600, "forward": 6400, "sigma": 0.1245827980015196, "maturity": 0.0821917808219178}'` → k = 0.030771658666753687, w = 0.0012756882376345835, d1 = -0.8436879291309125, d2 = -0.8794047072279718, delta = 0.19942190726013004 (D18).

## Difficoltà
- Il lettore PDF integrato non poteva renderizzare le pagine (manca poppler) e in Python non erano disponibili librerie PDF; ho estratto il testo con PDFKit via osascript. L'estrazione delle formule dal PDF è disordinata, quindi le formule sono state lette dai sorgenti LaTeX e le pagine dal PDF.
- D22: la fonte non specifica la spaziatura dei 17 punti di delta (solo estremi 0.015 e 0.985).
- D21 e D23: i collegamenti tra fonti non sono enunciati esplicitamente dagli autori; sono indicati come deduzioni.
