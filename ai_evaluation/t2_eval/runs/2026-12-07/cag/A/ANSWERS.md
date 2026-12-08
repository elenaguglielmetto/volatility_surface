# Risposte — valutazione T2

Nota sulla numerazione: il testo delle fonti riporta le etichette LaTeX (es. `thm:Butterfly`) ma non sempre il numero stampato. Dove il numero è citato esplicitamente in un'altra fonte lo riporto con la fonte; altrimenti lo indico come deduzione.

## D01

**Dalla fonte**
- GJ2014, PDF p. 14, Sezione "Surface SVI: A surface free of static arbitrage", Teorema `thm:Butterfly`: la superficie SSVI w(k,θ_t) = (θ_t/2){1 + ρφ(θ_t)k + sqrt((φ(θ_t)k + ρ)^2 + (1−ρ^2))} è priva di arbitraggio butterfly se, per ogni θ > 0:
  1. θφ(θ)(1+|ρ|) < 4;
  2. θφ(θ)^2(1+|ρ|) ≤ 4.
- GJ2014, PDF p. 15, Lemma successivo (proof by asymptotics of g): la condizione 1 (nella forma θφ(θ)(1+|ρ|) ≤ 4) è necessaria e la condizione 2 è "tight" ("Theorem … is almost if-and-only-if").
- GJ2014, PDF p. 16, Remark `rem:AsymptoticSlopes`: la condizione θφ(θ)(1+|ρ|) ≤ 4 corrisponde al limite superiore 2 della pendenza asintotica di Lee.
- GJ2014, PDF p. 15 (fine dimostrazione): la condizione 1 garantisce anche lim_{k→+∞} d_+(k) = −∞ richiesto dal Lemma `lem:NoButterflyArb`.
- GJ2014, PDF p. 15, Remark: forma equivalente nei parametri SVI-JW: sqrt(v_t t)·max(p_t,c_t) < 2 e (p_t+c_t)·max(p_t,c_t) ≤ 2 per ogni t > 0.
- M2022, PDF p. 2 e p. 3 (sez. "The Gatheral-Jacquier (GJ) no Butterfly arbitrage sufficient conditions") identifica questo risultato come "Theorem 4.2" di GJ2014 e lo riscrive con ψ = θφ: necessaria ψ ≤ 4/(1+|ρ|); sufficiente anche ψ^2 ≤ 4θ/(1+|ρ|).

**Deduzione mia**
- Il numero "Teorema 4.2" è preso dalla citazione di M2022; in GJ2014 compare solo l'etichetta. Le condizioni sono solo sufficienti (non necessarie), con la prima quasi necessaria.

## D02

**Dalla fonte**
- MM2023, PDF p. 26, Sezione "Coverage performances of the short-term model-free VaR" (sez. Numerical experiments): dati S&P500 di fine giornata (progetto Clearify). Procedura:
  - si eliminano le opzioni con volume 0;
  - si usa la put-call parity sui prezzi mid per estrarre ("extrapolate") forward e fattori di sconto per ogni scadenza quotata che abbia almeno due coppie put-call;
  - si eliminano le call che non rispettano DF_t(T)(F_t(T)−K)^+ ≤ C_t(T,K) ≤ DF_t(T)F_t(T) e le put che non rispettano DF_t(T)(K−F_t(T))^+ ≤ P_t(T,K) ≤ DF_t(T)K;
  - poi le put sono trasformate in call e tutti i calcoli successivi sono fatti su prezzi call.
- MM2023, PDF p. 28, Sezione "Practical implementation of the neural-SDE model": per il test neural-SDE si usano gli stessi dati e forward/fattori di sconto calcolati "similarly".
- MM2023, PDF p. 27 e p. 29: nell'orizzonte MPOR si assumono tassi privi di rischio costanti (DF_{t+h}(τ) = DF_t(τ), F_{t+h}(τ) = (S_{t+h}/S_t)F_t(τ)).

**Deduzione mia**
- La fonte non specifica il metodo numerico di stima (es. regressione) usato sulla parity; dice solo che si usa la put-call parity sui mid con almeno due coppie per scadenza (due coppie sono il minimo per identificare due incognite, F e DF).

## D03

