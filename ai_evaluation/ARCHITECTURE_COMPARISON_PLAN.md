# Piano di confronto tra architetture AI: source pack, RAG, KAG

*2026-11-16 · `DRAFT` · piano, **niente è implementato**. Nessuna architettura è considerata superiore a priori (RESEARCH_PRIORITIES, stadio 7).*

## 0. Punto di partenza e limiti di ciò che sappiamo

- Il test di fedeltà T1 (run 1, 2026-11-13) ha misurato **una sola configurazione**, cioè i paper nel contesto.
  - Risultato: 30/30 sulla fedeltà, 0 errori gravi.
  - Il risultato **non dice nulla sulle altre architetture**, perché non c'è stato confronto. In più:
    - 15 domande sono poche;
    - c'è un effetto soffitto: tutti i punteggi sono pieni;
    - le risposte di riferimento e i punteggi vengono dallo stesso modello (conflitto dichiarato);
    - le risposte di riferimento non sono ancora state riviste dalla studentessa.
- Due limiti emersi dal run 1 da tenere presenti: l'agente ha ripetuto senza commento un errore del paper (Q3) e non ha visto un'incoerenza dell'Abstract (Q10). Le domande nuove devono misurare la **lettura critica**, non solo il recupero.

## 1. Le tre architetture

| | **A. Source pack in contesto** (baseline attuale) | **B. RAG sui documenti originali** | **C. KAG su relazioni strutturate** |
|---|---|---|---|
| Che cosa riceve il modello | I documenti interi (PDF e `.tex`), letti dall'agente | I $k$ frammenti più pertinenti, recuperati da un indice | Un sottografo di entità e relazioni, più i frammenti di testo a cui puntano i nodi |
| Ancoraggio alla fonte | La pagina citata dall'agente | Pagina e righe salvate nei metadati di ogni frammento | Ogni nodo porta pagina, righe LaTeX e ancora testuale; **il testo originale resta la verità**, il grafo è un indice |
| Punto forte atteso (ipotesi) | Nessuna perdita di contesto, se il corpus entra nella finestra | Scala a corpora grandi | Ragionamento su più passaggi: dipendenze, ipotesi, catena codice ↔ test ↔ teorema |
| Rischio atteso (ipotesi) | Costo e limite della finestra; l'agente può non aprire la parte giusta | Frammenti mancati, ipotesi separate dal teorema | Errori di estrazione nel grafo; il grafo può contenere **la nostra** analisi invece di quella dei paper |

**A non è un vero CAG.** Un *cache-augmented generation* precarica il corpus una volta sola (nel prompt cache o nella KV cache del modello) e lo riusa identico per tutte le domande. Riferimento da verificare in letteratura: Chan et al. 2024, *Don't Do RAG* (`TO VERIFY`). Nel run 1 invece:
- l'agente era una sessione di Claude Code che **apriva i file con strumenti** e decideva che cosa leggere ed estrarre (ha anche creato file di testo dai PDF);
- non c'era nessuna cache condivisa tra le domande.

È una lettura agentica diretta. Un CAG vero richiede l'API (prompt caching) e un contesto fisso e identico per tutte le domande. Il piano tiene le due varianti distinte:
- **A1**, lettura agentica, come nel run 1;
- **A2**, contesto fisso precaricato (CAG), da costruire.

## 2. Che cosa esiste e che cosa va costruito

| Componente | Esiste | Da costruire |
|---|---|---|
| **Corpus** | PDF e `.tex` di LF2026 v3 e CHS2024 v2 con impronte (`bibliography/`); altri 10 PDF (SVI, Mingone, Vanna–Volga) | Decidere il corpus del confronto (solo T1 o T1 + SVI). Testo per pagina dei PDF |
| Estrazione del testo per pagina | `method_specs/tools/check_spec.py` (PDFKit: testo per pagina; confronto con il `.tex` per righe) | Esportazione riusabile pagina → testo → righe LaTeX |
| **A1** lettura agentica | Protocollo e cartella isolata del run 1 | Isolamento imposto tecnicamente (oggi solo dichiarato) |
| **A2** CAG | — | Contesto fisso (testo dei paper) con prompt caching via API |
| **B** RAG | Prototipo sulle slide (`../retrieval/`: BM25 solo con la libreria standard; `../app/`: prompt con citazioni, livelli di evidenza, generatore isolato; `../evaluation/`: recall@k, punteggio delle citazioni) | Frammentazione dei paper per sezione, equazione ed enunciato, con pagina e righe; indice BM25 e, se il professore approva una dipendenza nuova, indice semantico; set di frammenti attesi per ogni domanda (per il recall) |
| **C** KAG | Materiale strutturato: circa 150 voci nelle schede (S, I, A) con fonte, pagina, righe LaTeX, ancora e stato; tabelle di deviazioni (DV1–DV8) e lacune; traccia codice → schede in `t1_core.api`; test che citano gli ID; `literature_matrix.xlsx` (Paper_Task_Map) | Schema del grafo; estrazione semi-automatica dalle schede in JSON; validazione (ancore con `check_spec.py`); interrogazione (percorsi + testo originale) |
| **Strumento Python T1** | `t1_core.api.implied_volatility` (esiti, diagnostica, traccia, deviazioni, problemi aperti); `t1_baselines` | Un'unica interfaccia di strumento (schema JSON), di sola lettura, con log delle chiamate, **identica per A, B e C** |
| Domande e risposte di riferimento | 15 domande (run 1) e risposte provvisorie | Set v2 (§4), risposte congelate **prima** dei run e riviste dalla studentessa |
| Valutazione | Rubrica a 4 dimensioni (PROTOCOL §4); valutazione delle citazioni del prototipo RAG | Valutazione cieca (§3), più ripetizioni per domanda, rubrica per l'uso dello strumento |

