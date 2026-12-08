# Verification Log

*Registro di ciò che è stato verificato, come, e di ciò che resta incerto. Aggiungere voci in fondo a ogni sezione, con data.*

## 1. Fonti consultate e metodo (2026-11-02)

| Fonte | Esito | Note |
|---|---|---|
| Google Scholar, profilo `H-StDasAAAAJ` (anche con `pagesize=100`) | Accessibile. **11 voci.** | Profilo: "PhD student, CMAP, CNRS, Ecole Polytechnique". Conteggi citazioni visibili solo per 5 voci. Scholar può essere incompleto o non aggiornato: per questo il controllo incrociato. |
| API arXiv (`au:Mingone`) | 6 preprint, nessun DOI/journal-ref registrato su arXiv | Versioni: 2005.03340 v2; le altre v1 |
| API Crossref (`query.author=Arianna Mingone`) | DOI di 4 articoli su rivista, 7 record SSRN, 1 tesi | Confermati volume/numero/pagine per SIAM e QF; per JCF il volume viene da Risk.net |
| Pagina Risk.net del JCF + pagina autore | Metadati e sintesi di MM2023_SSVIRefined | Testo a pagamento, **non consultato** |
| API HAL | 1 record: tesi tel-04554405v1 | PDF scaricato (301 pagine) |
| DOI tesi 10.70675/… | Reindirizza (302) a theses.fr/2023IPPAX088 | — |
| theses.hal.science (ricerca web) | **Bloccata** da protezione anti-bot | Aggirato con l'API HAL |
| Sorgenti LaTeX arXiv (6 paper) | Scaricati in un'area temporanea, letti come testo | Usati per trascrivere le formule esatte; non salvati nel progetto |

**Estrazione testo dai PDF.** Fatta con PDFKit di macOS (nessuna installazione). L'estrazione delle formule dal PDF è **inaffidabile** (simboli spezzati): le formule nelle note vengono **dal sorgente LaTeX** e le pagine dal testo estratto. Il PDF resta la fonte di riferimento per i numeri di pagina.

## 2. Voci bibliografiche: stato

| ID | Esistenza verificata | Metadati verificati | Testo consultato | Note |
|---|---|---|---|---|
| MM2022_NoArbSVI | ✅ (Crossref, arXiv) | ✅ | arXiv v2 | Versione SIAM non consultata |
| M2022_GlobalESSVI | ✅ | ✅ | arXiv v1 | Versione QF non consultata |
| M2023_SmilesInDelta | ✅ | ✅ | arXiv v1 | Versione QF non consultata |
| MM2023_SSVIRefined | ✅ (Crossref, Risk.net) | ✅ (vol. 27(2), pp. 1–32 da Risk.net e dalla tesi) | ❌ | **Inaccessibile** (paywall) |
| MM2021_SubSVI | ✅ | ✅ | arXiv v1 | Pubblicazione su rivista non trovata |
| MM2023_InitialMargin | ✅ | ✅ | arXiv v1 | Idem |
| MM2023_OptionsOnOptions | ✅ | ✅ | arXiv v1 | Idem |
| M2023_PhDThesis | ✅ (HAL, theses.fr) | ✅ | Solo pp. 1–13 | — |
| ZWP2021_BacktestingES | ⚠️ solo citato nella tesi | ❌ | ❌ | Autori e URL da verificare |

**Ricerca di ulteriori pubblicazioni.** Ricerca web per versioni su rivista di OptionsOnOptions e InitialMargin: nessun risultato (2026-11-02). Possibili pubblicazioni successive al 2023 non indicizzate: **non escluse** → ricontrollare periodicamente (Scholar, Crossref, sito Zeliade).

## 3. Formule ambigue / possibili refusi (non corretti)

| Paper | Punto | Problema | Stato |
|---|---|---|---|
| M2023_SmilesInDelta | eq. (4), p. 3 | Scritto $C(\infty)=D_0F_0N^{-1}(d_1(\infty))$; a p. 4 si usa $C(\infty)=D_0F_0\,\delta(\infty)$ con $\delta=N(d_1)$ | NEEDS VERIFICATION (journal) |
| M2023_SmilesInDelta | eqs. (17)–(18), p. 11 | Rappresentano $\sigma\sqrt T$ ma il fattore $\sqrt T$ non è scritto (la dimostrazione usa $\sigma_\pm = N^{-1}/\sqrt T\pm\dots$) | NEEDS VERIFICATION |
| M2023_SmilesInDelta | formula del prezzo, p. 2 | Parentesi non bilanciate nel sorgente | Minore |
| M2023_SmilesInDelta | Prop. 5.4, p. 9–10 | Espansione ATM non trascritta (estrazione PDF illeggibile) | Da trascrivere dal sorgente |
| MM2022_NoArbSVI | §4.1 p. 9 vs §6.2.1 p. 22 | "$\sigma\ge\sup_l G_2/G_1$" (informale) vs $\sigma^*=\sup -G_2/(2G_1)$ | NEEDS VERIFICATION |
| MM2022_NoArbSVI | $F(b,\rho)$, $L_\pm$, $l_\pm$ | Definizioni non ancora trascritte | Da fare |
| Notazione | $N$ | In MM2022_NoArbSVI $N$ = SVI normalizzato; in Smiles in delta $N$ = cdf normale | Attenzione nello studio |

## 4. Affermazioni non risolte / dipendenti da ipotesi

- MM2021_SubSVI, Prop. 6.3 (SSVI): dipende dall'unicità del punto critico di $\tilde f$, sostenuta **solo numericamente** (Appendix A, p. 39).
- MM2022_NoArbSVI: unicità del massimo per il calcolo di $\sigma^*$ **congetturata** (p. 23).
- M2022_GlobalESSVI: calendar garantito tramite condizione **sufficiente** di Hendriks–Martini (non verificata sulla fonte originale HM2019); butterfly sulle scadenze interpolate rimandato a Corbetta et al. 2019 (non letto).
- MM2022_NoArbSVI: tempi di calcolo su hardware non specificato.

## 5. Referenze esterne (foglio `External_Candidates`)

Metadati **verificati via Crossref**: GJ2014, HM2019 (DOI; volume da verificare), Fuk2012, Lee2004, Corb2019, CRW2020, Teh2020, CM2006 (SSRN), CV_VolGAN (SSRN).
**Non verificati**: Roper 2010 (working paper), De Marco–Martini 2009 (white paper), Castagna–Mercurio 2007 (*Risk*). *(Jäckel 2015 "Let's be rational": verificato il 2026-11-03, DOI 10.1002/wilm.10395 — vedi sezione 9.)* Jäckel, Castagna–Mercurio e VolGAN sono **suggerimenti dell'AI**, non citati nei paper Mingone letti.
Nessuna di queste è stata letta.

## 6. Elementi che richiedono conferma di un esperto

1. Correttezza delle trascrizioni marcate NEEDS VERIFICATION (sezione 3).
2. Classificazione paper → task (foglio `Paper_Task_Map`): proposta dell'AI.
3. Se il white paper Zeliade vada incluso.
4. Convenzione di delta rilevante per i dati che useremo.

## 7. Integrità del prototipo esistente

Prima di iniziare è stato registrato l'hash SHA-1 dei 35 file del prototipo RAG; a fine lavoro è stato ricontrollato (vedi sezione 8). Tutto il nuovo materiale sta in `option_volatility_project/`.

## 8. Controllo finale (2026-11-02)

