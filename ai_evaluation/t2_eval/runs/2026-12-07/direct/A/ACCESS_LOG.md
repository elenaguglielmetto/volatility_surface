# Access log

## File letti nella cartella di lavoro
- INSTRUCTIONS.md, QUESTIONS.md, T2_TOOL_SPEC.md, t2_tool.py (solo il file nella cartella; non ho aperto i moduli interni che importa).
- Elenco di `sources/`.

## Sorgenti LaTeX (lettura con grep/sed)
- GJ2014_svi_revised_130316A.tex: struttura delle sezioni, Sez. 2.2 (Def. 2.3, eq. 2.1, Lemma 2.2), Sez. 4 (Def. 4.1/eq. 4.1, Teorema 4.2, Lemma 4.2, Corollario 4.1).
- M2022_combined.tex: Sez. 2.1 (calendar spread), Sez. 5 (interpolazione ed estrapolazione).
- MM2023_combined.tex: Sez. 3.1.1 (anchor points), Sez. 6.3 (dati, forward/sconto, griglia, interpolazione), Sez. 6.4 (neural-SDE).
- M2023_combined.tex: Introduzione, Sez. 6.2 (Teorema 6.4), Conclusione.
- CRW2020_main.tex: Sez. 2.1–2.3 (assunzioni, quantità normalizzate, call a strike zero).

## PDF (testo estratto per pagina per ricavare i numeri di pagina e di equazione)
- GJ2014: pp. 4, 5, 11, 14, 15, 16 (più scansione delle intestazioni di tutte le pagine).
- M2022: ricerca di intestazioni e frasi chiave su tutte le pagine; lette pp. 3, 16, 17, 18 (bibliografia).
- MM2023: ricerca su tutte le pagine; rilevanti pp. 5, 26, 28, 35 (bibliografia).
- M2023: ricerca su tutte le pagine; lette pp. 1, 2, 13, 19.
- CRW2020: ricerca su tutte le pagine; lette pp. 6, 7.

## Chiamate allo strumento T2
1. `parity_forward` con i dati di D03, method `interval_trimmed`, discount 0.997529 → F 6412.373236768054, intervallo [6411.1511043789205, 6413.595369157188], feasible true.
2. `strike_from_delta` con delta 0.25, sigma 0.15, maturity 0.1643835616438356, forward 6400 → k 0.04286932926842735, strike 6680.329546459674.

## Difficoltà
- Nell'ambiente non erano disponibili pdftotext, PyMuPDF né pypdf; ho estratto il testo dei PDF con PDFKit di macOS (via osascript/JXA) senza creare file. L'estrazione delle formule è disordinata, quindi le formule sono state lette dai sorgenti LaTeX e le pagine/numeri di equazione verificati sul PDF.
- Il metodo `interval_trimmed` dello strumento non è descritto nelle fonti.
- In CRW2020 (p. 7) la call a strike zero è scritta C^i_0 = F_i mentre c^i_0 = 1 implicherebbe D_iF_i; segnalato in D10 senza correggere la fonte.
