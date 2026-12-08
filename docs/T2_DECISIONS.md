# T2 — Decisioni metodologiche e implementative

*2026-12-02. Questa versione non contiene dati WRDS/OptionMetrics né risultati ricavati da essi: i confronti sui dati di mercato sono stati eseguiti in locale e qui sono solo citati. Ogni decisione indica il problema, le alternative considerate, la scelta e l'evidenza. Fonti e pagine in `method_specs/T2_COORDINATES_GRID_SPEC.md`; numeri in `t2_grid/bench/results/2026-12-02/BENCH_REPORT.md` (solo dati sintetici).*

### T2-D1 — Coordinata di lavoro: log-forward-moneyness k = ln(K/F) e varianza totale w = σ²T
- **Problema.** Le quotazioni sono in strike e scadenza; per confrontarle tra scadenze serve una coordinata che non dipenda dal livello del sottostante e dal carry.
- **Alternative.** strike K; K/S; k = ln(K/F); delta N(d1); delta di riferimento.
- **Scelta.** k come coordinata delle smile e dei controlli (è la coordinata di GJ2014 Lemma 2.1 e, come K/F, di CRW2020); w come grandezza interpolata.
- **Motivo.** k dipende solo dal forward (model-free dato F); la delta dipende anche dalla volatilità e richiede la condizione di invertibilità di M2023 (Lemma 4.1, Prop. 4.2).

### T2-D2 — Forward dalla put–call parity: metodo di aggregazione `interval_trimmed`
- **Cosa c'era in T1.** `t1_system/market/forward.py::forward_parity`: mediana delle F_K sulle 6 coppie più vicine all'ATM, prezzi medi, D dato. Testata solo su dati sintetici con spread nulli (`test_parity_forward_close_to_carry`: errore relativo < 10⁻⁶). Mai usata sui dati reali (in T1 `forward_mode = given`). Riusata invariata in T2 come `median_near_atm`.
- **Alternative.** mediana vicino all'ATM (T1); media pesata con gli spread; regressione C−P su K (stima anche D, come MM2023 §6.3); intersezione degli intervalli di parità da bid/ask; consenso; intersezione con esclusione degli estremi.
- **Evidenza (E1, 10 semi, 22 scadenze).**
  - Prezzi medi centrati sul vero: tutti i metodi < 0.03 bp.
  - Medie non centrate (caso realistico; mediana/p95 in bp): T1 0.19/0.93; WLS 0.05/0.15; regressione 0.09/0.20; intervallo 0.03/0.08; intervallo con esclusione 0.04/0.12. Con spread al 2%: T1 0.82/3.74; intervallo 0.08/0.26; esclusione 0.17/0.52.
  - Una coppia anomala vicino all'ATM (call +2 punti): intervallo 1.48/1.53; esclusione 0.01/0.01; WLS e regressione su 6 coppie 0.5.
- **Scelta.** `interval_trimmed` come default: mai tra i peggiori, robusto alla coppia anomala; l'intervallo puro è più preciso senza anomalie ma fragile.
- **Peso dell'errore.** Un errore di 1 bp sul forward sposta la IV ATM a 7 giorni di circa 9·10⁻⁴ (E1, ricalcolo con il motore T1): a scadenze brevi il forward è la prima fonte di errore, molto più dell'inversione numerica di T1.
- **Dati di mercato (2026-12-03).** Confronto ripetuto in locale sui dati in licenza (`python -m t2_grid forward-compare`); i risultati non sono inclusi in questa versione. `interval_trimmed` resta il default.

### T2-D3 — Il forward OptionMetrics non si sostituisce in automatico; con un forward diverso le IV si ricalcolano
- **Evidenza (E6).** Con un forward sbagliato di 2 bp, cambiare solo la coordinata lascia un errore sulla IV con mediana 3.2·10⁻⁴; ricalcolando le IV dagli stessi prezzi con il motore T1 l'errore è 10⁻¹⁴.
- **Scelta.** Due percorsi separati (`--forward given` / `--forward parity`); nel secondo le IV sono ricalcolate e la gamba OTM è riscelta rispetto al nuovo forward. Il confronto reale decide, non un'assunzione.
- **Dati di mercato (2026-12-03).** Confronto eseguito in locale sui dati in licenza; i risultati non sono inclusi in questa versione. Comandi usati:
  - `forward-compare`: distanza tra i due forward, coerenza con gli intervalli bid/ask di parità, differenza tra IV di call e put allo stesso strike;
  - `grid --forward given|parity`: arbitraggi delle griglie, anche sul campione allineato con `--positive-bid`.
  - Il manuale IvyDB (p. 22) descrive il forward OptionMetrics come calcolato dalla chiusura del sottostante, più interessi, meno dividendi previsti: non è implicito nei prezzi delle opzioni.
  - **Decisione (definitiva per T2, 2026-12-03):** forward dalla parità (`interval_trimmed`) con IV ricalcolate. È il default di `python -m t2_grid grid`; il forward OptionMetrics resta come confronto.

