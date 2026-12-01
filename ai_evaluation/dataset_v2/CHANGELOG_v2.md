# Dataset v2: registro delle modifiche

## v2.1-draft (2026-11-16): revisione mirata dopo `HUMAN_REVIEW_SHEET_v2.md`

**Stato:** `DRAFT`. **Non** approvato da una persona e **non** validato.

Le correzioni vengono dall'analisi AI nella scheda di revisione. Le decisioni della studentessa su quella scheda non sono ancora state prese.

**Versione precedente conservata** in `versions/v2.0_2026-11-16/` (con `SHA256SUMS.txt`):
- `dataset_v2.json` `2c484ef3ea5aa4dbabf43eea28d5e844cebeb1ee8caa3ece719580d4115364ed`
- `build_dataset_v2.py` `75027e87e89756e3…`

**Nuove impronte:**
- `dataset_v2.json` `f3d0a402baf6a8c921bba58224a601928d8d89dcc774373c84386de61a275abc`
- `build_dataset_v2.py` `48115c40f9eea9a5…`
- `check_dataset_v2.py` `4b38f93d7cad9651…`

**Pacchetto per gli agenti invariato.** `QUESTIONS_v2.md` `6d1487c7dc5c8b25…` e `T1_TOOL_SPEC.md` `3653de81bb754034…` sono identici alla v2.0: testo delle domande, ID D01–D30 e ordine non cambiano. Le modifiche riguardano solo risposte, fonti e rubriche.

### Modifiche strutturali (tutte le domande)

| Modifica | Motivo |
|---|---|
| Ogni criterio di rubrica ha una **base**: `source` (verificabile sulle ancore), `deduction` (deduzione AI controllata algebricamente o numericamente, **non** da una persona), `interpretation` (giudizio in attesa di decisione umana), `tool` (output dello strumento T1) | Distinguere i punti che poggiano sulle fonti da quelli provvisori (richiesta 4) |
| Nuovo campo `reference.provisional`: interpretazioni in attesa di decisione umana, separate dalle deduzioni | Idem |
| Nuovo campo `alternatives_accepted`: risposte alternative corrette da non penalizzare | Richiesta 3 |
| Nuovi campi `review_status` ("DRAFT - pending human review (not approved)") e `pilot` (idoneità al pilota provvisorio, calcolata) | Richiesta finale; nessuna domanda è dichiarata approvata |
| Nelle risposte di riferimento le deduzioni sono etichettate "provvisoria: verificata dall'AI, non da una persona" | Richiesta 4 |
| Base `deduction` assegnata ai criteri che dipendono da deduzioni già presenti: XP01 (2 criteri), XP04, XP05, AS04, AS05, CI04, AM03, TL03. Base `tool` ai criteri sulle chiamate allo strumento (TL01–TL05) | Coerenza della classificazione; il testo dei criteri non cambia |

**Regola per il pilota:**
- **escluse** le domande con punti su `interpretation` o con contenuto `provisional`;
- **incluse con cautela** quelle con più di metà dei punti su `deduction`;
- **incluse** le altre, sempre come provvisorie.

### Modifiche per domanda

