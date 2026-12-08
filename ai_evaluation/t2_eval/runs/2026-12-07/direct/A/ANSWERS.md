# Risposte

## D01

**Dalla fonte**
- GJ2014, p. 11, Sez. 4 ("Surface SVI: A surface free of static arbitrage"), Definizione 4.1, eq. (4.1): la superficie SSVI è w(k, θ_t) = (θ_t/2){1 + ρφ(θ_t)k + sqrt((φ(θ_t)k + ρ)² + (1 − ρ²))}, con θ_t la varianza totale ATM e φ funzione liscia da R*_+ in R*_+.
- GJ2014, p. 14, Sez. 4, Teorema 4.2: la superficie SSVI (4.1) è priva di arbitraggio butterfly se, per ogni θ > 0:
  1. θφ(θ)(1 + |ρ|) < 4;
  2. θφ(θ)²(1 + |ρ|) ≤ 4.
- GJ2014, p. 16, Sez. 4, Lemma 4.2: la superficie è priva di butterfly **solo se** θφ(θ)(1 + |ρ|) ≤ 4 per ogni θ > 0; se θφ(θ)(1 + |ρ|) = 4, solo se θφ(θ)²(1 + |ρ|) ≤ 4. "Thus Condition 1 of Theorem 4.2 is necessary and Condition 2 is tight."
- GJ2014, p. 16, Remark 4.3: la condizione θφ(θ)(1 + |ρ|) ≤ 4 corrisponde al limite superiore 2 della pendenza asintotica di Lee.
- GJ2014, p. 16, Corollario 4.1: aggiungendo le condizioni di calendario del Teorema 4.1 (∂_tθ_t ≥ 0; 0 ≤ ∂_θ(θφ(θ)) ≤ (1/ρ²)(1 + sqrt(1 − ρ²))φ(θ)) si ottiene l'assenza di arbitraggio statico.

**Deduzione mia**
- Le condizioni del Teorema 4.2 sono sufficienti ma, per il Lemma 4.2, "quasi" necessarie: la prima è necessaria (in forma non stretta), la seconda è stretta (tight).

## D02

**Dalla fonte**
- MM2023, p. 26, Sez. 6.3 ("Coverage performances of the short-term model-free VaR"): sui dati S&P500 di fine giornata, prima si eliminano le opzioni con volume 0; poi si usa la put-call parity sui prezzi mid per ricavare ("extrapolate") forward e fattori di sconto per ogni scadenza quotata che abbia almeno due coppie put-call.
- Stessa pagina/sezione: si scartano tutte le call che non rispettano i limiti di arbitraggio DF_t(T)(F_t(T) − K)^+ ≤ C_t(T,K) ≤ DF_t(T)F_t(T), e tutte le put che non rispettano DF_t(T)(K − F_t(T))^+ ≤ P_t(T,K) ≤ DF_t(T)K. Le put rimaste vengono poi trasformate in call e i calcoli successivi sono fatti sulle call (equazioni non numerate nel PDF).
- MM2023, p. 28, Sez. 6.4: per l'implementazione del modello neural-SDE si usano gli stessi dati e forward e fattori di sconto sono calcolati "similarly".

**Deduzione mia**
- La fonte non specifica la procedura numerica esatta (per esempio regressione o scelta degli strike) usata per risolvere la put-call parity: questo dettaglio non è nelle fonti.
- Le scadenze con meno di due coppie put-call non danno forward/sconto e quindi, implicitamente, non vengono usate.

## D03

**Dalla fonte**
- MM2023, p. 26, Sez. 6.3: il forward si ricava dalla put-call parity (sui prezzi mid). Il metodo specifico "interval_trimmed" non è descritto nelle fonti.

**Output dello strumento T2** (operazione `parity_forward`, metodo `interval_trimmed`, riportato esattamente):
- `"method": "interval_trimmed"`
- `"pairs": 6`
- `"F": 6412.373236768054`
- `"D": 0.997529`
- `"interval": [6411.1511043789205, 6413.595369157188]`
- `"trimmed_per_side": 0`
- `"feasible": true`
- `"share_pairs_consistent": 1.0`
- `"dispersion_mad": 0.022154744373438007`

**Deduzione mia**
- Forward stimato: 6412.373236768054; intervallo [6411.1511043789205, 6413.595369157188].
- Gli intervalli delle coppie risultano compatibili: `feasible: true`, quota di coppie consistenti 1.0 (tutte e 6), nessuna coppia scartata (`trimmed_per_side: 0`).