### T2-D4 — Smile per scadenza: interpolazione lineare della varianza totale in k (`linear_w`)
- **Alternative.** IV lineare in k (MM2023, schema principale); spline monotona sui prezzi normalizzati (MM2023, alternativo); spline cubica naturale sulla IV.
- **Evidenza (E2).** Strike ogni 5 punti: tutte < 10⁻⁵. Con strike radi (passo 100) le violazioni di butterfly dell'interpolante sono: IV lineare fino a 187, spline sui prezzi 346, w lineare 0, spline cubica 0. Nel leave-one-out con IV rumorose: w lineare ≈ IV lineare (1.35·10⁻⁴ mediana), spline cubica +40%.
- **Scelta.** `linear_w`: stessa precisione dello schema MM2023, meno arbitraggio introdotto dall'interpolazione. IV lineare resta disponibile (`--smile linear_iv`).
- **Limite.** Nessuna interpolazione ha una garanzia teorica: l'arbitraggio si verifica (T2-D7).

### T2-D5 — Griglia in delta di riferimento (MM2023): 17 delta da 0.015 a 0.985, σ_ref = 0.1
- **Evidenza (E4).** Con quotazioni tra le delta 0.01 e 0.99, la griglia MM2023 è piena al 100% a tutte le scadenze. Una griglia a k fisso [−0.3, 0.1] è piena al 35% a 7 giorni (manca dove non ci sono quotazioni). σ_ref = 0.2 porta le delta estreme fuori dagli strike quotati (88%).
- **Scelte nostre.** Spaziatura uniforme (il paper dà solo estremi e numero); nodi a 7, 14, 30, 45, 60, 90 giorni (dentro il campione T1).

### T2-D6 — Tempo: varianza totale lineare a k fisso; w(k,0)=0 prima della prima scadenza; nessuna estrapolazione dopo l'ultima
- **Alternative.** IV lineare a k fisso; w lineare a k/√T fisso.
- **Evidenza (E3, nodi in delta).** Decrescite di w a k fisso: zero per lo schema scelto, che conserva l'assenza di arbitraggio di calendario dei dati (GJ2014 Lemma 2.1 + linearità). Errore con scadenze ogni 7 giorni: mediana 2·10⁻⁵, massimo 10⁻³ (SSVI power-law); w a k/√T fisso è più preciso sulla SSVI power-law (non sulla Heston-like, dove la IV lineare è la più precisa), ma nessuno dei due schemi alternativi garantisce la monotonia di w a k fisso; in E3 nessuno dei due ha prodotto decrescite, ma è un'osservazione sui casi provati, non una garanzia.
- **Scelta.** w lineare a k fisso (MM2023 + garanzia di GJ2014).

### T2-D7 — Arbitraggio statico: verifica completa dei vincoli di Cousot, nessuna riparazione
- **Scelta.** Tutti i test di CRW2020 (Prop. 1) sulla griglia, tolleranza 10⁻¹². Riparare i prezzi è compito di T5.
- **Evidenza.** Griglie da superfici esatte: zero violazioni. Griglie da catene rumorose (E5): da 0 a 3 violazioni per griglia. Il rumore delle quotazioni produce arbitraggi sulla griglia non lisciata: T2 li misura e li segnala.

### T2-D8 — Assistente: RAG (ricerca BM25 iterativa) come default per T2, CAG come alternativa (valutazione cieca, 2026-12-07)
- **Prove preliminari.** Il contesto fisso T2 (5 paper) è di 457 421 caratteri (circa 114 000 token), 3.4 volte quello di T1. Con una sola ricerca BM25, il passaggio dell'ancora è nei primi 6 nel 56% dei casi.
- **Valutazione delle risposte** (stesso protocollo di T1; `ai_evaluation/t2_eval/`):
  - 25 domande (18 spiegazioni dai paper, 3 calcoli con lo strumento, 2 controlli di citazione, 2 domande a cui bisogna astenersi);
  - 4 architetture (direct, RAG, CAG, KAG), ciascuna con un sottoagente separato per metà;
  - 4 valutatori ciechi (lettere A–D assegnate a caso).