**Dalla fonte (output dello strumento T2, riportato esattamente)**
Operazione `parity_forward`, metodo `interval_trimmed`:
```
"method": "interval_trimmed",
"pairs": 6,
"F": 6412.373236768054,
"D": 0.997529,
"interval": [6411.1511043789205, 6413.595369157188],
"trimmed_per_side": 0,
"feasible": true,
"share_pairs_consistent": 1.0,
"dispersion_mad": 0.022154744373438007
```
- Forward: 6412.373236768054
- Intervallo: [6411.1511043789205, 6413.595369157188]
- Compatibilità: `feasible: true`, `share_pairs_consistent: 1.0` (tutte le 6 coppie compatibili), nessuna coppia scartata (`trimmed_per_side: 0`).

Collegamento con le fonti: MM2023, PDF p. 26, usa la put-call parity sui prezzi mid per estrarre forward e sconti.

**Deduzione mia**
- Gli intervalli bid/ask delle sei coppie hanno un'intersezione non vuota; il forward riportato è il punto centrale dell'intervallo comune (6412.37 ≈ media degli estremi). Lo sconto è stato fornito come input, non stimato.

## D04

**Dalla fonte**
- MM2023, PDF p. 26, Sezione "Coverage performances of the short-term model-free VaR": per ottenere prezzi storici normalizzati si calcolano prezzi sintetici su una griglia fissa di time-to-maturity e log-forward moneyness, costruita in delta:
  - 17 punti delta da 0.015 a 0.985;
  - la log-forward moneyness corrispondente è calcolata con una volatilità "simbolica" di 0.1;
  - scadenze: 2, 5, 10, 21, 42, 63, 126 e 252 giorni;
  - la griglia quindi non è costante in log-forward moneyness tra scadenze diverse.
- MM2023, PDF p. 27: i fattori di rischio FHS includono i 17 × 8 punti della griglia di volatilità implicita.
- MM2023, PDF p. 26: i prezzi interpolati sono poi corretti per evitare arbitraggio statico secondo CRW2020.

**Deduzione mia**
- La fonte non dice se i 17 punti delta sono equispaziati; non lo assumo.

## D05

**Dalla fonte**
- M2022, PDF p. 16, Sezione "Interpolation and extrapolation": le metodologie sono riprese da Corbetta et al. 2019 ("taken from \cite{corbetta2019robust}").
- M2022, PDF p. 16, Sottosezione "Interpolation": dati (ρ_1,θ_1,ψ_1) su T_1 e (ρ_2,θ_2,ψ_2) su T_2, per t ∈ [T_1,T_2], "similarly to what is done in section 5.1.2" di corbetta2019robust:
  - θ_t = (1−λ)θ_1 + λθ_2
  - ψ_t = (1−λ)ψ_1 + λψ_2
  - ψ_tρ_t = (1−λ)ψ_1ρ_1 + λψ_2ρ_2
  con λ = (t−T_1)/(T_2−T_1).
- Stessa pagina: per T_1 ≤ t < u ≤ T_2 si verifica θ_u > θ_t; la condizione sufficiente ψ_uθ_t − ψ_tθ_u ≤ 0 diventa (μ−λ)(ψ_2θ_1 − ψ_1θ_2) ≤ 0; la seconda condizione necessaria diventa (μ−λ)(ψ_2(1±ρ_2) − ψ_1(1±ρ_1)) > 0; entrambe valgono perché le due fette calibrate sono prive di arbitraggio.
- M2022, PDF p. 16: le condizioni butterfly al tempo t sono dimostrate in corbetta2019robust.

**Deduzione mia**
- L'interpolazione è lineare in θ, ψ e nel prodotto ψρ (non direttamente in ρ): ρ_t si ricava come rapporto. M2022 non dimostra da sé l'assenza di butterfly per la fetta interpolata, ma rinvia alla fonte originale.

## D06

**Dalla fonte**
- GJ2014, PDF p. 4, Sezione "Butterfly arbitrage" (sez. 2, "Characterisation of static arbitrage"):
  - Definizione `def:ButterflyArb`: una fetta è priva di arbitraggio butterfly se la densità corrispondente è non negativa.
  - Si definisce (eq. `eq:gBut`) g(k) := (1 − k w'(k)/(2w(k)))^2 − (w'(k)^2/4)(1/w(k) + 1/4) + w''(k)/2.
  - Lemma `lem:NoButterflyArb`: una fetta è priva di arbitraggio butterfly se e solo se g(k) ≥ 0 per ogni k ∈ ℝ e lim_{k→+∞} d_+(k) = −∞, con d_±(k) = −k/sqrt(w(k)) ± sqrt(w(k))/2.
  - Dimostrazione: con Breeden-Litzenberger, p(k) = g(k)/sqrt(2πw(k)) · exp(−d_−(k)^2/2); la condizione limite equivale ai prezzi call che tendono a 0 per k → ∞.
