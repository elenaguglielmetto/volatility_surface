# T1: decisioni ingegneristiche (2026-11-16)

Sono decisioni del responsabile tecnico (AI), prese su mandato della studentessa del 2026-11-16 ("prendere decisioni ingegneristiche difendibili, registrarle, non fermarsi").

- Sono **provvisorie** sul piano accademico: Q4, A41 e Q20 restano aperte per il professore (`research_questions/OPEN_QUESTIONS.md`).
- La versione di ricerca ThiopheneIV-core (`t1_core/`) e le baseline (`t1_baselines/`) **non sono state modificate** e restano riproducibili.

### ENG-1 — Dominio microscopico ATM risolto con Let's Be Rational nel solver di produzione
- **Problema.** LF2026 App. B.1 tratta c ≤ 1e-6, |x| ≤ 1e-8 con un ramo di Bachelier il cui seed razionale è in un lavoro non disponibile (P4 A30; DV1 in `t1_core`).
- **Decisione.** In produzione questo dominio si risolve con Let's Be Rational (Jäckel), che lo copre. `t1_core` resta invariato e restituisce OUT_OF_SCOPE.
- **Evidenza.** Benchmark EXTRA-microATM: C1 100%, errore massimo 1.7 ulp (`t1_system/bench/results/2026-11-16`).
- **Aggiornamento 2026-11-21.** La fonte mancante (Le Floc'h 2016, SSRN 2420757 v3.1) è ora in `papers/pdf/`.
  - La sua formula LFK-4 (eq. 28 del testo, β_e = 300·ln 10) riproduce l'esempio di LF2026 App. B entro 1 ulp. Il listato Matlab del paper invece no.
  - Il ramo è stato implementato lo stesso giorno: vedi **ENG-21**, che aggiorna questa decisione.

### ENG-2 — Polish di Newton sul prezzo di Jäckel per c ≤ 1/2 (risoluzione ingegneristica di Q20 e A41)
- **Problema.** Senza polish, l'errore di ThiopheneIV-core near-ATM è dominato dalla cancellazione N⁺−N⁻ della formula erfcx (DV8) e dal troncamento dopo 3 passi (A41).
- **Decisione.** Un passo di Newton sul prezzo normalizzato calcolato con il valutatore di Jäckel. È accettato solo se riduce il residuo, e si applica solo per c ≤ 1/2. È l'analogo di ThiopheneIV+ (LF2026 §3.4, App. C); per c > 1/2 si resta sull'obiettivo complementare, come nel paper.
- **Evidenza.** Dataset del paper: errore massimo 17 ulp contro v* (ThiopheneIV-core: 786), C1 100%.
- **Aperto per il professore.** Se il prezzo di riferimento del sistema debba essere quello di Jäckel (Q20).

### ENG-3 — Verifica all'indietro con tolleranza 64·eps·max(1, |ln c|)
- **Decisione.** Il residuo relativo di prezzo è calcolato con il valutatore di Jäckel per c ≤ 1/2 (oppure ln c con erfcx se β = c·e^{x/2} è vicino all'underflow) e con ln(1−c) via erfcx per c > 1/2.
- **Motivo del fattore |ln c|.** Qualsiasi valutatore di c = exp(ln c) ha un errore relativo proprio di circa eps·|ln c|. Con una soglia fissa, risultati esatti (errore vero ~1e-17) venivano segnalati come inaccurati a ln c ≈ −460 (misura del 2026-11-16).

### ENG-4 — Ordine dei fallback: LBR, poi Brent; si sceglie il candidato con residuo minore
- **Decisione.** Il fallback scatta solo se ThiopheneIV-core si ferma per una protezione DV6 oppure se il residuo supera la tolleranza.
- **Esiti.** Se nessun candidato rispetta la tolleranza, lo stato è ACCURACY_WARNING con la migliore stima: mai un OK falso.
- **Evidenza.** Nel benchmark (77.564 casi) i fallback non sono mai stati necessari; sono verificati con test a guasti iniettati (`t1_system/tests/test_engine.py`).

### ENG-5 — Stima dell'errore in avanti κ·ρ
- **Decisione.** L'output riporta `est_rel_iv_error` = κ·ρ, con κ = |d ln v / d ln c|. È una stima al primo ordine, non un limite garantito, ed è conservativa perché ρ include il rumore del valutatore.

### ENG-6 — Criteri di accuratezza (risoluzione ingegneristica di Q4)
- **C1 (numerico).** E_iv ≤ 16·eps·max(1, κ_c): l'errore non è peggiore di quello prodotto da una perturbazione di 16 ulp relativi del prezzo di input.
- **C2 (mercato).** E_iv ≤ 1e-10.
- **Metriche riportate in più.** Residuo all'indietro, errore contro la volatilità generatrice (metrica di LF2026 Table 4) e condizionamento.
- **Taratura.** Le soglie sono state fissate prima del benchmark completo.
- **Aperto per il professore.** Quali criteri adottare nella tesi (Q4).

### ENG-7 — Let's Be Rational tramite il port Python `py_lets_be_rational` 1.1.2
- **Vincoli.** Il codice C++ originale (jaeckel.org) non era raggiungibile da questo ambiente (DNS) e non c'è un compilatore (strumenti Xcode assenti).
- **Decisione.** Uso il port MIT del codice di Jäckel 2013–2014 e le sue due dipendenze, scaricati da PyPI con SHA-256 verificato e codice letto prima dell'uso (`t1_lbr/_vendor/PROVENANCE.txt`).
- **Limite.** Non c'è un confronto riga per riga con l'originale. L'accuratezza è verificata contro mpmath.
- **Limite noto di dominio.** β = c·e^{x/2} va in underflow per x ≈ −720 con c minuscolo; lì si usa ThiopheneIV.

### ENG-8 — Convenzioni della pipeline di mercato
- **Prezzi.** Premio scontato per unità di sottostante.
- **Tempo e tassi.** T in ACT/365F tra istanti UTC; tassi continui; D = e^{−rT}.
- **Forward.** Dato, oppure dal cost-of-carry, oppure stimato dalla put-call parity (mediana su coppie vicine all'ATM).
- **Selezione.** Solo la gamba OTM quando ci sono entrambe.
- **Modello.** **Solo esercizio europeo**: americane o sconosciute danno MODEL_INCOMPATIBLE.
- **Intervalli.** Intervallo IV denaro/lettera; un bid nullo dà il limite inferiore 0.
- **Aperto per il professore.** Quale sottostante usare e da dove prendere forward e sconto (Q1, Q2).

### ENG-9 — Espansione della query RAG italiano → inglese con glossario deterministico
- **Motivo.** Le fonti sono in inglese e le domande spesso in italiano.
- **Evidenza.** La recall@8 dei passaggi di riferimento sulle 28 domande valutabili passa dal 27% al 41%.
- **Bias dichiarato.** Il glossario è stato scritto dall'AI conoscendo le domande del dataset: c'è un possibile bias ottimistico sul recupero iniziale. Nella valutazione l'agente RAG formula comunque ricerche proprie.

### ENG-10 — Backend del modello dietro un adattatore; valutazione con sottoagenti
- **Stato dell'ambiente.** La CLI di Claude Code non è autenticata (verificato) e non ci sono SDK né API key.
- **Codice consegnato.** Backend CLI e API pronti ma non eseguiti, più un backend offline che restituisce solo prove e risultati reali dello strumento.
- **Valutazione.** Eseguita con sottoagenti Claude della sessione (stesso modello per tutte le architetture), con il contesto di ogni architettura prodotto dal nostro codice.
- **CAG.** Implementato come contesto fisso. L'uso della cache del provider **non è verificabile** senza i contatori della CLI o dell'API.

### ENG-11 — KAG su grafo esplicito e modalità "paper"
- **Costruzione.** Il grafo (networkx) è costruito automaticamente da corpus, schede, deviazioni, domande, decisioni, codice (AST) e test (AST).
- **Separazione.** Prove testuali, affermazioni, deduzioni AI, ambiguità e implementazione sono restituite in strati separati.
- **Valutazione.** Si usa la modalità "paper": solo prove verbatim delle fonti e metadati, senza deduzioni né decisioni di progetto, per non dare al KAG informazioni che le altre architetture non hanno.
- **Limite.** La struttura del grafo, cioè quali affermazioni e collegamenti esistono, viene dalle schede curate dal progetto.

### ENG-12 — Architettura di default dell'assistente: CAG (2026-11-17)
- **Problema.** Serve un'architettura di default per `t1.py ask`.
- **Decisione.** CAG: contesto fisso con il testo completo di LF2026 e CHS2024, più lo strumento T1 vincolato e le verifiche. RAG e KAG restano disponibili come opzioni.
- **Evidenza.** `ai_evaluation/arch_eval_v1/RESULTS.md`, valutazione cieca su 27 domande:
  - direct 0.977; CAG 0.956; RAG 0.936; KAG 0.873;
  - solo KAG è distinguibile dalla migliore;
  - CAG costa il 25% di token in meno di direct e circa metà del tempo;
  - direct non è una modalità di produzione.
- **Limiti.** Valutazione automatica; un solo run; cache CAG non verificata; dettagli in `docs/T1_AI_ARCHITECTURE.md`. Da rivalutare con un backend autenticato e con valutazione umana.

### ENG-13 — Adapter OptionMetrics IvyDB US: semantiche non verificate solo come parametri espliciti (2026-11-17)
- **Problema.** Sono verificati i nomi dei campi WRDS, lo strike ×1000 e il tasso continuo. Non sono verificati: codici AM/PM, codici di esercizio, unità di rate, orari, prezzi per unità, exdate di sabato.
- **Decisione.**
  - Ogni semantica non verificata è una chiave di `configs/optionmetrics_default.toml`, marcata `[DA CONFERMARE]`, con un default motivato.
  - I casi incoerenti producono flag espliciti, mai correzioni silenziose.
  - Colonne obbligatorie assenti → errore.
  - Il comando CLI stampa solo aggregati, per non esporre dati in licenza.
- **Evidenza.** 43 test su fixture sintetiche con le colonne esatte (`t1_system/tests/test_optionmetrics.py`). Dettagli in `docs/T1_OPTIONMETRICS.md`.

### ENG-14 — Sconto dalla curva zero OptionMetrics
- **Decisione.**
  - D = exp(−r·T), con T in ACT/365F tra istanti UTC (lo stesso T della formula di Black).
  - r è interpolato **linearmente nel tasso continuo** in t = T·365 giorni.
  - Prima del primo nodo: piatto con `CURVE_EXTRAPOLATED_SHORT`. Oltre l'ultimo nodo: vietato (`CURVE_OUT_OF_RANGE`).
  - Validazione rigorosa per data: giorni interi positivi; nodi duplicati solo se coerenti; tasso convertito dentro [−5%, 25%].
- **Motivo.** Un solo orologio per sconto e volatilità. L'interpolazione lineare è semplice e verificabile. L'estrapolazione lunga non ha una base nella curva. Le unità sbagliate vengono rifiutate in modo visibile.
- **Da confermare.** Unità percentuale e giorni di calendario. OptionMetrics usa convenzioni proprie: differenze con `impl_volatility` sono attese e sono misurate da `om_iv_diff_mid`.

### ENG-15 — Forward dalla tabella Forward Price, join stretto con regolamento AM/PM
- **Decisione.**
  - Il forward viene dalla tabella Forward Price, unito su (secid, date, exdate = expiration, regolamento), con regolamento noto e coerente su entrambe le righe.
  - `forward_price` della tabella opzioni è usato solo come controllo (`FORWARD_MISMATCH_OPTION_TABLE`). Diventa un fallback solo se configurato (`FORWARD_FROM_OPTION_TABLE`).
- **Motivo.** Contratti AM e PM con la stessa exdate hanno scadenze e forward diversi: non vanno mai combinati.

### ENG-16 — Orari ed exdate di sabato (provvisori)
- **Decisione.**
  - Quotazioni alle 16:00 America/New_York.
  - Scadenza alle 09:30 per i contratti AM e alle 16:00 per i PM, nel giorno di exdate.
  - Exdate di sabato → venerdì precedente, con flag.
  - Tutto è configurabile.
- **Da confermare** sulla documentazione IvyDB e sul primo estratto (checklist in `docs/T1_OPTIONMETRICS.md` §5).

### ENG-17 — Configurazione di ricerca iniziale: SPX, SPXW PM, 7–90 giorni (2026-11-17; periodo aggiornato da ENG-19)
- **Decisione della studentessa.** Sono scelte di ricerca difendibili, non in attesa di approvazione:
  - SPX (SECID 108105), solo europee;
  - campione omogeneo SPXW con regolamento PM, identificato da simbolo verificato e `am_settlement`;
  - date di osservazione dall'1 al 31/10/2025; scadenze da 7 a 90 giorni;
  - call e put, gamba OTM rispetto al forward abbinato;
  - mid come prezzo primario, intervallo denaro/lettera;
  - forward e sconto da OptionMetrics;
  - solver `production`, con `brent` e `thiophene_core` come controlli.
- **Implementazione.** `configs/spx_oct2025_research.toml`. Le righe fuori campione vengono escluse e contate per motivo. Motore e solver non sono stati modificati.

### ENG-18 — Convenzioni OptionMetrics: verificate su documentazione ufficiale, le altre bloccate da controlli
- **Verificate**: il manuale IvyDB US v5.0, le specifiche Cboe e il calendario NYSE hanno fissato:
  - quotazioni alle 15:59 ET;
  - codifica AMSettlement (1 AM, 0 PM);
  - codici di esercizio, indicatore di scadenza, index flag e convenzione dei dividendi;
  - sentinella −99.99;
  - tasso continuo Actual/365 con interpolazione lineare;
  - chiusure anticipate del 28/11 e del 24/12/2025.
  - La configurazione di default ora segue queste convenzioni: `am_set_flag` non è più usato; la rilevazione è alle 15:59.
- **Non verificate**: unità di `rate`, significato di `am_set_flag`, formato di `symbol`, orario numerico della chiusura, metodo della curva nel 2025.
  - Non sono risolte in silenzio. Sono determinate dai dati con criteri dichiarati, oppure escluse.
  - Controlli C1–C10 e P1–P4 bloccanti in modalità strict: se uno fallisce, nessuna IV viene esportata.
- **Dettagli**: `docs/T1_OPTIONMETRICS.md` §3–§4.

### ENG-19 — Periodo di ricerca: agosto 2025 al posto di ottobre 2025
- **Decisione.** Periodo di osservazione dall'1 al 29/8/2025. Il disegno di ricerca resta quello di ENG-17.
- **Cambiamenti.**
  - La configurazione `configs/spx_oct2025_research.toml` è sostituita da `configs/spx_aug2025_research.toml`: date 2025-08-01…2025-08-29.
  - **Intervallo dei tassi** [2%, 7%], motivato dal FOMC del 30/7/2025 (4.25–4.50%).
  - **Chiusure anticipate NYSE 2025**: 3/7, 28/11 e 24/12. Nessuna cade nelle scadenze possibili (dall'8/8 al 27/11).
  - **Fixture sintetiche** `fixtures/optionmetrics_spx_aug2025/`, con gli estremi della finestra (6/7/90/91 giorni).
  - **Comando**: codice di uscita 3 per errori negli input; indicazioni (`hint`) per ogni controllo fallito.

### ENG-20 — Valutazione empirica finale di T1 con un report locale di soli aggregati (2026-11-17)
- **Contesto.** Serve una valutazione empirica dei risultati della pipeline che non esponga dati in licenza.
- **Decisione.** Comando `t1.py om-report`. Legge i risultati in sola lettura e produce solo statistiche aggregate, con soppressione delle celle piccole:
  - accordo con OptionMetrics per gruppi;
  - effetto della convenzione di tempo;
  - accuratezza contro mpmath per solver;
  - tempi.
  - Il motore non è modificato.
- **Limite.** L'accordo con OptionMetrics misura convenzioni, non accuratezza. L'accuratezza è misurata solo contro mpmath, su un campione.

### ENG-21 — Ramo microscopico di Bachelier in `t1_core` e in produzione (2026-11-21)
- **Contesto.** La fonte mancante di A30 (Le Floc'h 2016, SSRN 2420757 v3.1) è disponibile e verificata (VERIFICATION_LOG §34).
- **Decisione.**
  - Il ramo di LF2026 App. B.1 è implementato in `t1_core/bachelier_micro.py`: coda profonda, seed razionale LFK-4, due correzioni di Newton.
  - DV1 è chiusa. Nuova deviazione **DV9**: $1/a - R(a)$ è calcolato senza cancellazione; il metodo in $a$ e la forma delle correzioni sono nostri.
  - **Produzione**: prima il ramo di Bachelier, poi la verifica del residuo; Let's Be Rational resta come riserva (stato `OK_MICRO_ATM_LBR`).
- **Evidenza.**
  - Test: RC04 e RC05 entro 1 ulp; 96 punti del dominio entro 2 eps dalla radice esatta (`t1_core/tests/test_bachelier_micro.py`).
  - Benchmark `t1_system/bench/results/2026-11-21`: EXTRA-microATM al 100% di C1, errore massimo 0.79 ulp (LBR: 1.72 ulp).
- **Effetto sui dati reali.** Nessuno atteso: il dominio richiede $|\ln(K/F)| \le 10^{-8}$ e $c \le 10^{-6}$, impossibile per SPX con scadenze da 7 a 90 giorni. Versione del motore: `t1_system 1.1.0`.
- **Aperto.** La lettura relativa della tolleranza $10^{-12}$ (A27) e la forma delle correzioni (A30) restano scelte nostre, da confermare.

### ENG-22 — Valutatore di Jäckel dal codice C++ originale, revisione 1520 (2026-11-22)
- **Contesto.** Il codice di riferimento di Jäckel (`LetsBeRational.7z`, revisione 1520 del 2024-02-16) è disponibile (VERIFICATION_LOG §37). Il port Python usato finora riproduce la versione 2013–2014 (η = −10), mentre LF2026 App. C usa le regioni con η = −13, cioè la versione 2024.
- **Decisione della studentessa.** Per coerenza con LF2026, il polish del motore e il solver di confronto `lbr` usano la revisione 1520.
- **Implementazione.**
  - `t1_lbr/build_r1520.sh` compila i sorgenti originali (clang, `-O3 -ffp-contract=fast -DNDEBUG -DNO_XL_API`, **senza** `-Ofast`/`-ffast-math` per mantenere l'aritmetica IEEE). Il sorgente non è modificato; nella copia di lavoro il carattere '½' di un identificatore è rinominato, come fa il Makefile dell'autore per i compilatori senza UTF-8.
  - `t1_lbr` chiama la libreria con ctypes; i segnali ±DBL_MAX dell'originale diventano `nan`. Il port 2013–2014 resta in `t1_lbr/legacy_2014.py`, solo per confronto.
  - Motore `t1_system 1.2.0 (2026-11-22)`; `doctor` controlla l'impronta SHA-256 dell'archivio.
- **Verifica.** 111 nuovi test (`t1_lbr/tests/test_r1520.py`: prezzo e inversione contro mpmath entro l'accuratezza raggiungibile dichiarata da Jäckel); suite completa 2 127 test superati. Benchmark `t1_system/bench/results/2026-11-22`: quote C1 invariate, errori massimi in genere più bassi.
- **Conseguenze.** I tempi di `lbr` (C++) non sono più confrontabili con quelli dei solver Python.
- **Aperto.** Q20 (allineamento al prezzo di Jäckel) resta una decisione del professore; ora il polish usa lo stesso valutatore di LF2026.

### ENG-23 — Interfaccia locale nel browser (2026-11-22)
- **Contesto.** La studentessa non usa il Terminale con dimestichezza; i comandi lunghi venivano copiati di volta in volta.
- **Decisione della studentessa.** Una pagina locale che esegue gli stessi comandi senza scriverli.
- **Implementazione.** `t1_system/ui/` (solo libreria standard: `http.server`), avviata con un doppio clic su `Avvia_T1.command` o con `python -m t1_system.ui`. Quattro schede: calcolo (`iv`), domanda ai paper (`ask` offline), run WRDS (`optionmetrics` + `om-report` + versione dal manifest), controllo dell'ambiente (`doctor`). Ascolta solo su 127.0.0.1:8770 e rifiuta richieste con Host o Origin diversi (protezione da altri siti aperti nel browser).
- **Licenza.** Il run WRDS mostra solo l'output aggregato dei comandi e, dal manifest, versione e conteggi MICRO; nessuna quotazione o IV individuale. Il motore e i risultati non sono modificati.
- **Verifica.** 7 test in `t1_system/tests/test_ui.py` (compreso un run completo sulle fixture sintetiche e il blocco delle richieste esterne); suite completa 2 134 test superati. Provata nel browser.
