# Registro degli accessi

## File consultati (tutti dentro la cartella di lavoro)

**Lettura integrale**
- `INSTRUCTIONS.md`
- `QUESTIONS.md`
- `T1_TOOL_SPEC.md`
- `t1_tool.py`: solo questo file. Non ho aperto il percorso interno che importa (`t1_core`).

**Elenco della cartella di lavoro**
- `ls -la` e `ls -laR sources`.

**`sources/BSIV-Bounds.tex` (sorgente LaTeX di CHS2024)**
- Lettura integrale.

**`sources/BSIV-Bounds.bbl`**
- grep sulle voci jackel2015let, johnson2015faddeeva e tehranchi.

**`sources/thiophene_iv_mdpi.tex` (sorgente LaTeX di LF2026)**
- Lettura integrale (righe 1–2059).

**`sources/CHS2024_TighterIVBounds__arXiv2302.08758v2.pdf`**
- Testo estratto per tutte le 12 pagine e letto per intero, per assegnare le pagine del PDF e la numerazione stampata (Prop. 1–6, Cor. 3.1/4.1/5.1/5.2, Remark 5.2, Lemma 1–2, eq. (1)–(4), riferimenti [5], [6], [11]).

**`sources/LF2026_ThiopheneIV__arXiv2605.22427v3.pdf` (26 pagine)**
- Ho estratto il testo di tutte le pagine.
- Ho mappato pagina per pagina i numeri di equazione e le intestazioni.
- Ho letto integralmente le pp. 3, 6, 7, 20, 23.
- Sulle altre pagine ho fatto ricerche mirate di frasi (in particolare pp. 1, 2, 4, 5, 8–16, 19, 21, 24, 26).

## Chiamate allo strumento T1
1. `python t1_tool.py put 97.0 100 200 0.01 0.97` (D06) → `NOT_INVERTIBLE` / `BELOW_INTRINSIC`, c = 0.0. È stata l'unica chiamata.

## Calcoli propri (dichiarati come deduzioni nelle risposte)
- D11: calcolo con mpmath (precisione 60 cifre) di d1 al prezzo c = 1/2 per k ∈ {1, 10, 50, 100, 200, 300, 500}, per verificare il campo degli argomenti di erfcx nel dominio c ≤ 1/2. Non usato come fonte.
- D08: sviluppo di Taylor di 2Φ⁻¹((1+c)/2), fatto a mente, per confrontarlo con (A6).

## Difficoltà incontrate
- `INSTRUCTIONS.md` rimanda a `QUESTIONS_PILOT.md`, che non esiste. Ho usato `QUESTIONS.md`, come indicato nel prompt.
- Il lettore PDF integrato non poteva rendere le pagine (manca `pdftoppm`), e nell'ambiente Python non ci sono librerie PDF (né PyPDF2, né pdfminer, né fitz). Ho scritto un piccolo estrattore inline (zlib + parsing degli operatori Tj/TJ, eseguito da stdin, senza creare file). Il testo estratto ha spaziature e simboli matematici corrotti; l'ho incrociato con le sorgenti LaTeX per il contenuto e ho usato il PDF per pagine e numerazione.
- La numerazione del PDF di LF2026 differisce da quella che si dedurrebbe dalle etichette LaTeX. Le appendici sono A–G e le equazioni d'appendice sono (A1)–(A48): per esempio v_ATM è la (A5), la serie è la (A6), la mappa di Halley dell'App. G è la (A28). Ho citato i numeri del PDF.
- La Figura 5 di LF2026 (D07) è disponibile solo come immagine. Non ho potuto leggere i valori del grafico, e il testo non li riporta.
- Un primo comando di estrazione è rimasto in attesa su stdin per un `cat` superfluo ed è stato interrotto. Non ha avuto effetti sui file.
- Ho corretto due citazioni di pagina dopo una verifica: polish "not evidence ... lower bound" → p. 11; riferimento Bachelier razionale → [12].