- Prototipo RAG: hash SHA-1 dei 35 file confrontati prima/dopo → **identici**, nessun file modificato, spostato o cancellato.
- `literature_matrix.xlsx`: tutti i percorsi di PDF e note esistono; gli stati di lettura/verifica coincidono con quelli dichiarati nelle tre note.
- Ogni voce bibliografica corrisponde a un record reale (arXiv, Crossref, HAL o pagina dell'editore), tranne ZWP2021_BacktestingES, segnalato come solo citato.
- Duplicati: 3 voci SSRN di Scholar + 3 record SSRN da Crossref, ricondotti all'opera corrispondente.
- **Non fatto**: confronto con le versioni journal; verifica delle dimostrazioni; lettura completa di MM2021_SubSVI, MM2023_OptionsOnOptions, MM2023_InitialMargin, tesi.

---

## 9. Aggiunta di LF2026_ThiopheneIV (2026-11-03)

Paper inviato dal Prof. Tebaldi: F. Le Floc'h, *Faster Monotone Implied Volatility Solver*, arXiv:2605.22427.

### 9.1 Fonti consultate

| Fonte | Esito |
|---|---|
| API arXiv + pagina abs | Ultima versione **v3** (2026-05-27). Versioni: v1 2026-05-21, v2 2026-05-25. Autore unico. Categorie q-fin.CP, q-fin.PR. Licenza CC BY-SA 4.0. DOI arXiv 10.48550/arXiv.2605.22427. |
| PDF v3 | Salvato come `papers/pdf/LF2026_ThiopheneIV__arXiv2605.22427v3.pdf` (26 pagine); SHA-256 aggiunto a `bibliography/pdf_checksums_sha256.txt`. |
| Sorgente LaTeX v3 | Scaricato in un'area temporanea (fuori dal progetto). Usato per trascrivere le formule; le pagine vengono dal PDF (estrazione PDFKit). Numeri di equazione (1)–(16) e (A1)–(A48) ricontrollati sul testo estratto. |
| Crossref (ricerca per titolo) | **Nessuna versione su rivista** trovata. Il template MDPI del sorgente **non** prova una sottomissione. |
| Crossref (DOI delle referenze) | Verificati: Jäckel 2015 (10.1002/wilm.10395), Choi–Huh–Su 2024 (10.1016/j.orl.2024.107189), Cui–Liu–Yao 2025 (10.1002/fut.70024). |
| Pacchetto sorgente arXiv | Contiene **solo** LaTeX, figure e template. Il codice citato nel Data Availability Statement (p. 25) **non è presente** → TO VERIFY. |
| v1, v2 | **Non** consultate. |

### 9.2 Problemi trovati (non corretti)

| Punto | Problema | Stato |
|---|---|---|
| eq. (4), p. 2, seconda riga | $\ln(1-c(x,v))-\ln(1-c_{\mathrm{target}})$ ha segno opposto a Intro (p. 2) ed eq. (A26). Radice e passi di Newton/Halley sono gli stessi. | NEEDS VERIFICATION (minore) |
| Table 4 (p. 9) vs Table A1, riga "Commons" (p. 19) | Valori diversi per la stessa configurazione dichiarata. Esempi: ThiopheneIV 62 vs 49 (CLY-20) e 89 vs 63 (Jäckel); ThiopheneIV+ 24 vs 23 (CLY-3D). Non spiegato. | NEEDS VERIFICATION |
| "H3" (§6 p. 12; App. B.1 p. 16) | Termine usato ma non definito in v3. | NEEDS VERIFICATION |
| Abstract vs §4.3 | L'abstract parla di "recent solvers"; le tabelle di v3 confrontano solo con Jäckel. | Osservazione |
| Riferimento [3] (Jäckel) | Citato come "Wilmott 2017, 2015, 40–53"; secondo Crossref è 2015, issue 75, gennaio 2015. | Discrepanza di citazione |
| Riferimento [2] (Cui–Liu–Yao) | Citato come "e70024"; secondo Crossref è 45(11), 1970–1988. | Minore |
| App. C, Regione I | Il polinomio $\Omega(q,e)$ di Jäckel non è riportato: il polish non è implementabile dal solo paper. | Limite |
| Sorgente LaTeX, riga commentata | Un commento **non stampato** nel PDF afferma che l'erfcx di SciPy dava più rumore. **Non** è un'affermazione del paper; segnalato solo come motivo per testare `scipy.special.erfcx`. | Da testare |

### 9.3 Cosa è verificato e cosa no

- **Verificato**:
  - metadati;
  - versione;
  - corrispondenza delle formule trascritte con il sorgente LaTeX;
  - numeri di pagina, equazione e teorema rispetto al PDF.
- **Controllato dall'AI** (non vale come verifica): alcuni passaggi algebrici delle prove, elencati nella §16 della nota.
- **Non verificato**:
  - le dimostrazioni complete, in particolare i limiti asintotici e la positività in eq. (A39);
  - la proprietà di lower bound del seed L3 (dimostrata in CHS2024, non letto);
  - i risultati numerici (nessuna riproduzione);
  - le versioni v1 e v2.
- **Stati nella matrice**: FULL_TEXT_LOCAL_PREPRINT · KEY_RESULTS_EXTRACTED · TRANSCRIBED_NOT_VERIFIED.

### 9.4 Aggiornamenti correlati

- **Sezione 5 di questo log**: Jäckel 2015 passa da "non verificato" a **verificato** (Crossref).
- **Nuove voci in `External_Candidates`**:
  - CHS2024, CLY2025: verificate;
  - LF_BPVol, Traub1982: non verificate.
- **Prototipo RAG**: hash dei 35 file ricontrollato a fine lavoro (vedi 9.5).

### 9.5 Controllo finale (2026-11-03)

- **Prototipo RAG**: confrontati gli hash SHA-1 dei 35 file prima e dopo → **identici**.
- **Matrice**: tutti i percorsi di PDF e note esistono, inclusi quelli di LF2026.
- **Checksum SHA-256**: tutti gli 8 PDF corrispondono.
- **Non fatto**:
  - verifica umana delle dimostrazioni di LF2026;
  - lettura di CHS2024 e Jäckel 2015;
  - riproduzione numerica;
  - consultazione di v1 e v2.

---

## 10. Pilota "literature grounding" T1: sorgente LF2026 e scheda Parte 1 (2026-11-13)

- **Sorgente LaTeX v3 salvato nel progetto**: `papers/source/LF2026_ThiopheneIV__arXiv2605.22427v3/`, da `https://arxiv.org/e-print/2605.22427v3`. Impronte in `bibliography/source_checksums_sha256.txt`.
  - Corregge la lacuna del §9.1, dove il sorgente era rimasto in un'area temporanea.
- **PDF**: riscaricato da arXiv v3 → **identico byte per byte** a quello del progetto. Il PDF del progetto non è stato modificato.
- **Scheda** `method_specs/T1_ThiopheneIV_SPEC.md` (§2.1 ed eq. (1)–(4)): 27 voci, tutte `DRAFT`. Report in `method_specs/T1_ThiopheneIV_SPEC_verification_report.md`.
- **Controlli automatici** (`method_specs/tools/check_spec.py`): 0 falliti. Lo script è stato provato con errori introdotti apposta e li ha rilevati tutti.
- **Nuovi problemi trovati**:
  - l'eq. (4) è in §2.2, non in §2.1;
  - la put con $F=K$ non è coperta dalla tabella dei casi;
  - "input ammissibile" non è definito;
  - l'estrazione PDFKit riordina la tabella dei casi.
- **Ricontrollato**: il segno dell'obiettivo sulla coda alta. Il problema del §9.2 è confermato dal sorgente (Introduzione riga 157 ed eq. (A26) contro eq. (4)).
- **Non fatto a quella data**: revisione umana (svolta poi dalla studentessa); parti successive del paper.
- **v0.2 (stesso giorno)**: voci aggiunte o riscritte dopo una prima lettura della studentessa con assistenza (S09, S14, S15, I04, I07, C07, C08, A02, A03). Controlli rilanciati: **0 falliti**. Tutte le voci restano `DRAFT`. Dettagli in §6 del report.

## 11. Scheda ThiopheneIV, Parte 2: Prop. 1–3, erfcx, derivate (2026-11-13)

- **File**: `method_specs/T1_ThiopheneIV_SPEC_Part2.md`, separato dalla Parte 1. 28 voci + 4 righe C, **tutte `DRAFT`**. Report in `method_specs/T1_ThiopheneIV_SPEC_Part2_verification_report.md`.
- **Fonti**: stesso PDF e stesso `.tex` della Parte 1, impronte invariate.
- **Controlli automatici**: 15 ancore e 13 blocchi LaTeX (eq. (5)–(13)), **0 falliti**. La prova negativa con 3 errori introdotti apposta li ha rilevati tutti.
- **Controlli AI** (numerici, mpmath): le eq. (5)–(13) coincidono con l'eq. (3) e con le sue derivate numeriche. Non vale come dimostrazione.
- **Problema nuovo**: Remark 1 (p. 3) dice che erfcx è "bounded … for all real $z$"; è falso per $z<0$. Rilevanza pratica bassa.
- **Altri punti**:
  - le eq. (10)–(11) non sono dimostrate nel paper;
  - la cancellazione di $N^+-N^-$ vicino all'ATM è ammessa a p. 8.
- **Non fatto a quella data**: revisione umana (svolta poi dalla studentessa); seed, iterazioni, protezioni.

## 12. CHS2024 ottenuto e Scheda ThiopheneIV, Parte 3: seed L3 (2026-11-13)

- **CHS2024 ottenuto** da arXiv 2302.08758 **v2** (accesso aperto; `journal_ref` ORL 57:107189; DOI 10.1016/j.orl.2024.107189).
  - PDF in `papers/pdf/`, sorgente in `papers/source/`, impronte registrate.
  - **Versione ORL non consultata.**
  - Letto per intero dall'AI, non ancora dalla studentessa.
- **Scheda** `method_specs/T1_ThiopheneIV_SPEC_Part3.md`: 40 voci + 6 righe C, **tutte `DRAFT`**. Report in `method_specs/T1_ThiopheneIV_SPEC_Part3_verification_report.md`.
- **`check_spec.py`** esteso a più fonti. Parte 3: 22 ancore e 17 blocchi LaTeX, **0 falliti**. Prova negativa superata. Parti 1–2 rilanciate: 0 falliti.
- **Lower bound del seed**: dimostrato in CHS2024, Cor. 5.2 (p. 7), **non** in LF2026. La dimostrazione è stata letta dall'AI ma **non verificata**. Dipende da Baricz 2008 e Sampford 1953, **non letti** (NOT VERIFIED).
- **Problemi nuovi**:
  - l'abstract di LF2026 si attribuisce la prova del lower bound (A15);
  - nessuna soglia per $k$ piccolo;
  - $\Phi^{-1}$ e clamp non specificati;
  - perdita di precisione di $p_3$ per $k$ e $c$ piccoli e per $c\to1$ (esempi AI).
- **`literature_matrix.xlsx` aggiornato (stesso giorno)**:
  - CHS2024 spostato da `External_Candidates` alla riga 14 di `Literature_Matrix`;
  - `Paper_Task_Map`: nuova colonna, T1 = PRIMARY;
  - `Definitions`: prefisso ID "CHS";
  - `Change_Log`: nuova voce;
  - stati della riga: `Preprint PDF saved` · `Key results extracted` · `Formulas transcribed; not yet verified`.

  Il confronto con una copia di backup conferma che nessun'altra cella è cambiata e che le convalide (menu a tendina) sono intatte.
- **Matrice secondaria** `Implied_Volatility_Literature_Matrix.xlsx` allineata (stesso giorno):
  - riga CHS2024 aggiunta (riga 14);
  - CHS2024 rimosso da `Suggested_Readings`;
  - riga LF2026, colonna "Unresolved issues", aggiornata.

  **Da ora entrambe le matrici sono documenti attivi e vanno aggiornate insieme.**

## 13. Scheda ThiopheneIV, Parte 4, e report di completamento T1 (2026-11-13)

- **Scheda** `method_specs/T1_ThiopheneIV_SPEC_Part4.md`:
  - eq. (15)–(16), App. F–G, App. B.1, polish (§3.4, App. C, §5.2), App. D, pseudocodice completo;
  - 52 voci + 10 righe C, **tutte `DRAFT`**.
  - Report: `…_Part4_verification_report.md`.
- **Controlli automatici**: 29 ancore e 31 blocchi LaTeX. Il primo passaggio ha trovato **2 errori di pagina** nella bozza (S58, S78), corretti; dopo la correzione **0 falliti**. Prova negativa superata. Parti 1–3 rilanciate: 0 falliti.
- **Controlli AI** (numerici): mappe, vega, costanti di Jäckel, coefficienti $b_0$–$b_6$, ramo Cody, espansione di Bachelier, lemmi su una griglia. Tutti coerenti; non valgono come verifica.
- **Non riproducibile dal solo paper**:
  - seed razionale di Bachelier (LF_BPVol);
  - $\Omega$ e $a(h)$ di Jäckel per il polish;
  - protezioni citate nella Discussione e non descritte.
- **Report di sintesi**: `method_specs/T1_COMPLETION_AND_GAP_REPORT.md`, con le decisioni per il professore e i requisiti R1–R9.
- **Matrici**: riga LF2026 aggiornata in entrambe (problemi aperti) + `Change_Log`.

## 14. Test di fedeltà alle fonti T1, run 1 (2026-11-13)

- **File**: `ai_evaluation/T1_source_fidelity/`, cioè `PROTOCOL.md`, `QUESTIONS.md` (15 domande), `REFERENCE_ANSWERS.md` e il run 1.
  - Riferimenti scritti dall'AI dai PDF. Ancore e formule controllate con `check_spec.py`: 0 falliti. **Provvisori** finché la studentessa non li controlla.
- **Configurazione**: agente Claude separato con accesso dichiarato solo ai PDF e `.tex` originali (cartella isolata, impronte identiche); nessuna scheda né nota.
  - Deviazione dichiarata: ha creato due file di testo estratti dai PDF fuori dalla cartella isolata.
- **Risultato** (punteggi provvisori, valutatore con conflitto dichiarato):
  - fedeltà 30/30, attribuzione 15/15, stato 15/15, astensione 2/2;
  - **0 errori gravi**; 3 imprecisioni minori.
  - Le affermazioni extra dell'agente sono state verificate sul `.tex`: tutte corrette.
- **Limiti principali**:
  - effetto tetto: il test era facile;
  - l'assistente è fedele **anche agli errori del paper**: ha ripetuto "erfcx bounded" e non ha visto l'incoerenza dell'Abstract;
  - stesso modello per domande, riferimenti, risposte e valutazione.
- **Stato: PROVVISORIO** (non validato in modo indipendente).

## 15. Revisione di prontezza all'implementazione T1 (2026-11-13)

- **File**: `method_specs/T1_IMPLEMENTATION_READINESS.md`. Codice **non modificato**: impronte di `ivlib.py` e `run_benchmark.py` invariate.
- **Audit**:
  - nucleo (eq. (3), (5), (7), seed (A2)–(A6), passi (15)–(16)) coerente con le schede, da lettura;
  - **differenze**: riparazione del seed semplificata; niente clamp né complemento per $p_3$; `newton_L3` etichettato in modo scorretto (CHS dimostra Newton sul **log**-prezzo); commenti obsoleti;
  - **mancano**: ramo di Bachelier, protezioni durante i passi, polish, funzione pubblica, test di regressione.
- **Nuova incoerenza A38**: App. A.3 (p. 14, riga 1124) cita un "near-ATM small-price seed branch" ($c\le5\times10^{-4}$, $|x|<0.01$) che non compare in Figura 3 né in App. B.2 (lì la soglia è $10^{-4}$ ed è solo una riparazione). Da aggiungere alla Parte 4.
- **Fonti** (solo verificate, nulla scaricato):
  - Jäckel: PDF e codice C++ disponibili sul sito dell'autore (HTTP 200; PDF rev. 2022, codice 2024; licenza non verificata);
  - LF_BPVol: SSRN blocca l'accesso automatico (403), serve il download manuale; alternativa aperta: arXiv 2605.18343 (sarebbe una sostituzione);
  - codice ThiopheneIV non pubblico.
- **Classificazione**: il nucleo non è bloccato da fonti mancanti. È bloccato dalla validazione di erfcx/ndtri e da scelte numeriche dichiarabili (DV2–DV6).
- **Perimetro proposto**: "ThiopheneIV-core riproducibile", con deviazioni DV1–DV7 (inclusa l'esclusione del dominio microscopico ATM).
- **Primo passo sicuro**: validazione di `scipy.special.erfcx` e `ndtri` contro mpmath.

## 16. Validazione di erfcx e ndtri di SciPy (2026-11-13)

- **Cartella**: `t1_validation/special_functions/` (suite, input in esadecimale, risultati CSV, `summary.json`, `REPORT.md`, `SHA256SUMS.txt`). Criteri PASS / LIMITI / FAIL fissati **prima** dei test nel README.
- **Ambiente**: Python 3.14.6, NumPy 2.4.6, SciPy 1.18.0, mpmath 1.3.0 (80 cifre), macOS arm64. Solver non modificato né eseguito.
- **Correzione di metodo durante il lavoro**: al confronto "solo arrotondamento degli argomenti" è stata aggiunta una erfcx **ideale** (correttamente arrotondata), più equa verso SciPy. Suite rilanciata; i risultati riportati sono quelli finali.
- **erfcx → PASS WITH LIMITATIONS**:
  - per singola chiamata ≤7.9 ulp; eccesso solo vicino a $z=0$; gli errori grandi per $z\ll0$ sono spiegati dal condizionamento;
  - nel ramo $\ln c$ vicino all'ATM gli errori sono amplificati dalla cancellazione $N^+-N^-$: regione tipica ≤1.9e-13 relativo su $v$, circa 5× una erfcx ideale;
  - coerente con LF2026 Table A1 (Johnson contro Commons). CHS2024 p. 10 conferma che SciPy usa l'algoritmo di Johnson;
  - per $v\lesssim10^{-3}$ near-ATM c'è un limite di formulazione (anche erfcx ideale: circa 9e-9).
- **ndtri → PASS**: ≤2.92 ulp ovunque, anche subnormali e $p\to1$. La perdita vicino a $p_3\to1$ (fino a 3.8e-9 sul seed) è dell'algoritmo e si elimina con DV3 (≤1.5 eps).
- **Proposta**: opzione A (tenere SciPy, deviazione DV8 dichiarata). Alternative con fonte: Cody / Commons (LF2026 App. D), oppure polish.

## 17. DV8 approvata; passi 2 e 3 dell'implementazione T1 (2026-11-13)

- **DV8** registrata in `T1_IMPLEMENTATION_READINESS.md` §5. È una scelta ingegneristica **provvisoria** (opzione A), non un'approvazione dell'accuratezza né della tolleranza Q4.
- **Passo 2**: `t1_core/reference/` contiene RC01–RC09 (App. A.3, B.1, B.2, Table 1), con PUBBLICATO e CALCOLATO separati.
  - Trascrizione 0 errori; ancore 0 controlli falliti.
  - RC03 confermato a 20 cifre (output di ThiopheneIV 1.86 ulp, polish 608.9 ulp).
  - RC04 e RC05 confermati.
- **Nuova incoerenza A39**: alcuni valori derivati dell'App. A.3 sono calcolati da $c$ già arrotondato.
  - RC02: $1-c$ e $\ln c$ con circa 9 cifre corrette;
  - RC01: $c$ a circa 2e-14 relativo.
- **Altri punti**:
  - RC07 si riproduce a 3 cifre solo con l'ipotesi AI $T=10/252$;
  - RC06: input solo approssimato nel paper.
- **Passo 3**: `t1_core/normalization_pricing.py`, nuovo e isolato, implementa le eq. (1)–(13) senza formule alternative. Test: **191 passati**.
  - La prima esecuzione ha dato 8 fallimenti, tutti dovuti al disegno dei test, corretti e documentati in `t1_core/README.md`.
  - Due comportamenti reali documentati: `ndtr` nella coda ha un errore di circa z²·eps (condizionamento; non è usata dal nucleo); le quotazioni ITM con valore temporale sotto la risoluzione del double danno $c=0$ (`BELOW_INTRINSIC`).
- `t1_iv_inversion/` non è stato modificato.

## 18. Passo 4 dell'implementazione T1: seed L3 e riparazione (2026-11-15)

- **Codice**: `t1_core/seed.py`, nuovo e isolato. Implementa LF2026 eq. (14), (A1)–(A6) e App. B.2 con DV2–DV5 e DV8. Riferimenti mp in `t1_core/tests/mp_ref.py`, indipendenti dalle formule DV2. Diagnostica: `t1_core/diagnostics/seed_diagnostics.py` → `seed_diagnostics.json`.
- **Test**: `t1_core/tests/test_seed.py`, **287 passati**; con il passo 3, 478 in tutto.
  - La prima esecuzione ha dato 1 fallimento, nella soglia del test: I19 riporta "≤1.4e-17" arrotondato, il valore vero a $c=9.99\times10^{-5}$ è 1.43e-17. Soglia portata a 1.5e-17.
- **(a)** Su 123 punti (16 valori di $x$ da 0 a −700 e 12 di $v$, più 12 casi speciali), l'errore del seed contro $L_3$ esatto è ≤ 0.97 eps·(1+κ), con mediana 0.46 eps. Il massimo assoluto è 1477 eps, cioè 3.3e-13, a $x=-10^{-7}$ e $c=4\times10^{-4}$. È condizionamento: $p_3\approx1/2$ e $z_3$ piccolo.
- **(b)** Il controllo in mp di $L_3\le v_*$ dà 0 violazioni. In doppia precisione il seed supera $v_*$ in **6 punti su 123**, tutti con $x=0$, dove $L_3=v_*$ esattamente. L'eccesso massimo è 1.2e-14 relativo, entro l'errore di arrotondamento.
- **(c)** All'ATM (A5) è esatta in mp entro 1e-80. La serie (A6) resta sotto il valore esatto nei punti testati.
- **(d) RC06**:
  - (A2) scritta letteralmente dà $E=\infty$ e $p_3$ = NaN, come dice il paper;
  - **con DV2 il seed L3 è finito** (15.567, sotto $v_*=15.577$) e **la riparazione non scatta**. È una differenza di comportamento rispetto al paper, conseguenza di DV2;
  - la riparazione chiamata direttamente dà 15.540 (ramo asintotico), finito e positivo;
  - il percorso integrato verso la riparazione è testato forzando un L3 non valido.
- **Nuova ambiguità A40** (App. B.2): non è detto cosa accada se il ramo near-ATM della riparazione fallisce, né se il floor $10^{-10}$ valga per tutti i rami. Interpretazione nostra in `t1_core/README.md`.
- **Clamp DV4**: con DV2 e DV3 non interviene mai: $p_3\ge c\ge$ nextUp(0) e l'argomento usato è ≤ 1/2. Resta come protezione.
- `t1_iv_inversion/` non è stato modificato; le impronte sono invariate. Schede DRAFT.

## 19. Passo 5 dell'implementazione T1: tre passi e protezioni DV6 (2026-11-15)

- **Codice**: `t1_core/iterations.py`, nuovo e isolato.
  - Le eq. (15) e (16) sono funzioni pure.
  - `refine` fa 3 passi fissi con le protezioni DV6 tenute separate: G1 prezzo non calcolabile, G2 passo non finito, G3 passo ≤ 0. Se una scatta si restituisce l'ultima iterata valida con un codice di stato.
  - `solve_normalized` = DV1 + seed + 3 passi.
  - Nessun polish (DV7).
- **Riferimenti mp** in `t1_core/tests/mp_ref.py`: stesse mappe in multiprecisione, con derivate da P2 I12 confrontate con `mp.diff`.
- **Test**: `t1_core/tests/test_iterations.py`, **340 passati**; in tutto **818**, anche eseguendo i file uno per uno.
  - Durante il lavoro sono emersi 3 errori nei riferimenti di test, tutti di precisione mpmath (conversioni fuori da `workdps`, `mp.diff` contro una precisione fissa). Sono corretti e documentati in `t1_core/README.md`.
- **Teoremi A1/A2 in mp** su 131 punti: 0 violazioni di monotonia e del lower bound, anche per Euler–Chebyshev con $c>1/2$ e per Halley da un $v_0$ arbitrario. È un controllo su punti, non una prova.
- **Errore di metodo dopo 3 passi esatti**: fino a 1.2e-14 relativo (66 ulp) a $|x/v|\approx1$ con $v$ piccolo; RC01 è il caso peggiore. **Nuova voce A41**: è in tensione con quanto il paper dice a p. 9 (§5.1, righe 834–837) commentando la Figura 5 (p. 11). Possibile legame con A38 (ipotesi).
- **Deviazione da floating point**: ≤ 2.54 eps·(1+A·κ) in tutti i punti, quindi spiegata da DV8 e dal condizionamento. Iterate non monotone (27 punti) solo entro il rumore attorno a $v_*$. Risultati sopra $v_*$: 68 su 131. In double il lower bound non vale, come previsto da P4 I24.
- **RC03**: 7.781184015461385, a 0.86 ulp da $v_*$ (il nostro $v_*$ coincide con quello del paper a 20 cifre) e 1 ulp sotto l'output pubblicato. RC02 0.33 ulp, RC06 0.50 ulp, RC01 47 ulp.
- **Limite di formulazione** near-ATM con $v\le10^{-3}$: errore fino a 2e-10 relativo (DV8).
- **Nessuna classificazione di accettazione**: Q4 è aperta. `t1_iv_inversion/` non è stato modificato; le impronte sono invariate. Schede DRAFT.

## 20. Indagine A41 e passo 6, interfaccia pubblica (2026-11-15)

- **A41** (`t1_core/A41_INVESTIGATION.md`): **resta aperta**.
  - Scansione su 425 punti, casi peggiori con input esadecimali, v* calcolata in due modi indipendenti (accordo entro 1e-97), troncamento separato dal floating point, 4° passo usato solo come diagnostica.
  - **Esito**: è un limite reale del metodo documentato (seed L3 per tutti gli input e 3 passi), fino a 1.34e-14 relativo, cioè 108 ulp, per $h\approx-1\ldots-1.4$.
  - Non è un errore di implementazione.
  - Dentro il box A38 il troncamento resta sotto il rumore di erfcx (DV8). Fuori dal box è visibile, a 16–64 ulp.
  - Un ramo near-ATM mancante spiegherebbe solo la parte dentro il box. Il paper nomina quel seed due volte (p. 14, riga 1124; p. 15, riga 1178) senza darne la formula.
  - Griglia Corners near-ATM ricostruita dall'App. A con l'ipotesi $S=F=100$: 38 casi rappresentabili, troncamento massimo 92 ulp.
- **Passo 6**: `t1_core/api.py`, `implied_volatility` con 5 esiti mutuamente esclusivi (OK, INVALID_INPUT, NOT_INVERTIBLE, OUT_OF_SCOPE, SAFEGUARD), diagnostica, traccia delle schede, deviazioni DV1–DV8 e problemi aperti. Nessun altro metodo dietro l'interfaccia.
- **Test**: 248 end-to-end; **1066 in tutto**.
  - Prima esecuzione: 4 fallimenti di disegno dei test, documentati in `t1_core/README.md`.
  - Quotazioni OTM: errore massimo 233 ulp (3.4e-14), mediana 2.7 ulp. Quotazioni ITM: fino a 3.6e-3 per amplificazione della normalizzazione (P1 I07).
  - RC02 da quotazione: la normalizzazione in double sposta $v$ di 5299 ulp, con il solver a 0.3 ulp.
  - RC06 non è esprimibile come quotazione in double.
  - RC07–RC09: a 3 cifre coincidono con i valori pubblicati.
- `t1_iv_inversion/` non è stato modificato. Niente 4° passo, niente polish, niente benchmark. Schede DRAFT. Q4 aperto.

## 21. Baseline T1: Newton sul log-prezzo e Brent (2026-11-16)

- **Codice**: `t1_baselines/baselines.py`, nuovo e isolato. Da `t1_core` importa in sola lettura `normalize`, il seed L3 e `log_c`/`log_one_minus_c`. `t1_core/` e `t1_iv_inversion/` non sono stati modificati: `t1_core` passa ancora 1066 test e le impronte del vecchio banco sono invariate.
- **Newton sul log-prezzo**:
  - è la mappa $G$ di CHS2024 Prop. 6 (p. 9), con $R$ calcolato tramite erfcx come in CHS §3.3 e seed L3;
  - obiettivo ln c per tutti i $c$, come CHS;
  - arresto e fallimenti sono **scelte nostre** (B-N1, B-N2): CHS non dà un criterio di arresto.
- **Brent**:
  - `scipy.optimize.brentq` (scelta B-B1: implementazione non riletta da noi);
  - obiettivo a rami identico a ThiopheneIV (B-B2);
  - bracket [L3, U1], con U1 da CHS Prop. 1 / Tehranchi (P3 S45), controllato in double e allargato se serve (B-B3, usato in 8 punti su 131).
- **Test**: 554 passati.
  - Prima esecuzione: 8 fallimenti di disegno dei test (condizionamento di U1 vicino all'ATM; primo passo di Newton in discesa all'ATM, permesso da B-N1). Corretti e documentati in `t1_baselines/README.md`.
  - Durante l'esplorazione ho corretto anche una mia stima incompleta del pavimento di rumore di Newton: mancava l'arrotondamento dei termini di eq. (5).
- **Misure, non giudicate**: entrambe le baseline stanno entro circa 2.6 volte il pavimento di rumore del proprio obiettivo.
  - Newton sul log-prezzo vicino alla saturazione ha errore fino a 1.9e-2 ($c=1-10^{-14}$), per il condizionamento di ln c.
  - Brent sul ramo ln(1−c), sullo stesso punto, sta sotto 1e-15.
- **Mappa G e Prop. 6** controllate in mp; U1 ≥ $v_*$ in mp su 131 punti. Sono controlli su punti, non prove.
- Nessun benchmark e nessun vincitore. Q4, A41 e Q20 aperti; schede DRAFT.

## 22. Dataset di valutazione v2 per il confronto tra architetture (2026-11-16)

- **Cartella**: `ai_evaluation/dataset_v2/`. La fonte unica è `build_dataset_v2.py`, da cui si generano `dataset_v2.json`, `REFERENCE_ANSWERS_v2.md` e `agent_package/`. I controlli sono in `check_dataset_v2.py`, che scrive `CHECK_REPORT_v2.md`. Le regole di accesso sono nel `README.md` della cartella.
- **Contenuto**: 30 domande, tutte DRAFT.
  - Categorie: 6 tra paper, 6 su ipotesi e limiti, 5 di citazione, 5 su ambiguità, 3 di astensione, 5 sull'uso dello strumento T1.
  - Difficoltà: 13 medie, 14 difficili, 3 molto difficili.
  - Ogni risposta di riferimento separa ciò che la fonte afferma, le deduzioni e le scelte di implementazione; ogni domanda ha una rubrica a punti con gli errori gravi.
- **Separazione**: il pacchetto per gli agenti contiene solo le domande (ID neutri D01–D30, ordine mescolato con seme fisso) e la documentazione dello strumento. Il controllo automatico non trova nel pacchetto frammenti delle risposte, sigma attese né ID interni.
- **Controlli**:
  - 73 ancore, tutte sulla pagina dichiarata del PDF e nelle righe LaTeX; impronte delle fonti uguali a quelle del progetto;
  - 7 chiamate allo strumento riproducono esattamente gli output attesi;
  - nessuna chiave di risposta nelle domande;
  - somiglianza massima con il run 1: 0.51 (soglia 0.60).
- **Correzioni durante i controlli**:
  - una pagina sbagliata (AS02: la Figura 2 è a p. 4, non a p. 5);
  - tre intervalli di righe ripresi dalle schede, che iniziano subito dopo la frase usata come ancora;
  - il controllo di separazione, reso più preciso.
- **Verifica umana mirata**: 7 domande (XP03, XP06, AS03, AS05, AM05, AB01, TL04), quasi tutte per deduzioni o interpretazioni AI. Tre verifiche di localizzazione sono state automatizzate (XP04, AB03, CI05).
- Impronta di `dataset_v2.json` alla generazione: `2c484ef3…64ed`. Va **ricongelata dopo la revisione** della studentessa.
- Nessun confronto tra architetture eseguito. Solver T1 non modificati. Schede DRAFT; Q4, A41 e Q20 aperti.

## 23. Dataset v2.1: revisione mirata dopo la scheda di revisione (2026-11-16)

- La v2.0 è conservata con le impronte in `ai_evaluation/dataset_v2/versions/v2.0_2026-11-16/`. Le modifiche sono registrate una per una, con le motivazioni, in `ai_evaluation/dataset_v2/CHANGELOG_v2.md`.
- **Correzioni alle risposte**:
  - XP03: ruoli dei Lemmi A1 (avanzamento) e A2 (assenza di overshoot); notazione di CHS (C_𝒱 = prezzo/vega, R = rapporto di Mills);
  - XP02: stessa notazione; criterio reso fattuale;
  - XP06: voci bibliografiche come stampate, con lo stesso DOI; tolta la chiave LaTeX, che non è stampata;
  - AB01: pannelli della Figura 5 (x = −10⁻⁸, −0.5, −2, −8), confermati da due estrazioni di testo indipendenti dalla lettura visiva;
  - TL04: la conclusione è ora supportata dalla fonte (p. 14, "unavoidable conditioning").
- **Rubriche** AS03, AS05, AM05, TL04: accettano le risposte alternative matematicamente corrette.
- **Correzione rispetto alla scheda P4 A33**: la positività della parentesi in (A39) è argomentata nel testo. La scheda non è stata modificata.
- **Nuova distinzione** tra fonte, deduzione AI, interpretazione e strumento, su ogni criterio di rubrica.
  - Punti per base: fonte 113, deduzione 12, interpretazione 2, strumento 11.
  - Pilota provvisorio: 27 domande incluse, 1 con cautela (AM05), 2 escluse (AS03, AS05).
- **Controlli v2.1**: 85 ancore tutte sul PDF; 7 chiamate allo strumento riprodotte; nessuna fuga di risposte; separazione e struttura OK. Pacchetto per gli agenti identico alla v2.0.
- Nessuna domanda approvata, dataset non congelato, nessun confronto eseguito, solver non modificati. Schede DRAFT; Q4, A41 e Q20 aperti.

## 24. Pilota architetture: accesso diretto vs RAG (2026-11-16)

- **Cartella**: `ai_evaluation/pilot_arch_v1/`. 10 domande della v2.1; AS03 e AS05 escluse; AM05 trattata come sensibilità.
- **Equivalenza**: istruzioni, strumento e modello identici, verificati con `verify_equivalence.py`; risultato in `EQUIVALENCE_REPORT.md`, nessun problema.
- **Esito**: 44/46 punti per entrambe, con valutazione cieca (BLIND_KEY separata). È un effetto soffitto: il pilota non distingue le due configurazioni e non stabilisce una superiorità.
- **Valutazione automatica**, non umana: esecutore e valutatore sono subagenti dello stesso modello.

## 25. Motore T1 di produzione e Let's Be Rational (2026-11-16)

- **Let's Be Rational**: jaeckel.org non è raggiungibile (DNS) e non c'è un compilatore C++. Ho quindi usato il port Python `py_lets_be_rational` 1.1.2 (vollib, MIT), con `cody-special` 1.0.0 e `piecewise-rational` 1.0.0.
  - Gli archivi sono scaricati da PyPI e le impronte SHA-256 coincidono con quelle pubblicate (`external/*/PROVENANCE.json`).
  - È una copia vendorizzata in `t1_lbr/_vendor/` con `SHA256SUMS.txt`; `doctor` ricontrolla le impronte.
  - **Non verificato**: il port non è stato confrontato riga per riga con il C++ originale, e il paper Jäckel 2015 non è stato letto. La validazione è solo numerica, contro mpmath, nel benchmark.
  - Limite noto: β = c·e^{x/2} va in underflow per x ≲ −720. Il motore di produzione non usa LBR in quella zona.
- **Motore** (`t1_system/engine/production.py`; decisioni ENG-1…ENG-7 in `docs/T1_DECISIONS.md`, tutte provvisorie):
  - ThiopheneIV-core con 3 passi;
  - polish di Newton sul prezzo di Jäckel per c ≤ ½;
  - micro-ATM via LBR;
  - controllo del residuo con tolleranza 64·eps·max(1, |ln c|);
  - fallback: LBR, poi Brent;
  - errore stimato κ·ρ.
  - `t1_core/`, `t1_baselines/` e `t1_iv_inversion/` non sono stati modificati.
- **Benchmark** (`t1_system/bench/results/2026-11-16/BENCH_REPORT.md`): 77 564 casi.
  - Griglie LF2026 App. A.1, ricostruite da noi: la griglia Corners è solo parziale.
  - Più insiemi di stress aggiuntivi, non tratti da LF2026.
  - Riferimento: v* in mpmath (40 cifre) del prezzo double.
  - Risultato: il motore di produzione soddisfa C1 (E_iv ≤ 16·eps·max(1, κ_c)) sul 100% dei casi, con al massimo circa 17 ulp sugli insiemi di stress. ThiopheneIV-core senza polish scende fino al 18% su Corners-nearATM, coerente con A41.
  - **I tempi sono in Python e non sono confrontabili con il paper.**
  - C1 e C2 sono criteri nostri (ENG-6), non del paper. Q4 resta aperta.
- **Test**: t1_system 194 test; con t1_core e t1_baselines, `selftest` = 1814 passati. Lo stesso esito si ottiene in un virtualenv pulito, installato solo da `requirements.txt`.

## 26. Pipeline dei dati di mercato (2026-11-16)

- Pipeline in `t1_system/market/`; documentazione in `docs/T1_MARKET_DATA.md`.
  - Schema `OptionQuote`; T in ACT/365F tra istanti UTC.
  - Forward: dato, cost-of-carry o put-call parity.
  - Validazione con flag bloccanti e di avvertimento.
  - Selezione della gamba OTM; intervallo IV denaro/lettera.
  - Esportazione in CSV, JSON e Parquet, con un manifest che contiene le impronte.
- **Solo dati sintetici etichettati**: catena regolare, catena avversa e CSV malformato. **Nessun dato reale è stato fornito né usato.** La pipeline non è testata su dati reali.
- L'adapter del fornitore è un modello che solleva `ProviderNotConfigured`. Restano aperte le decisioni Q1 (sottostante europeo) e Q2 (fonte di forward e sconto).

## 27. Valutazione controllata delle architetture AI e scelta del default (2026-11-17)

- **Cartella**: `ai_evaluation/arch_eval_v1/`; documento `docs/T1_AI_ARCHITECTURE.md`.
- **Disegno**:
  - 27 domande primarie della v2.1; AS03 e AS05 escluse; AM05 come sensibilità;
  - 4 architetture (direct, RAG, CAG, KAG in modalità paper) × 2 metà;
  - stesso esecutore, stesse regole, stesso strumento T1;
  - equivalenza verificata prima del run: nessuna ancora di riferimento nelle fonti fornite, nessuna fuga di risposte.
- **Valutazione**: 4 valutatori ciechi (subagenti), con la chiave delle lettere separata.
- **Risultati** (punteggio primario, IC 95% bootstrap):

  | Architettura | Punteggio | IC 95% |
  |---|---|---|
  | direct | 0.977 | [0.949, 1.000] |
  | CAG | 0.956 | [0.915, 0.988] |
  | RAG | 0.936 | [0.875, 0.983] |
  | KAG | 0.873 | [0.780, 0.950] |

  - Solo KAG è distinguibile dalla migliore: differenza 0.104 [0.026, 0.198].
  - Nessun errore grave; strumento corretto 5/5 per tutte.
- **Scelta**: CAG come default. È l'analogo implementato più vicino a direct (direct non è una modalità di `ask`), ha −25% di token e circa metà del tempo. È una decisione ingegneristica, non un risultato accademico.
- **Limiti**:
  - valutazione non umana; un solo run per architettura; effetto soffitto;
  - i valutatori hanno verificato le citazioni sul LaTeX, non sulle pagine dei PDF; il controllo automatico sui PDF dà 0 pagine inesistenti;
  - il conteggio automatico delle "frasi non trovate" non è affidabile;
  - cache CAG del provider non verificabile;
  - grafo KAG riscritto durante il run;
  - glossario RAG scritto conoscendo le domande.
- La valutazione è stata interrotta una volta per il limite di utilizzo e ripresa dagli stessi agenti, senza perdita di file.
- Matrici della letteratura: Jaeckel2015 annotato in entrambe (codice usato tramite il port; paper non letto). È stata aggiunta una riga al `Change_Log`.

## 28. Adapter OptionMetrics IvyDB US (WRDS) (2026-11-17)

- **Fonte dei nomi dei campi**: la studentessa li ha verificati nell'interfaccia di query WRDS, senza scaricare né condividere dati. Verificati:
  - le tre tabelle (Option Prices, Forward Price, Zero Coupon Yield Curve) e i loro campi;
  - strike_price = strike × 1000 (dichiarato da WRDS);
  - rate = tasso zero-coupon a capitalizzazione continua (descrizione WRDS).
- **Non verificati**: le altre semantiche (codici AM/PM ed esercizio, unità del tasso, orari, prezzi per unità, sabato). Sono parametri marcati DA CONFERMARE (ENG-13…ENG-16).
- **Codice**: `t1_system/market/optionmetrics.py`, `configs/optionmetrics_default.toml`, comando `t1.py optionmetrics`.
- **Modifiche compatibili alla pipeline generica**:
  - i flag e i campi informativi dell'adapter vengono passati alla pipeline;
  - forward e sconto di un gruppo vengono presi solo se coerenti tra le quotazioni;
  - nuovi flag documentati.
  - Motore e solver non sono stati modificati.
- **Fixture sintetiche** (`market/fixtures/optionmetrics/`) con le colonne esatte:
  - secid fittizio;
  - 74 opzioni e 1 riga illeggibile: catene AM e PM sulla stessa exdate, cambio dell'ora legale, sabato, 21 casi avversi;
  - la verità è in un file separato.
- **Test**: 43 nuovi.
  - σ ricostruita con errore massimo 8e-17.
  - Tutti i flag attesi sono presenti.
  - Una PM non prende mai il forward AM.
  - Un tasso con unità sbagliata viene rifiutato.
- **Esito complessivo**: `selftest` 1858 passati, anche in un ambiente pulito.
- **Nessun dato reale** è stato richiesto, letto o usato. Grafo KAG ricostruito: indicizza anche i nuovi test (SHA-256 `f62c194a…`). Contesto CAG invariato.

## 29. Convenzioni OptionMetrics da documentazione ufficiale; configurazione di ricerca SPX ottobre 2025 (2026-11-17)

- **Fonti consultate**:
  - *IvyDB US File and Data Reference Manual* v5.0 (rev. 01/12/2021): copia pubblica alla Tsinghua University, SHA-256 `ccaac249c418414b24dac9f91ff650afb43aee7884f6c4a878367cfafa1c2baf`, testo estratto con PDFKit. Il documento è marcato come proprietario: non è copiato nel progetto, sono citate solo le pagine.
  - Specifiche Cboe SPX Weeklys.
  - Calendario NYSE 2025.
  - Comunicati FOMC del 17/9 e del 29/10/2025.
- **Verificato** (con pagina del manuale):
  - strike ×1000 (p. 19); C/P (p. 19);
  - quotazioni alle 15:59 ET dal 30/7/2009 (pp. 4, 19, 38);
  - AMSettlement 1 = apertura, 0 = chiusura (pp. 20, 22);
  - Exercise Style E/A/? (p. 17); ExpiryIndicator vuoto/w/d/m (p. 21); Index Flag (p. 6); Dividend Convention (p. 17);
  - −99.99 (p. 39);
  - zero continuo Actual/365, interpolazione lineare, Days (pp. 23, 33);
  - forward per (expiration, AMSettlement) (p. 22);
  - SPXW europee con regolamento PM (Cboe); chiusure anticipate alle 13:00 il 28/11 e il 24/12/2025 (NYSE).
- **Non verificato**:
  - unità di `rate`, ora determinata dai dati con l'intervallo [2%, 7%] motivato dai comunicati FOMC;
  - `am_set_flag`, non usato;
  - formato di `symbol`, con controllo incrociato;
  - orario numerico della chiusura (16:00);
  - curva nel 2025: il manuale descrive LIBOR/Eurodollar.
  - Il manuale v5.0 potrebbe essere superato.
- **Correzioni rispetto alla versione del mattino**:
  - istante delle quotazioni da 16:00 (assunto) a 15:59 (verificato);
  - regolamento solo da `am_settlement`/`amsettlement`;
  - unità del tasso da "percent" (assunta) a "verify".
- **Codice**:
  - configurazione `configs/spx_oct2025_research.toml`;
  - adapter con filtri di campione contati, verifica della radice da simbolo, controlli C1–C10 e P1–P4 bloccanti, solver di controllo e chiusure anticipate;
  - fixture sintetiche `fixtures/optionmetrics_spx_oct2025/` (288 opzioni).
  - Motore e solver non sono stati modificati.
- **Test**: 26 nuovi in `t1_system/tests/test_spx_research.py`, di cui 13 di fallimento sicuro.
- **Nessun dato reale** è stato richiesto, letto o usato.

## 30. Periodo di ricerca aggiornato ad agosto 2025 (2026-11-17)

- **Decisione**: periodo di osservazione dall'1 al 29/8/2025. La configurazione e le fixture di ottobre (§29) sono sostituite. Il disegno di ricerca non cambia (ENG-19).
- **Fatti dipendenti dal periodo**, verificati su fonti ufficiali:
  - FOMC del 30/7/2025: fed funds mantenuti al 4.25–4.50%. L'intervallo atteso [2%, 7%] resta valido e disgiunto tra lettura percentuale e decimale.
  - Calendario NYSE 2025: chiusure anticipate il 3/7, il 28/11 e il 24/12. Nessuna cade nelle scadenze possibili, dall'8/8 al 27/11/2025.
  - Le date di osservazione sono in ora legale (EDT); le scadenze dopo il 2/11 sono in EST.
- **Fixture sintetiche**: `fixtures/optionmetrics_spx_aug2025/`, 304 opzioni.
  - Osservazioni l'1/8 e il 29/8; scadenze a 6, 7, 90 e 91 giorni.
  - SPX AM e SPXW PM sulla stessa exdate (15/8, 19/9); date fuori periodo e un altro SECID.
  - Gli scenari attesi sono derivati dalle regole del campione.
- **Comando**: codice 3 per input errati; indicazione per ogni controllo fallito; test che nessun identificativo di contratto compaia nell'output.
- **Test**: 1887 passati, anche in ambiente pulito.

## 34. Lettura di Jäckel (2015), Le Floc'h (2016) e Cui–Liu–Yao (2025) (2026-11-21)

- **Fonti**: PDF forniti dalla studentessa, salvati in `papers/pdf/` (`J2015_LetsBeRational__Wilmott2015-75.pdf`, `LF2016_BPVol__SSRN2420757v3.1.pdf`, `CLY2025_DiracDeltaIVBounds__JFM45-11.pdf`). Impronte in `bibliography/pdf_checksums_sha256.txt`. Le due copie Wiley sono scaricate con l'accesso istituzionale: solo studio personale, non ridistribuire.
- **Lettura**: dell'AI, sul testo estratto con PDFKit di macOS. La matematica a due colonne di Cui–Liu–Yao è leggibile solo in parte. Nessuna lettura umana.
- **Esiti**:
  1. **A30 diventa implementabile.** La formula LFK-4 di Le Floc'h (2016), eq. (28) del testo, con β_e = 300·ln 10, riproduce l'esempio di LF2026 App. B (x = −1e−8, c = 1e−16 → v = 1.9952018436169516e−9) entro 1 ulp (1.9952018436169517e−9). Il listato Matlab dell'App. B usa coefficienti, limiti dei rami e β_e diversi, e dà 2.0253e−9: fa fede il testo, non il listato.
  2. **A31 e Q20 restano aperti.** Jäckel (2015) descrive i quattro regimi del valutatore di Black, ma rimanda al codice di riferimento per i coefficienti delle espansioni (regimi I e II). Il valutatore usato dal polish è quindi documentato solo nel codice, non in un paper. Il nostro `t1_lbr` riproduce il codice 2013–2014 tramite il port Python.
  3. **Supporto per C1 (Q4).** Jäckel, eq. (6.18): vicino a b_max l'accuratezza della IV è limitata dal condizionamento, ~ b_max/(b_max − β)·eps, ed è "insormontabile". È coerente con un criterio relativo al condizionamento come C1. Non è un criterio accademico approvato.
  4. **Provenienza delle griglie CLY.** CLY-3D, CLY-20 e CLY-80 **non compaiono** in Cui–Liu–Yao (2025). I loro esperimenti usano un dataset con σ = 0.2, uno di 2 604 opzioni SPY (5/10/2023) e una griglia (k, c) di 3 090 780 punti. L'unica fonte delle griglie è LF2026 App. A.1 ("comparison script").
  5. **Discrepanza nel nostro benchmark.** La nostra CLY-3D (60 454 casi) non applica il filtro "prezzo > 1e−20" di LF2026. Ricalcolato dai risultati salvati (`cases.parquet`, senza rieseguire il benchmark): con il filtro restano 51 323 casi, contro i 51 321 del paper. Sul sottoinsieme filtrato:
     - production e lbr: C1 100%;
     - thiophene_core: 99.42%; newton_log: 99.49%; brent: 99.75%.
     - L'unico caso `FAILED` di lbr (c ≈ 3.9e−308, al limite di underflow del double) è tra i casi in più: **non** appartiene al dataset di LF2026.
- **Correzioni applicate il 2026-11-21**: `BENCH_REPORT.md` (nota in testa più `ADDENDUM_2026-11-21.md`), `grids.py` (filtro CLY-3D; i casi esclusi diventano `EXTRA-CLY3D-tail`), `run_bench.py` (cartella di output con la data del giorno), `docs/T1_CONCLUSION_DRAFT.md`, `docs/T1_FINAL_REPORT.md`, `docs/T1_DECISIONS.md` (ENG-1), `OPEN_QUESTIONS.md` (Q4, Q20), le specifiche (A30, A31), la nota LF2026, il confronto fra metodi, `RESEARCH_PRIORITIES.md`, il README di `t1_core` e i due documenti Word. Il codice di `t1_core` non è stato toccato: il ramo di Bachelier resta da implementare.
- **Matrici**: i tre lavori sono stati promossi in `Literature_Matrix`, in entrambi i file. Le colonne in `Paper_Task_Map` e il `Change_Log` sono aggiornati.

## 35. Ramo microscopico di Bachelier implementato; test e benchmark rieseguiti (2026-11-21)

- **Codice.**
  - Nuovo `t1_core/bachelier_micro.py`: LF2026 App. B.1, coda profonda più seed LFK-4 di Le Floc'h (2016) più 2 correzioni di Newton.
  - Collegato in `iterations.solve_normalized`, `api.implied_volatility` e nel motore di produzione (prima Bachelier, poi residuo, poi LBR come riserva).
  - Stati nuovi: `MICRO_ATM` (normalizzazione), `OK_MICRO_ATM_BACHELIER`. `OUT_OF_SCOPE_MICRO_ATM` non esiste più.
  - Versione del motore `t1_system 1.1.0`. DV1 chiusa; nuova DV9 (ENG-21).
- **Scelta numerica (DV9).** La forma letterale di 1/a − R(a) perde circa 2 cifre. Con la frazione continua di Laplace l'errore massimo su a ∈ [0.1, 38] è di 12 eps nel test e di circa 10 eps nella verifica su 400 punti.
  - Sull'esempio RC04 il paper dichiara 5.0e-15 di errore del proprio ramo, sopra la soglia C1. Il nostro: 1 ulp (9.155604419747138e−16 contro il riferimento 9.155604419747139e−16).
- **Test.** `t1_core/tests/test_bachelier_micro.py` (118 test, contro mpmath):
  - rapporto di Mills, LFK-4 contro l'inversa esatta di Bachelier, vega dell'espansione;
  - RC04 e RC05 ai valori pubblicati;
  - 96 punti (x ∈ [−1e−8, 0], c ∈ [1e−300, 1e−6]) entro 4 eps dalla radice esatta (misurato ≤ 2 eps).
  - Aggiornati i test che si aspettavano `OUT_OF_SCOPE`. A livello di quotazione si confronta con la radice esatta dell'input effettivo, perché ricostruendo x da K = e^{−x} si sposta x di 1 ulp assoluto.
  - Totale: **2016 test superati**.
- **Benchmark rieseguito**: `t1_system/bench/results/2026-11-21/` (77 564 casi, 46.7 s). Nuovo default della cartella di output: la data del giorno.
  - CLY-3D: 51 323 casi; production, thiophene_plus e lbr al 100% di C1; thiophene_core al 99.42%.
  - `EXTRA-CLY3D-tail`: 9 131 casi; unico `FAILED` di lbr.
  - EXTRA-microATM: thiophene_core e production al 100%, max 0.79 ulp (prima thiophene_core era `OUT_OF_SCOPE`); lbr 1.72 ulp.
  - Gli altri dataset sono invariati rispetto al 2026-11-16.
- **Dati di mercato.** Il dominio microscopico è impossibile per SPX con scadenze da 7 a 90 giorni.

## 37. Codice originale di Let's Be Rational: confronto strutturale con la traduzione Python (2026-11-22)

- **Fonte.** Codice di riferimento C++ di P. Jäckel, scaricato dalla studentessa da www.jaeckel.org (`LetsBeRational.7z`, "nominal revision 1520, dated 2024-02-16"). SHA-256 dell'archivio: `da2f6870b213e04ef35b4d309269ee5ce12be5830d9733e5f29542bf7b652470`. Copia in `papers/code/LetsBeRational.7z`; estratto in `papers/code/LetsBeRational_r1520/`. Licenza: uso, copia e distribuzione libera, conservando la nota di copyright (README.txt). Nessun file binario contenuto nell'archivio è stato eseguito; i sorgenti sono stati compilati il 2026-11-22 (§38).
- **Esito principale: sono due versioni diverse dell'algoritmo.**
  - `t1_lbr` usa `py_lets_be_rational` 1.1.2, che riproduce la versione **2013–2014**: costante delle regioni η = −10 (`asymptotic_expansion_accuracy_threshold = -10`), quattro regioni del valutatore di prezzo (espansione asintotica, espansione in t piccolo, erfcx, norm_cdf).
  - La revisione 1520 è la versione **2024**: η = −13 (la vecchia η = −10 resta solo sotto l'opzione di compilazione `USE_ORIGINAL_REGION_DEFINITIONS`), tre regioni (le vecchie III e IV unite), approssimazioni razionali minimax per Y'(h), per 1 − erfcx e per b_l, b_u, nuova Φ⁻¹ ("PJ-2024-Inverse-Normal"), gestione rivista di underflow e overflow (dicembre 2023), soluzione dedicata per x = 0. Il README dichiara una migliore accuratezza in alcune zone (circa 1E-13 → 1E-14 relativo) e circa il 30% di velocità in più.
- **Conseguenze.**
  - **Il confronto riga per riga port ↔ originale 2013–2014 resta non fatto.** L'archivio contiene solo la versione 2024, e il codice 2013–2014 non è disponibile.
  - **Il polish non è identico a quello di LF2026.** LF2026 App. C usa le regioni di Jäckel con η = −13, cioè la versione 2024. Il nostro polish (`t1_system/engine/production.py`, `_polish`) valuta il prezzo con il port 2013–2014 (η = −10). Il risultato è già al 100% su C1 sui dati reali e sul benchmark, quindi la differenza riguarda la **fedeltà di riproduzione di ThiopheneIV+**, non l'accuratezza misurata.
  - **Ipotesi sui casi estremi di LBR** (1 `FAILED` in `EXTRA-CLY3D-tail`, C2 al 70% su `EXTRA-saturation`): che dipendessero dalla versione 2014. **Smentita** il 2026-11-22 (§38): con la revisione 1520 restano identici.
- **Seguito (2026-11-22, autorizzato dalla studentessa):** la revisione 1520 è stata compilata e adottata nel motore. Vedi §38.

## 38. Adozione del codice di Jäckel revisione 1520; test e benchmark rieseguiti (2026-11-22)

- **Autorizzazione.** La studentessa ha autorizzato la compilazione e l'esecuzione del codice scaricato e la modifica del codice del progetto (ENG-22).
- **Compilazione.** `t1_lbr/build_r1520.sh` (clang 21, arm64): sorgenti originali non modificati, senza `-Ofast`. Funzioni usate: `NormalisedBlack`, `NormalisedImpliedBlackVolatility`, `NormalisedVega`.
- **Controlli preliminari.** Su punti di prova il prezzo coincide con mpmath entro 4e-15 relativo (spesso meglio del port 2014, per esempio 2.4e-16 contro 3.2e-15 a x = −1, s = 0.3); l'inversione restituisce s entro 1 ulp.
- **Test.** 111 nuovi test in `t1_lbr/tests/test_r1520.py` (36 saltati, con prezzo sotto 1e-290). Suite completa: **2 127 superati**, 36 saltati.
- **Benchmark** `t1_system/bench/results/2026-11-22` (77 564 casi, 42.7 s):
  - C1 invariato per tutti i solver; production, thiophene_plus e lbr al 100% sui dataset di LF2026;
  - errore massimo di production: Market 15.7 → 6.77 ulp, Corners-nearATM 4.01 → 1.00, CLY-3D 8.83 → 7.26, EXTRA-shortT 3.01 → 1.31; Stress invariato (17);
  - lbr: stesso `FAILED` in `EXTRA-CLY3D-tail` (limite β ≤ DBL_MIN dell'interfaccia) e stesso C2 al 70% su `EXTRA-saturation`;
  - tempi: lbr circa 1 µs (C++), production circa 18 µs (Python): **non confrontabili**.


## 40. Task 2: fonti scaricate e lette (2026-12-02)

- **Fonti** (PDF e sorgente LaTeX da arXiv, scaricati dall'assistente su istruzione della studentessa; impronte in `bibliography/t2_checksums_sha256.txt`):
  - M2023 arXiv:2209.00406v1; MM2023 arXiv:2306.16346v1; M2022 arXiv:2204.00312v1. I PDF coincidono con quelli già nel progetto (stesse impronte).
  - Aggiunte: GJ2014 arXiv:1204.0646 (il PDF scaricato è la **v4**, 21/3/2013; file rinominato di conseguenza); CRW2020 arXiv:2008.09454v1. Identità controllata dalla pagina abs (titolo) e dall'intestazione del PDF (autori, versione).
- **Lette**: M2023 §1–4 (definizioni, Remark 2.1, 2.4, Lemma 3.1, 4.1, Prop. 4.2, 5.1); MM2023 §3.1.1, §6.3, §6.4; M2022 §2.1, §5; GJ2014 §1–2 (Lemma 2.1, 2.2), §4 (Def. 4.1, Thm 4.1, 4.2, Example 4.1, 4.2); CRW2020 §2 (eq. (3), (5), Def. 1–2, Prop. 1–2, Table 1).
- **Non lette** (usate solo come enunciate dalle fonti sopra): Fukasawa 2012, Roper 2010, Corbetta et al. 2019, Cousot 2004/2007, Hendriks–Martini 2019. Il preprint di Roper all'URL della bibliografia di M2023 restituisce HTTP 500.
- **Controllo delle citazioni**: tutte le 17 frasi citate in `method_specs/T2_COORDINATES_GRID_SPEC.md` trovate nel testo del PDF alla pagina indicata (`t2_grid.assistant.check_citations`). Due pagine corrette durante il controllo (M2023 "Thanks to a result of Fukasawa" è a p. 1; M2022 "the implied volatility on maturities" è a p. 17).
- **Correzione della literature matrix (non modificata)**: la nota "IM paper uses a 17-point delta grid" è giusta (MM2023 §6.3 p. 26); la stessa matrice non riporta σ_ref = 0.1, né che la spaziatura dei 17 punti non è specificata.

## 41. Task 2: implementazione e validazione sintetica (2026-12-02)

- **Codice**: `t2_grid/` (coordinate, forward, smile, griglia, arbitraggio, pipeline, dati sintetici, CLI, assistente). Il motore T1 non è modificato; il metodo di parità di T1 è riusato invariato (test di identità).
- **Test**: `t2_grid/tests/test_t2.py`, 33 superati (riferimenti mpmath a 40 cifre, formule chiuse, superfici SSVI esatte). Suite T1 invariata: 2 134 superati, 36 saltati.
- **Benchmark**: `t2_grid/bench/results/2026-12-02/` (E1–E6, 10 semi, 30.6 s). Risultati e decisioni in `docs/T2_DECISIONS.md` e `docs/T2_REPORT.md`.
- **Condizioni delle superfici sintetiche**: Thm 4.1 e 4.2 di GJ2014 verificati numericamente sull'intervallo di θ usato (7–90 giorni), non per ogni θ > 0.
- **Assistente**: corpus T2 (348 passaggi, 312 con pagina per corrispondenza testuale), contesto CAG T2 di 457 421 caratteri; recupero BM25 delle ancore su 16 domande: 56% nei primi 6. Valutazione delle risposte non eseguita.
- **Dati reali**: non eseguiti dall'assistente (licenza). Comandi in `docs/T2_REAL_DATA_RUNBOOK.md`.
- **Revisione umana**: non ancora registrata per T2.

## 44. Task 2: confronto empirico tra k e delta (2026-12-03)

- **Codice aggiunto**:
  - interpolazione in delta (`linear_iv_delta`, `linear_w_delta`; ritorno a k con M2023 Lemma 3.1);
  - nodi alla delta di mercato (`--coordinate delta_market`);
  - leave-one-out sulle quotazioni (`pipeline.leave_one_out`);
  - comando `compare-coordinates`.
- **Test**: 38 superati (5 nuovi).
- **Benchmark**: `t2_grid/bench/results/2026-12-03/` (E1–E8, 50 s). Esiti in `docs/T2_DECISIONS.md` T2-D9 e T2-D10.
- **Dati reali**: `compare-coordinates` da eseguire in locale.

## 46. Task 2: valutazione cieca delle architetture dell'assistente (2026-12-07)

- **Dataset.** `ai_evaluation/t2_eval/build_dataset_t2.py`: 25 domande, ancore verificate sul testo del PDF.
- **Esecuzione.**
  - risposte: 8 sottoagenti, cioè 4 architetture × 2 metà, in cartelle isolate; nei log di accesso nessuna lettura fuori dalla cartella;
  - punteggi: 4 valutatori ciechi, uno per gruppo di domande;
  - aggregazione: `harness.py analyze`.
- **Risultati** (`RESULTS.md`, `results.json`):

| Architettura | Primario | IC 95% |
|---|---|---|
| direct | 1.000 | — |
| RAG | 1.000 | — |
| CAG | 0.992 | [0.976, 1.000] |
| KAG | 0.958 | [0.900, 1.000] |

  - nessun errore grave; strumento esatto 12/12.
- **Controllato a mano.**
  - **Citazioni non trovate dal verificatore automatico.** Quasi tutte erano falsi positivi: testo tra virgolette su più righe, nomi di campi e numeri dello strumento. Dopo il filtro restano:
    - titoli abbreviati con "…" e una citazione con un taglio "…";
    - 2 traduzioni messe tra virgolette (RAG);
    - nessuna citazione inventata.
  - **Dubbi segnalati dai valutatori sulle risposte di riferimento.**
    - D13: le formule sono tra p. 16 e p. 17; tutte e due accettabili.
    - D10: il paper scrive C_0 = F; con la normalizzazione c = C/(DF) il punto corrisponde a D F. È un'imprecisione del paper, non della risposta.
- **Da verificare dall'autrice.** I punteggi dei valutatori sono in `runs/2026-12-07/SCORES_batch_*.json` e in `SCORING_NOTES_batch_*.md`.