## D04

**Dalla fonte**
- MM2023, p. 26, Sez. 6.3: per ottenere prezzi storici normalizzati si calcolano prezzi sintetici su una griglia fissa di tempo a scadenza e log-forward moneyness. Poiché i dati sono densi attorno all'ATM per le scadenze brevi e si allargano al crescere della scadenza, la griglia più adatta è in delta: **17 punti delta da 0.015 a 0.985**; la log-forward moneyness corrispondente è calcolata con una **volatilità simbolica di 0.1**, sulle scadenze di **2, 5, 10, 21, 42, 63, 126 e 252 giorni**.
- Stessa pagina: in questo modo la griglia non è costante in log-forward moneyness per scadenze diverse.
- MM2023, p. 28, Sez. 6.4: la stessa griglia (tempo a scadenza, log-forward moneyness) è usata per calibrare i fattori G del modello neural-SDE.

**Deduzione mia**
- La griglia ha 17 × 8 = 136 nodi. La spaziatura dei 17 punti delta tra 0.015 e 0.985 non è specificata nella fonte.

## D05

**Dalla fonte**
- M2022, p. 16, Sez. 5.1 ("Interpolation"): date due scadenze calibrate T1 < T2 con parametri (ρ1, θ1, ψ1) e (ρ2, θ2, ψ2), per t ∈ [T1, T2] si pone, con λ = (t − T1)/(T2 − T1):
  - θ_t = (1 − λ)θ1 + λθ2
  - ψ_t = (1 − λ)ψ1 + λψ2
  - ψ_tρ_t = (1 − λ)ψ1ρ1 + λψ2ρ2
- Stessa pagina: verifica del calendario per T1 ≤ t < u ≤ T2: θ_u > θ_t; la condizione sufficiente ψ_uθ_t − ψ_tθ_u ≤ 0 diventa (μ − λ)(ψ2θ1 − ψ1θ2) ≤ 0; la condizione necessaria ψ_u(1 ± ρ_u) − ψ_t(1 ± ρ_t) > 0 diventa (μ − λ)(ψ2(1 ± ρ2) − ψ1(1 ± ρ1)) > 0. Le condizioni butterfly al tempo t "are proven in [3]".
- Provenienza: M2022, p. 16, Sez. 5 e 5.1: le metodologie sono prese da [3], "similarly to what is done in section 5.1.2 of [3]"; [3] è (p. 18, bibliografia) Corbetta, Cohort, Laachir, Martini, "Robust calibration and arbitrage-free interpolation of SSVI slices", Decisions in Economics and Finance 42(2):665–677, 2019.
- Le condizioni di calendario usate vengono da Hendriks e Martini, Proposizione 3.5 (M2022, p. 3, Sez. 2.1).

**Deduzione mia**
- È un'interpolazione lineare in t di θ, ψ e del prodotto ψρ (non di ρ direttamente); ρ_t si ottiene dividendo per ψ_t.

## D06

**Dalla fonte**
- GJ2014, p. 4, Sez. 2.2 ("Butterfly arbitrage"), Definizione 2.3: una fetta è priva di arbitraggio butterfly se la densità corrispondente è non negativa.
- GJ2014, p. 4, eq. (2.1): g(k) := (1 − k w'(k)/(2w(k)))² − (w'(k)²/4)(1/w(k) + 1/4) + w''(k)/2.
- GJ2014, p. 4, Lemma 2.2: una fetta è priva di arbitraggio butterfly **se e solo se** g(k) ≥ 0 per ogni k ∈ R e lim_{k→+∞} d_+(k) = −∞, con d_±(k) := −k/sqrt(w(k)) ± sqrt(w(k))/2.
- GJ2014, p. 5, dimostrazione del Lemma 2.2: la densità è p(k) = g(k)/sqrt(2πw(k)) · exp(−d_−(k)²/2); la condizione limite equivale a prezzi call che tendono a 0 per k → ∞.
- Si assume che k ↦ w(k,t) sia almeno di classe C²(R) (p. 4, Sez. 2.2).

**Deduzione mia**
- La positività di g garantisce la non negatività della densità; la condizione asintotica su d_+ assicura che la densità integri a uno.

## D07

