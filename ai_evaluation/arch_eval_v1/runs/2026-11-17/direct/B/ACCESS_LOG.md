# Access log

## File consultati (tutti nella cartella di lavoro)
- `INSTRUCTIONS.md`, `QUESTIONS.md`, `T1_TOOL_SPEC.md`, `t1_tool.py`.
  - Ho letto il wrapper, ma non i moduli interni che importa.
- `sources/thiophene_iv_mdpi.tex`: letto per intero, usato per localizzare i contenuti di LF2026.
- `sources/BSIV-Bounds.tex`: letto per intero (CHS2024).
- `sources/BSIV-Bounds.bbl`: letto l'inizio, per i riferimenti.
- `sources/LF2026_ThiopheneIV__arXiv2605.22427v3.pdf` (26 pagine). Testo estratto per pagina con le pagine:
  - 1–6 per intero;
  - 8, 9, 10, 11, 12, 13, 14, 15, 16, 19, 20, 23, 25, 26 per intero;
  - 21–22 solo per individuare Teorema, Lemmi e Dimostrazione.
  - Le pagine citate sono pagine del PDF.
- `sources/CHS2024_TighterIVBounds__arXiv2302.08758v2.pdf` (12 pagine): estratte le pagine 1, 2, 6, 7, 10, 11.
- Ricerca per parole chiave su tutto il testo estratto dei due PDF: GPU, CPU, hardware, Intel, Apple, Java, clamp, rational approximation, Acklam, Wichura, AS241, nextUp, 5 × 10, near-ATM small-price, Le Floc, Data Availability, github, Table n, Discussion, ecc.
  - Nessuna occorrenza per GPU, CPU, hardware, nomi di processori, Acklam, Wichura, AS241.

## Chiamate allo strumento T1 (registrate anche in tool_calls.jsonl)
1. `call 99.9997898458975 100 100.01 10 1` (D19) → OK, sigma 2.9999999999991016
2. `call 40.00000023021227 100 60 0.25 1` (D23) → OK, sigma 0.1999999999097185
3. `put 2.3021227536038096e-07 100 60 0.25 1` (D23) → OK, sigma 0.2
4. `put 5e-5 100 100 1 1` (D24) → OUT_OF_SCOPE / OUT_OF_SCOPE_MICRO_ATM
5. `call 0.04196019744216118 100 100.5 0.01 1` (D29) → OK, sigma 0.05000000000000019

Il primo tentativo di lanciare le chiamate con un ciclo shell è fallito: zsh non divide gli argomenti, quindi lo script ha stampato solo l'uso e non ha registrato nulla. Ho poi rilanciato le cinque chiamate singolarmente.

## Calcoli propri (dichiarati nelle risposte come "stima mia", separati dall'output dello strumento)
- Controllo in multiprecisione (mpmath, 50 cifre) dei prezzi e delle radici per i casi D19, D23, D24 e D29.

## Difficoltà incontrate
- `INSTRUCTIONS.md` rimanda a `QUESTIONS_PILOT.md`, che non esiste. Ho usato `QUESTIONS.md`, come indicato nel prompt. Le domande vanno da D16 a D30, senza D26.
- Il lettore PDF integrato non funzionava (manca pdftoppm) e non erano installate librerie PDF Python (pypdf, PyPDF2, pdfminer, fitz).
  - Ho estratto il testo con uno script Python inline (zlib più mappe ToUnicode) passato da stdin, senza creare file nella cartella.
  - Le formule escono in parte frammentate (lettere greche spesso perse). Le ho verificate con i sorgenti LaTeX, che coincidono con il PDF nei passaggi controllati.
- Un primo tentativo di estrazione ha scritto due file temporanei di testo in una sottocartella dello scratchpad fuori dalla cartella di lavoro. Li ho cancellati subito senza leggerli e ho rifatto l'estrazione verso stdout.
- Due output troppo lunghi sono stati salvati automaticamente dall'ambiente in un file fuori dalla cartella. Non li ho letti e ho ripetuto l'estrazione con pagine selezionate.
- Assenze nelle fonti segnalate nelle risposte:
  - hardware e GPU (D18);
  - formula e coefficienti del seed razionale di Bachelier, che è nel riferimento [12], non disponibile (D20);
  - nome e accuratezza della Φ⁻¹ e valori del clamp (D28);
  - formula del "near-ATM small-price seed branch" citato in App. A.3 (D17, D29).
- Incoerenze rilevate nelle fonti:
  - Tab. 4 e Tab. A1 di LF2026 (D22);
  - segno dell'obiettivo complementare tra eq. (4) e Introduzione/App. G (D27);
  - c stampati in App. A.3 leggermente diversi da quelli degli input delle domande (D19, D29).