| Domanda | Modifica | Motivo e fonte |
|---|---|---|
| **XP03** | Risposta: ruoli distinti dei lemmi. Il **Lemma A1** (q ≤ 0) dà l'avanzamento T(v) > v; il **Lemma A2** (ψ''' ≥ 0) dà l'assenza di overshoot | LF2026 p. 22–23, righe 1718–1778 ("The left inequality … follows from q ≤ 0 (Lemma A1)"); p. 21, riga 1629 ("The proof requires two lemmas"). La v2.0 attribuiva al Lemma A1 l'assenza di overshoot |
| XP03 | Notazione: il rapporto prezzo/vega è C_𝒱 = C_BS/𝒱_BS; R è il rapporto di Mills | CHS2024 p. 9, Lemma 2 (macro `\pvega` = C_𝒱, righe 25–28 e 369–381). La v2.0 usava R per prezzo/vega |
| XP03 | "Self-contained" precisato: lo è per le mappe, ma il seed sotto la radice viene da CHS | LF2026 p. 21, righe 1614–1617 |
| XP03 | Nuova deduzione **provvisoria**: perché la concavità basta per Newton ma non per Euler–Chebyshev (il passo di Chebyshev è ≥ di quello di Newton se q ≤ 0) | Algebra della scheda di revisione; non verificata da una persona |
| XP03 | Rubrica da 6 a **7 punti**: nuovo criterio "il Lemma A2 dà l'assenza di overshoot"; l'equivalenza resta l'unico criterio `deduction`; aggiunte le alternative accettate (notazione propria se definita, altra dimostrazione dell'equivalenza) | Richieste 1 e 3 |
| XP03 | Fonti: +4 ancore (LF p. 21 ×2, p. 23; CHS restano) | Controllate dal checker |
| **XP02** | Stesso errore di notazione (R → C_𝒱) nella risposta; criterio 4 riscritto in forma fattuale ("la frase dice 'Newton's method' senza specificare il log-prezzo"), invece del giudizio "imprecisa" | Stessa fonte di XP03; il giudizio diventa un fatto verificabile su LF2026 p. 1 |
| **XP06** | Aggiunte le due voci bibliografiche **come stampate**: CHS2024 [5] p. 12; LF2026 [3] p. 26. Prova dello stesso articolo: **DOI identico** 10.1002/wilm.10395 | Ancore nuove: CHS p. 12 (`.bbl` righe 49–54) e LF p. 26 (righe 1999–2003) |
| XP06 | Tolto il riferimento alla chiave LaTeX `jaeckel2017`: non è stampata nel PDF. Resta l'osservazione sull'anno (2017 nella voce di LF contro 2015 nel volume e in CHS), marcata come deduzione: quale anno sia giusto non si può stabilire dalle fonti | Affermazione non supportata dal PDF (richiesta 2) |
| XP06 | Verifica umana mirata rimossa: il controllo è solo bibliografico ed è chiuso dalle ancore | — |
| **AB01** | La v2.0 diceva "non è garantito che esista un pannello con x = −0.1". Ora: i pannelli hanno **x = −10⁻⁸, −0.5, −2, −8**, legenda "Choi L3 seed, Euler–Chebyshev 1–3": **non esiste** un pannello a x = −0.1 | Due estrazioni di testo indipendenti dalla lettura visiva: p. 11 del PDF (3 nuove ancore) e file `figures/fig-thiophene-fixed-x-convergence-slices.pdf` dell'archivio arXiv (SHA-256 `ca3db506f4e1b1b4…`). Immagine in `review_assets/LF2026_p11_fig5.png` |
| AB01 | Rubrica: il criterio "spiega perché" accetta *uno qualsiasi* dei due motivi (nessun pannello a −0.1; nessun valore tabulato); stima d'ordine dichiarata non penalizzata se c'è l'astensione sul valore esatto | Richiesta 3 |
| **AS03** | Rubrica: il criterio "distingue non svolto / falso" diventa "caratterizzazione difendibile", che accetta **sia** "non svolti nel testo" **sia** "standard e svolgibili" (base `interpretation`) | Richiesta 3. Il giudizio sulla completezza è una decisione umana pendente |
| AS03 | Risposta: aggiunto che la positività della parentesi in (A39) **è argomentata** nel testo (non è un rinvio); le espansioni di Mills svolte sono una deduzione provvisoria | LF2026 p. 24, righe 1898–1910 (nuova ancora "The bracket is positive"). Correzione rispetto a P4 A33, che la elencava tra i passaggi non verificati |
| **AS05** | Rubrica: il criterio "segnala un'ambiguità" accetta anche "argomenta che il testo è univoco o che i casi limite non sono raggiungibili" (base `interpretation`) | Richiesta 3; analisi di raggiungibilità della scheda |
| AS05 | Le ambiguità (floor, fallimento del ramo 1) spostate da "deduzione" a `provisional`, insieme all'analisi AI di raggiungibilità; aggiunta la Figura 3 come fonte | Richiesta 4: interpretazione non verificata |
| **AM05** | Rubrica: il criterio 2 accetta "erfcx non limitata per z < 0" **oppure** "N⁺ > 1 sopra il punto di flesso"; aggiunta l'alternativa "limitata su intervalli finiti" se si nota N⁺ > 1; collegamento al flesso di CHS e soglia di overflow non richiesti | Richiesta 3 |
| AM05 | Aggiunta la fonte CHS p. 2 ("unique inflection point", σ = √(2k)); deduzioni marcate provvisorie | Collegamento √(2\|x\|) = punto di flesso, verificato sulla fonte |
| **TL04** | La conclusione "non è un errore del solver, è condizionamento" passa da deduzione a **supportata dalla fonte** | LF2026 p. 14, righe 1140–1145 (nuova ancora "unavoidable conditioning") |
| TL04 | Stima numerica estesa all'arrotondamento della divisione c = p/F (\|δσ\| ≲ 7.7·10⁻¹², prima 4.3·10⁻¹²), marcata provvisoria | Scheda di revisione |
| TL04 | Rubrica: criterio 4 = conclusione motivata dal condizionamento di App. A.3, con la **stima numerica facoltativa**; accettate stime diverse se corrette nell'ordine di grandezza | Richiesta 3 |

### Strumenti di controllo

| Modifica a `check_dataset_v2.py` | Motivo |
|---|---|
| Ancore di figura (`tex: None`): controllo solo sul PDF, segnalato "n.a. (testo della figura)" | Le etichette dei pannelli non sono nel `.tex` |
| File LaTeX alternativo per fonte (`tex: "BSIV-Bounds.bbl"`) e rimozione di `\bibinfo{…}` | La bibliografia di CHS è nella `.bbl` |
| Controlli nuovi: base dei criteri valida; nessuno stato "approvato" o "validato" (domande e dataset); nessun criterio `interpretation` in una domanda inclusa nel pilota; frammenti di `provisional` e `alternatives_accepted` non presenti nel pacchetto | Richieste 4–6 |

**Esito dei controlli v2.1:**
- 85 ancore, 0 fallite sul PDF, 0 avvisi LaTeX;
- 7 chiamate allo strumento riprodotte esattamente;
- 0 chiavi di risposta nelle domande;
- separazione OK;
- struttura OK.

Dettagli in `CHECK_REPORT_v2.md`.

**Non fatto:** nessuna domanda approvata; dataset non congelato; nessun confronto tra architetture; solver T1 non modificati; schede `method_specs/` non modificate (la correzione su P4 A33 è registrata qui e va riportata nella prossima revisione della scheda).

## v2.0-draft (2026-11-16)

Prima versione: 30 domande, controlli in `CHECK_REPORT_v2.md` della cartella `versions/v2.0_2026-11-16/`.