**Dalla fonte**
- M2022, p. 3, Sez. 2.1 ("Calendar spread arbitrage"): un arbitraggio di calendario si ha quando c'è la certezza di non perdere denaro e una possibilità non nulla di ottenere un payoff positivo detenendo due call con scadenze diverse e stessa moneyness.
- Stessa pagina: in generale l'assenza di tale arbitraggio è garantita dalla richiesta che la funzione prezzo call sia **non decrescente nel tempo a scadenza a moneyness fissata**.
- Stessa pagina: per due scadenze SSVI (Hendriks–Martini, Prop. 3.5): condizioni necessarie θ2 > θ1 e ψ2 > ψ1 max((1 + ρ1)/(1 + ρ2), (1 − ρ1)/(1 − ρ2)) ≥ ψ1; sufficienti: le necessarie più ψ2 ≤ (ψ1/θ1)θ2 (oppure (ρ1 − (ψ2/ψ1)ρ2)² ≤ (θ2/θ1 − 1)(ψ2²θ1/(ψ1²θ2) − 1)). M2022 sceglie la condizione ψ2 ≤ (ψ1/θ1)θ2 perché più trattabile.

**Deduzione mia**
- Nessuna oltre a quanto riportato.

## D08

**Dalla fonte**
- M2023, p. 1, Sez. 1 (Introduzione): la traduzione della condizione di assenza di butterfly nello spazio delta è "essentially an open one"; l'articolo non tratta l'assenza di butterfly in delta ma una condizione più debole: che le mappe k → d_{1,2}(k, σ̂(k)) siano decrescenti (condizioni necessarie di Fukasawa), e ottiene una parametrizzazione esplicita delle smile in delta che le soddisfano.
- M2023, p. 1, Abstract: parametrizzazione dell'insieme tramite un numero reale e tre funzioni positive.
- M2023, p. 13, Sez. 6.2 ("Parametrization of Σ_WA"), Teorema 6.4 ("Parametrization of weak arbitrage-free smiles"), eq. (20): ogni σ(δ) ∈ Σ_WA a.s. differenziabile si scrive tramite δ̃ ∈ ]1/2, 1[ e funzioni λ, μ (positive) e α (a valori in ]0,1[), con condizioni di integrabilità/divergenza.
- M2023, p. 19, Sez. 7 (Conclusione): resta aperto caratterizzare la sottofamiglia delle smile in delta prive di arbitraggio butterfly; il problema è aperto sia nello spazio delta sia in strike/log-forward moneyness.

**Deduzione mia**
- **No**: M2023 parametrizza solo le smile in delta prive di arbitraggio butterfly "debole" (weak, condizioni necessarie di Fukasawa), non tutte e sole le smile prive di arbitraggio butterfly.

## D09

**Dalla fonte**
- MM2023, p. 26, Sez. 6.3: si calcolano prima le volatilità implicite dai prezzi reali; poi:
  - direzione della **log-forward moneyness**: interpolazione **lineare** (delle volatilità implicite), perché i dati sono abbastanza densi;
  - direzione del **tempo a scadenza**: interpolazione **lineare delle varianze totali implicite** (volatilità implicita al quadrato per tempo a scadenza), aggiungendo punti sintetici a scadenza zero uguali a 0.
  - I prezzi interpolati sono poi corretti per evitare l'arbitraggio statico come in [6] (Cohen, Reisinger, Wang, "Detecting and repairing arbitrage…", bibliografia p. 35).
- Stessa pagina, schema alternativo di confronto: punti sintetici a scadenza zero (prezzi = valore intrinseco) e a moneyness estreme (prezzo = forward scontato a sinistra, nullo a destra); normalizzazione dei prezzi per il forward scontato; spline cubiche monotone in log-forward moneyness e interpolazione lineare nel tempo. I risultati non cambiano significativamente.
- MM2023, p. 28, Sez. 6.4: per il neural-SDE si usa lo stesso algoritmo (vol implicita lineare nello spazio, varianza totale lineare nel tempo).

**Deduzione mia**
- Nessuna oltre a quanto riportato.

## D10

**Dalla fonte**
- CRW2020, p. 6, Sez. 2.3 ("Shape constraints of the call price surface"): si definiscono M_{T_i} = S_{T_i}/F_i, k^i_j = K^i_j/F_i, c^i_j = C^i_j/(D_iF_i) e si lavora su queste quantità "normalised"; la funzione call normalizzata è c(T,k) := E^Q[(M_T − k)^+ | F_0] (eq. (2)).
- CRW2020, p. 7, Sez. 2.3: si nota che lim_{k↓0} c(T,k) = 1 e 0 ≤ c(T,k) ≤ 1; l'insieme di forma S è l'eq. (3) e la condizione sui prezzi finiti l'eq. (4).
- CRW2020, p. 7, Sez. 2.3: rivedendo la costruzione di Cousot, si aumentano i dati con il prezzo di una call con strike 0 per ogni scadenza: K^i_0 = 0 e C^i_0 = F_i, ovvero k^i_0 = 0 e c^i_0 = 1. "This augmentation is necessary to check arbitrage relationships between call options and forwards."

**Deduzione mia**
- La call con strike zero rappresenta in forma normalizzata il forward (c = 1), così i vincoli lineari (spread, butterfly) possono includere anche le relazioni tra call e forward. Noto che nel testo C^i_0 = F_i, mentre con la normalizzazione c = C/(DF) il valore c^i_0 = 1 corrisponderebbe a C^i_0 = D_iF_i: riporto quanto scritto nella fonte senza correggerlo.

## D11

**Dalla fonte**
- Nessuna fonte fornisce il calcolo numerico; MM2023 (p. 26, Sez. 6.3) usa la conversione da delta a log-forward moneyness per costruire la griglia (con volatilità simbolica 0.1), ma i valori di questa domanda (σ = 0.15) sono diversi.

**Output dello strumento T2** (operazione `strike_from_delta`, input delta 0.25, sigma 0.15, maturity 0.1643835616438356, forward 6400; riportato esattamente):
- `"k": 0.04286932926842735`
- `"strike": 6680.329546459674`

**Deduzione mia**
- k = 0.04286932926842735, strike = 6680.329546459674 (strike sopra il forward, coerente con una delta call 0.25 OTM). Secondo la documentazione dello strumento, la delta è forward e non scontata.

## D12

**Dalla fonte**
- MM2023, p. 26, Sez. 6.3: i dati di mercato sono generalmente densi attorno al punto ATM per le scadenze brevi e si allargano al crescere della scadenza; per questo "the most cunning fixed grid should be in delta".
- MM2023, p. 5, Sez. 3.1.1 ("Implied Volatility anchor points"): i punti di ancoraggio possono avere come seconda coordinata log-forward moneyness fissa, delta fissa o (equivalentemente) rapporto fisso tra log-forward moneyness e radice del tempo a scadenza; poiché i dati sono più densi attorno all'ATM per le scadenze brevi e si allargano per scadenze crescenti, la griglia a delta fissa è generalmente preferita: implica una griglia in log-forward moneyness di forma triangolare, con un intervallo che parte dal punto ATM e si allarga al crescere del tempo a scadenza.

**Deduzione mia**
- La griglia in delta segue quindi la distribuzione effettiva degli strike quotati, evitando nodi in zone senza dati per le scadenze brevi.

## D13

**Dalla fonte**
- M2022, p. 16, Sez. 5.2.1 ("Before the 1st maturity"): per t < T1 si pone θ_t = λθ1, ψ_t = λψ1, ρ_t = ρ1, con λ = t/T1 < 1. La procedura viene da [3] (Corbetta et al. 2019), sezioni 5.2 e 5.3 (p. 16, Sez. 5.2).
- M2022, pp. 16–17: θ e ψ crescono mentre ρ è costante; insieme alla calibrazione priva di arbitraggio sulla prima scadenza, ciò garantisce l'assenza di arbitraggio. La volatilità implicita alle scadenze t e T1 è la stessa a k fissato, quindi le varianze totali crescono con la scadenza (niente calendario) e non c'è butterfly perché la smile a T1 è priva di butterfly.
- M2022, p. 17: confrontando la formula eSSVI a T1 e a t, se k = k̃ (cioè K̃ = K F_0(t)/F_0(T1)) allora eSSVI(K̃, t) = λ eSSVI(K, T1) = (t/T1) eSSVI(K, T1).

**Deduzione mia**
- La varianza totale a t è un riscalamento per t/T1 di quella a T1: la volatilità implicita in funzione di k è identica, quindi la forma della smile (e la sua assenza di butterfly) è ereditata da T1, e la varianza totale cresce linearmente in t fino a T1.