- GJ2014, PDF p. 4: si assume k ↦ w(k,t) almeno di classe C^2.

**Deduzione mia**
- Dalla struttura delle sezioni, il lemma sta nella sottosezione 2.2; il numero stampato (verosimilmente Lemma 2.2) non è riportato nel testo a mia disposizione.

## D07

**Dalla fonte**
- M2022, PDF p. 3, Sottosezione "Calendar spread arbitrage": un arbitraggio di calendario si ha quando, detenendo due Call con scadenze diverse e stessa moneyness, c'è certezza di non perdere e possibilità non nulla di un payoff positivo. In generale l'assenza è garantita richiedendo che la funzione prezzo Call sia non decrescente nel time-to-maturity a moneyness fissata.
- Stessa pagina, per due fette SSVI (ρ_1,θ_1,ψ_1), (ρ_2,θ_2,ψ_2) (Hendriks-Martini, Proposizione 3.5):
  - necessarie: θ_2 > θ_1; ψ_2 > ψ_1·max((1+ρ_1)/(1+ρ_2), (1−ρ_1)/(1−ρ_2)) ≥ ψ_1;
  - sufficienti: le necessarie più ψ_2 ≤ (ψ_1/θ_1)θ_2 (oppure la condizione quadratica alternativa). M2022 sceglie ψ_2 ≤ (ψ_1/θ_1)θ_2 perché più trattabile.

**Deduzione mia**
- Nessuna aggiunta: la condizione sui prezzi call è la monotonia non decrescente nel time-to-maturity a moneyness fissata.

## D08