- **Risultati.** Primario 1.000 per direct e RAG, 0.992 per CAG [0.976, 1.000], 0.958 per KAG [0.900, 1.000]. Nessun errore grave. Strumento esatto in tutti i casi (3/3 per architettura). Nessuna pagina inesistente; nessuna citazione inventata.
  - **Token.** direct 280 k, RAG 284 k, CAG 456 k, KAG 304 k.
  - **Errori di citazione minori** (pagina giusta, sezione sbagliata): RAG 4, KAG 1. RAG ha inoltre messo tra virgolette 2 traduzioni italiane.
- **Scelta.** Le architetture non sono separabili (effetto tetto: quasi tutte prendono il massimo). A parità di qualità misurata, RAG costa il 38% di token in meno di CAG ed è il più rapido; il vantaggio crescerà con le fonti di T3–T5. Quindi RAG (ricerca BM25 ripetibile più volte dall'agente) è il default di T2; CAG resta disponibile.
- **Regole per RAG**, dagli errori osservati:
  - citare pagina e numero di sezione solo se letti nel passaggio;
  - tra virgolette solo testo verbatim nella lingua del paper.
- **KAG.** Esteso a T2 (grafo: 492 nodi, 530 archi). Ha perso punti quando la ricerca non ha trovato la sezione giusta (D12, MM2023 §3.1.1); resta l'ultimo, come in T1.
- **Aperto.** Domande più difficili, per uscire dall'effetto tetto, e la verifica dei punteggi da parte dell'autrice.

### T2-D9 — Coordinata dell'interpolazione: k contro delta (confronto empirico, 2026-12-03)
- **Origine.** La scelta di interpolare in k era teorica (T2-D1). Il professore ha indicato la delta: si confronta sui dati.
- **Alternative.** w lineare in k (scelta), IV lineare in k, IV lineare in delta e w lineare in delta. Nei metodi in delta il ritorno a k avviene con M2023 Lemma 3.1 (l(δ) = −k) e i punti che violano la decrescenza della delta sono scartati.
- **Dati costruiti (E2, E5).**
  - Smile esatte: sulla SSVI power-law (skew ripida) la IV lineare in delta è un po' più precisa (strike ogni 100 a 7 giorni: errore 2.2·10⁻³ contro 3.3·10⁻³), senza violazioni butterfly; sulla Heston-like è meno precisa (3.5·10⁻⁵ contro 2·10⁻⁷).
  - Leave-one-out con IV rumorose: w in k 1.35·10⁻⁴, IV in delta 1.41·10⁻⁴, w in delta 1.55·10⁻⁴.
  - Catena completa: errori uguali.
- **Esito sui dati costruiti.** Nessun vincitore netto: le differenze sono piccole rispetto al rumore delle quotazioni.
- **Dati di mercato (2026-12-03).** Lo stesso leave-one-out è stato eseguito in locale sui dati in licenza (`python -m t2_grid compare-coordinates`); i risultati non sono inclusi in questa versione.
- **Decisione.** Interpolazione in k, presa dopo il confronto sui dati di mercato. Tra i due metodi in k si tiene w, che sui dati costruiti non introduce violazioni butterfly.

### T2-D10 — Nodi della griglia: delta di riferimento contro delta di mercato (2026-12-03)
- **Alternative.** Delta di riferimento (σ_ref = 0.1, MM2023): nodi fissi in k per ogni scadenza. Delta di mercato: nodi dove la delta calcolata con la smile stessa vale 0.015…0.985 (M2023 eq. (1)).
- **Dati costruiti (E4, E8).**
  - Copertura 100% per entrambe.
  - Errore mediano 1.56·10⁻⁴ (riferimento) contro 1.44·10⁻⁴ (mercato); massimo 7.4·10⁻⁴ contro 1.7·10⁻³.
  - Griglie senza arbitraggio: 2/3 contro 3/3.
  - Se la volatilità sale del 20%, i nodi di mercato si spostano in k (mediana 0.006, massimo 0.065); quelli di riferimento no.
- **Interpretazione.** La delta di mercato segue la smile: è la coordinata con cui il mercato ragiona in termini di rischio, ma i nodi cambiano posizione da un giorno all'altro e richiedono la condizione di invertibilità. La delta di riferimento dà punti fissi, confrontabili nel tempo.
- **Dati di mercato (2026-12-03).** Le due griglie sono state confrontate in locale sui dati in licenza (`compare-coordinates`); i risultati non sono inclusi in questa versione.
- **Decisione.** Delta di riferimento: ha nodi fissi, confrontabili da un giorno all'altro, che non dipendono dalla smile stimata. La delta di mercato resta disponibile (`--coordinate delta_market`).