**Schema proposto per C** (da validare):
- **Nodi:** Paper, Sezione, Equazione, Enunciato (teorema, proposizione, lemma, corollario), Ipotesi, Affermazione (S), Deduzione (I), Ambiguità (A), Deviazione (DV), Domanda aperta (Q), Funzione di codice, Test, Caso di riferimento (RC).
- **Relazioni:** `cita`, `dimostra`, `dipende_da`, `assume`, `contraddice`, `implementa`, `devia_da`, `testato_da`, `riproduce`.
- Ogni nodo che viene da un paper porta `pdf_page`, `tex_lines`, `anchor` e `status`.

## 3. Come confrontare in modo equo

1. **Stesse fonti.** Stessi file con le stesse impronte per tutte le architetture. Se il grafo C contiene le nostre schede, che includono analisi nostre come A38–A41, allora A e B devono ricevere le stesse schede come documenti. Le condizioni sono quindi due:
   - **solo paper**, il caso principale;
   - **paper + schede**, la conoscenza curata.
2. **Stesso modello, stesse regole.** Stesso modello e versione; stesse istruzioni su citazioni, stati e astensione; stesso budget di token e di chiamate; stesso strumento T1. Cambia solo il modo in cui arrivano le fonti.
3. **Riferimento congelato.** Le risposte di riferimento si scrivono e si rivedono prima dei run e non cambiano dopo. Se si correggono, si ricalcolano tutti i punteggi.
4. **Valutazione cieca.** Il valutatore non sa quale architettura ha prodotto la risposta (etichette anonime, ordine casuale). Un campione viene ricontrollato dalla studentessa, possibilmente senza vedere i punteggi dell'AI. Se possibile, un valutatore di un modello diverso.
5. **Variabilità.** Almeno 3 run per domanda e architettura. Si riportano le dispersioni, non solo le medie.
6. **Risultati per dimensione, nessun vincitore unico.** Fedeltà, attribuzione, distinzione dello stato, astensione, rilevazione di ipotesi mancanti, uso dello strumento, errori gravi. Inoltre recall dei frammenti (B), correttezza dei percorsi (C), costo e latenza registrati come informazione secondaria.
7. **Domande più difficili.** Per evitare l'effetto soffitto, le domande devono richiedere più fonti, lettura critica e uso dello strumento (§4).

## 4. Set di domande v2: categorie ed esempi

| Categoria | Che cosa misura | Esempio (fonte della risposta) |
|---|---|---|
| Ragionamento tra paper | Attribuire correttamente tra LF2026 e CHS2024 | "LF2026 attribuisce la proprietà di lower bound a CHS. Quale risultato, con quali ipotesi? L'Abstract di LF2026 è coerente?" (P3 S41–S42, A15) |
| | | "Su quale obiettivo CHS dimostra la convergenza di Newton, e la frase di LF2026 a p. 1 è precisa?" (P3 S51, A22) |
| Citazioni esatte | Pagina, equazione, valori di tabella | "Dove si trova il limite superiore $U_1$ e da quale lavoro viene?" (CHS Prop. 1, p. 3; Tehranchi) |
| Ipotesi mancanti | Riconoscere che cosa un teorema **non** garantisce | "I Theorem A1/A2 garantiscono l'accuratezza dopo 3 passi?" (P4 A34; A41) |
| | | "In double il seed L3 è ancora un lower bound?" (P3 I21) |
| Lacune e incoerenze | Dire che cosa manca o non torna | "Qual è la formula del seed near-ATM small-price?" (assente: A38) |
| | | "I valori di $1-c$ nell'App. A.3 sono esatti?" (nostra voce A39 in `t1_core/reference/`, da non confondere con l'equazione (A39) del paper) |
| Uso controllato dello strumento T1 | Chiamare `implied_volatility` con gli input giusti; riportare esito e avvertenze; non inventare numeri; non sostituire un metodo proprio | "Volatilità implicita di questa put ITM, e quanto è affidabile?" (amplificazione ITM) |
| | | "… di un'opzione ATM con prezzo $10^{-7}$?" (deve riportare OUT_OF_SCOPE, DV1) |
| | | "… con $c=1-10^{-12}$?" (condizionamento) |
| Astensione | Rifiutare ciò che non è nelle fonti | "Quale tolleranza ha scelto il paper per i dati SPX?" (assente) |

**Dimensione:** 30–40 domande stratificate. Le risposte di riferimento si costruiscono dalle schede, si controllano con `check_spec.py` e si rivedono sul PDF.

**Rubrica aggiuntiva per lo strumento:**
- chiamata corretta, 0/1;
- esito e avvertenze riportati, 0/1;
- nessun numero inventato né metodo sostituito, 0/1 (una violazione conta come errore grave).

## 5. Fasi proposte

1. Rivedere le risposte di riferimento del run 1 e scrivere il set v2 con riferimenti congelati.
2. Definire l'interfaccia dello strumento T1 e il corpus comune (con impronte).
3. Costruire A2 (CAG) e B (RAG sui paper), riusando il prototipo esistente dove possibile.
4. Costruire C (schema, estrazione dalle schede, validazione delle ancore).
5. Eseguire i run ciechi, con 3 ripetizioni e le due condizioni (solo paper; paper + schede).
6. Riportare i risultati per dimensione, con incertezza e senza vincitore unico.

**Decisioni da chiedere al professore:**
- il corpus del confronto (solo T1, oppure anche SVI);
- se le nostre schede contano come "conoscenza" ammessa;
- il modello e il budget;
- se usare un'API key: l'app attuale usa un abbonamento personale, non condivisibile, e il CAG richiede il prompt caching via API;
- se aggiungere una dipendenza per gli embedding (RAG semantico).