**Dalla fonte**
- No. M2023, PDF p. 1 (Introduction): la questione di come la condizione di non arbitraggio butterfly si traduca nello spazio delta è "essentially an open one"; gli autori non trattano il non arbitraggio butterfly in delta, ma una condizione più debole (le mappe k → d_{1,2}(k, σ̂(k)) decrescenti).
- M2023, PDF p. 4 (sez. "No butterfly arbitrage in the delta notation"): non si raggiunge la parametrizzazione dell'insieme Σ_A delle smile prive di arbitraggio butterfly; si parametrizza l'insieme più grande delle smile che soddisfano le due condizioni su d_1 e d_2.
- M2023, PDF p. 13, Teorema `theoParamT1` ("Parametrization of weak arbitrage-free smiles"): ogni σ(δ) ∈ Σ_WA quasi ovunque differenziabile si parametrizza con un numero reale δ̃ ∈ ]1/2,1[ e tre funzioni positive λ, μ, α (α a valori in ]0,1[), con condizioni di integrabilità/limite.
- M2023, PDF p. 19, Conclusion: resta aperto caratterizzare la sottofamiglia delle smile in delta prive di arbitraggio butterfly.

**Deduzione mia**
- La parametrizzazione copre un insieme più ampio (Σ_WA ⊇ Σ_A): garantisce solo il "weak" no-arbitrage (condizioni necessarie di Fukasawa), non l'assenza di arbitraggio butterfly.

## D09

**Dalla fonte**
- MM2023, PDF p. 26, Sezione "Coverage performances of the short-term model-free VaR":
  - moneyness: si calcolano volatilità implicite dai prezzi reali e si interpola linearmente nella direzione della log-forward moneyness, perché i dati sono abbastanza densi;
  - tempo: si interpola sulle varianze totali implicite (volatilità al quadrato per time-to-maturity), aggiungendo punti sintetici per scadenza zero pari a 0, e poi interpolando linearmente;
  - i prezzi interpolati sono poi corretti per evitare arbitraggio statico come in CRW2020.
- MM2023, PDF p. 26: schema alternativo di confronto: punti sintetici a scadenza zero (prezzi = valore intrinseco) e a moneyness estreme (scontato del forward a sinistra, zero a destra), normalizzazione dei prezzi per il forward scontato, spline cubiche monotone in log-forward moneyness e interpolazione lineare nel tempo; i risultati non cambiano significativamente.
- MM2023, PDF p. 28: lo stesso schema (lineare in volatilità nello spazio, lineare in varianza totale nel tempo) è usato per il modello neural-SDE.

**Deduzione mia**
- Nessuna aggiunta rilevante.

## D10

**Dalla fonte**
- CRW2020, PDF p. 6, Sottosezione "Shape constraints of the call price surface": si definiscono M_{T_i} = S_{T_i}/F_i, k^i_j = K^i_j/F_i, c^i_j = C^i_j/(D_iF_i); assenza di arbitraggio statico richiede c^i_j = E^Q[(M_{T_i} − k^i_j)^+ | F_0]. La funzione call normalizzata è c(T,k) := E^Q[(M_T − k)^+ | F_0] (eq. `eq:call_function`). Si lavora su queste quantità normalizzate M, k, c.
- CRW2020, PDF p. 6: lim_{k↓0} c(T,k) = 1 e 0 ≤ c(T,k) ≤ 1.
- CRW2020, PDF p. 7: per ogni scadenza si aggiunge una call con strike zero: K^i_0 = 0 e C^i_0 = F_i, cioè k^i_0 = 0 e c^i_0 = 1. Motivazione: "This augmentation is necessary to check arbitrage relationships between call options and forwards." Si definiscono poi le pendenze β (eq. `eq:beta`) per le strategie test.
- CRW2020, PDF p. 8, tabella dei vincoli ridotti: ad esempio C2 richiede VS^i_{1,0} ≤ 1, vincolo che usa il punto a strike zero.

**Deduzione mia**
- Il punto (0,1) permette di esprimere in forma di pendenze (vertical spread, butterfly) anche i vincoli che coinvolgono il forward, come il limite di pendenza ≥ −1 vicino a k = 0.

## D11

**Dalla fonte (output dello strumento T2, riportato esattamente)**
Operazione `strike_from_delta` con delta 0.25, sigma 0.15, maturity 0.1643835616438356, forward 6400:
```
"k": 0.04286932926842735,
"strike": 6680.329546459674
```
- k = 0.04286932926842735
- strike = 6680.329546459674

Collegamento con le fonti: M2023, PDF p. 2, Remark `remarkFromDeltaToK`: k = (−N^{-1}(δ) + σ̂√T/2)·σ̂√T, con δ = N(d_1) delta forward non scontata (eq. `eqDefDelta`).

**Deduzione mia**
- Delta 0.25 < 0.5 dà k > 0, cioè strike sopra il forward (call OTM), coerente con l'output.

## D12

**Dalla fonte**
- MM2023, PDF p. 5, Sottosezione "Implied Volatility anchor points": i punti di ancoraggio possono essere scelti in log-forward moneyness fissa, delta fissa o rapporto fisso k/√τ. Poiché i dati di mercato sono più densi attorno all'ATM per le scadenze brevi e si allargano al crescere della scadenza, la griglia a delta fissa è generalmente preferita: implica una griglia in log-forward moneyness di forma triangolare, che parte dall'ATM e si allarga al crescere del time-to-maturity.
- MM2023, PDF p. 26: stessa motivazione nei test empirici ("the most cunning fixed grid should be in delta").

**Deduzione mia**
- Nessuna aggiunta.

## D13

**Dalla fonte**
- M2022, PDF p. 16, Sottosezione "Extrapolation": procedura presa da corbetta2019robust, sezioni 5.2 e 5.3; M2022 fornisce dimostrazioni complete.
- M2022, PDF p. 17, Sottosezione "Before the 1st maturity": per t < T_1:
  - θ_t = λθ_1
  - ψ_t = λψ_1
  - ρ_t = ρ_1
  con λ = t/T_1 < 1.
- Perché non c'è arbitraggio (stessa pagina): θ e ψ crescono mentre ρ è costante e la fetta T_1 è calibrata senza arbitraggio. La volatilità implicita a k fissato è la stessa su t e su T_1: con k = k̃ (K̃ = K·F_0(t)/F_0(T_1)) si ha eSSVI(K̃,t) = λ·eSSVI(K,T_1) = (t/T_1)·eSSVI(K,T_1). Quindi le varianze totali crescono con la scadenza (niente arbitraggio di calendario) e non c'è arbitraggio butterfly, perché la smile su T_1 non ne ha.

**Deduzione mia**
- La fetta estrapolata è la fetta T_1 riscalata in varianza totale di un fattore t/T_1 (volatilità implicita invariata), e tende a varianza zero per t → 0.
