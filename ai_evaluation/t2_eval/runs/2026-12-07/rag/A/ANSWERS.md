# Risposte

## D01

**Dalla fonte**
- GJ2014, PDF p. 14, sezione "Surface SVI: A surface free of static arbitrage", Teorema `thm:Butterfly` (citato come Theorem 4.2 in M2022, PDF p. 2 e p. 3): la superficie SSVI è priva di arbitraggio butterfly se, per ogni θ > 0:
  1. θφ(θ)(1+|ρ|) < 4;
  2. θφ(θ)²(1+|ρ|) ≤ 4.
- GJ2014, PDF p. 15, stessa sezione, Lemma successivo al Remark: la superficie è priva di butterfly arbitrage *solo se* θφ(θ)(1+|ρ|) ≤ 4; se vale l'uguaglianza = 4, serve anche θφ(θ)²(1+|ρ|) ≤ 4. Quindi la condizione 1 è necessaria e la 2 è "tight" (il teorema è "almost if-and-only-if").
- GJ2014, PDF p. 15, Remark: forma equivalente in parametri SVI-JW: √(v_t t)·max(p_t, c_t) < 2 e (p_t+c_t)·max(p_t, c_t) ≤ 2 per ogni t > 0.
- GJ2014, PDF p. 16, Remark `rem:AsymptoticSlopes`: θφ(θ)(1+|ρ|) ≤ 4 corrisponde al limite superiore 2 sulla pendenza asintotica di Lee.
- M2022, PDF p. 3, sezione "The Gatheral-Jacquier (GJ) no Butterfly arbitrage sufficient conditions": nella notazione ψ = θφ le condizioni diventano ψ ≤ 4/(1+|ρ|) (necessaria, legata alla moment formula di Lee) e ψ² ≤ 4θ/(1+|ρ|) =: f_GJ(θ,|ρ|) (sufficiente insieme alla precedente).

**Deduzione mia**
- Con ψ = θφ, la condizione 2 θφ²(1+|ρ|) ≤ 4 equivale a ψ² ≤ 4θ/(1+|ρ|), coerente con la riscrittura di M2022. Le condizioni sono sufficienti ma non necessarie (la 2 non è necessaria in generale).

## D02

**Dalla fonte**
- MM2023, PDF p. 26, sezione "Numerical experiments", sottosezione "Coverage performances of the short-term model-free VaR": dati S&P500 di fine giornata (database fornito a Zeliade dal progetto Clearify). Prima si rimuovono le opzioni con volume 0; poi si usa la put-call parity sui prezzi mid per estrarre forward e fattori di sconto per ogni scadenza quotata che abbia almeno due coppie put-call.
- Stessa pagina: si scartano tutte le call che non rispettano DF_t(T)(F_t(T)−K)^+ ≤ C_t(T,K) ≤ DF_t(T)F_t(T) e tutte le put che non rispettano DF_t(T)(K−F_t(T))^+ ≤ P_t(T,K) ≤ DF_t(T)K. Le put rimaste vengono trasformate in call e i calcoli successivi sono fatti su prezzi call.
- MM2023, PDF p. 28, sottosezione "Practical implementation of the neural-SDE model": si usano gli stessi dati e forward/sconti calcolati "similarly".
- MM2023, PDF p. 27 e p. 29: per gli scenari futuri si assumono tassi risk-free costanti nel MPOR: DF_{t+h}(τ) = DF_t(τ) e F_{t+h}(τ) = (S_{t+h}/S_t)·F_t(τ).

**Deduzione mia**
- Le scadenze con meno di due coppie put-call non permettono la stima di forward/sconto e quindi, presumibilmente, non sono utilizzabili; la fonte non lo dice esplicitamente. La fonte non specifica il metodo di regressione/stima esatto usato sulla parity.

## D03

**Dalla fonte**
- MM2023, PDF p. 26, sezione "Numerical experiments": il forward e lo sconto si ricavano dalla put-call parity (sui mid). Lo strumento T2 applica la parity alle coppie bid/ask.

**Output dello strumento T2** (`parity_forward`, method `interval_trimmed`, riportato esattamente):
```
"result": {
  "method": "interval_trimmed",
  "pairs": 6,
  "F": 6412.373236768054,
  "D": 0.997529,
  "interval": [
   6411.1511043789205,
   6413.595369157188
  ],
  "trimmed_per_side": 0,
  "feasible": true,
  "share_pairs_consistent": 1.0,
  "dispersion_mad": 0.022154744373438007
 }
```
- Forward: 6412.373236768054
- Intervallo: [6411.1511043789205, 6413.595369157188]
- Intervalli compatibili: sì (`feasible: true`, `share_pairs_consistent: 1.0`, nessuna coppia scartata: `trimmed_per_side: 0`).

**Deduzione mia**
- Gli intervalli di forward ammissibili delle 6 coppie (da bid/ask) hanno intersezione non vuota, quindi le quotazioni sono coerenti con un unico forward; la dispersione (MAD ≈ 0.022) è piccola.

## D04

**Dalla fonte**
- MM2023, PDF p. 26, sezione "Numerical experiments", sottosezione "Coverage performances of the short-term model-free VaR": per ottenere prezzi storici normalizzati si calcolano prezzi sintetici su una griglia fissa di time-to-maturity e log-forward moneyness. La griglia è definita in delta: 17 punti di delta da 0.015 a 0.985, convertiti in log-forward moneyness usando una volatilità simbolica di 0.1, sulle scadenze di 2, 5, 10, 21, 42, 63, 126 e 252 giorni. La griglia così non è costante in log-forward moneyness tra scadenze diverse.
- MM2023, PDF p. 27: i fattori di rischio FHS sono lo spot e i 17×8 punti della griglia di volatilità implicita.
- MM2023, PDF p. 26: i prezzi interpolati sono poi corretti per eliminare l'arbitraggio statico come in CRW2020.
- MM2023, PDF p. 28: la stessa griglia è usata per calibrare i fattori G del modello neural-SDE.

**Deduzione mia**
- La griglia ha quindi 17 × 8 = 136 nodi; il range in moneyness si allarga con la scadenza (forma triangolare, cfr. MM2023 p. 5). La fonte non elenca esplicitamente i 17 valori intermedi di delta.

## D05

**Dalla fonte**
- M2022, PDF p. 16, sezione "Interpolation and extrapolation", sottosezione "Interpolation": date due scadenze calibrate T_1 < T_2 con parametri (ρ_1,θ_1,ψ_1) e (ρ_2,θ_2,ψ_2), per t ∈ [T_1,T_2] si pone, con λ = (t−T_1)/(T_2−T_1):
  - θ_t = (1−λ)θ_1 + λθ_2
  - ψ_t = (1−λ)ψ_1 + λψ_2
  - ψ_t ρ_t = (1−λ)ψ_1ρ_1 + λψ_2ρ_2
- Origine dello schema: "Similarly to what is done in section 5.1.2 of" Corbetta et al. (`corbetta2019robust`).
- Stessa pagina, verifica calendar spread: per T_1 ≤ t < u ≤ T_2, θ_u > θ_t; la condizione sufficiente ψ_uθ_t − ψ_tθ_u ≤ 0 diventa (μ−λ)(ψ_2θ_1 − ψ_1θ_2) ≤ 0, vera perché le due fette calibrate sono prive di arbitraggio; la condizione necessaria ψ_u(1±ρ_u) − ψ_t(1±ρ_t) > 0 diventa (μ−λ)(ψ_2(1±ρ_2) − ψ_1(1±ρ_1)) > 0, anch'essa vera.
- M2022, PDF p. 2, Introduzione: i parametri si interpolano/estrapolano *linearmente* e ciò produce una superficie priva di arbitraggio.

**Deduzione mia**
- È lineare in θ, ψ e nel prodotto ψρ (non in ρ direttamente): ρ_t = [(1−λ)ψ_1ρ_1 + λψ_2ρ_2]/ψ_t. La parte della dimostrazione relativa all'assenza di butterfly per la fetta interpolata non era nei passaggi consultati.

## D06

**Dalla fonte**
- GJ2014, PDF p. 4, sezione "Butterfly arbitrage", Definizione `def:ButterflyArb`: una fetta è priva di arbitraggio butterfly se la densità corrispondente è non negativa.
- GJ2014, PDF p. 4, equazione `eq:gBut`: g(k) := (1 − k w'(k)/(2w(k)))² − (w'(k)²/4)(1/w(k) + 1/4) + w''(k)/2.
- GJ2014, PDF p. 4, Lemma `lem:NoButterflyArb`: una fetta è priva di arbitraggio butterfly se e solo se g(k) ≥ 0 per ogni k ∈ ℝ e lim_{k→+∞} d_+(k) = −∞, con d_±(k) = −k/√w(k) ± √w(k)/2.
- Dimostrazione (stessa pagina): la densità è p(k) = g(k)/√(2πw(k)) · exp(−d_−(k)²/2) (Breeden-Litzenberger); la condizione asintotica equivale a prezzi call che tendono a 0 per k → +∞.

**Deduzione mia**
- Poiché il fattore che moltiplica g(k) in p(k) è strettamente positivo, la positività della densità equivale a g ≥ 0; la condizione sul limite garantisce che p integri a uno. I numeri del lemma e dell'equazione non sono visibili nei passaggi (solo le etichette LaTeX).

## D07

**Dalla fonte**
- M2022, PDF p. 3, sezione "No arbitrage conditions for the eSSVI model", sottosezione "Calendar spread arbitrage": un arbitraggio di calendario si ha quando, detenendo due call con scadenze diverse e stessa moneyness, c'è certezza di non perdere e possibilità non nulla di un payoff positivo. In generale l'assenza è garantita dal requisito che la funzione prezzo call sia non decrescente nella time-to-maturity a moneyness fissata.
- Stessa pagina: per due fette SSVI (ρ_1,θ_1,ψ_1), (ρ_2,θ_2,ψ_2), condizioni di Hendriks-Martini (Proposizione 3.5): necessarie θ_2 > θ_1 e ψ_2 > ψ_1·max((1+ρ_1)/(1+ρ_2), (1−ρ_1)/(1−ρ_2)) ≥ ψ_1; sufficienti: le precedenti più ψ_2 ≤ (ψ_1/θ_1)θ_2 (o l'alternativa (ρ_1 − (ψ_2/ψ_1)ρ_2)² ≤ (θ_2/θ_1 − 1)(ψ_2²θ_1/(ψ_1²θ_2) − 1)). M2022 sceglie ψ_2 ≤ (ψ_1/θ_1)θ_2 perché più trattabile.
- Conferma in GJ2014, PDF p. 3, Lemma `lem:noCalendarArb`: con dividendi proporzionali, assenza di calendar arbitrage ⇔ ∂_t w(k,t) ≥ 0.

**Deduzione mia**
- Condizione sui prezzi: C non decrescente in T a moneyness fissata, che in termini di varianza totale equivale (GJ2014) a w crescente in t per k fissato.

## D08

**Dalla fonte**
- No. M2023, PDF p. 1, Introduzione: la traduzione della condizione di no butterfly arbitrage nello spazio delta è "essentially an open one"; l'articolo non la affronta ma considera una condizione più debole (le mappe k → d_{1,2}(k, σ̂(k)) decrescenti) e ottiene una parametrizzazione esplicita delle smile in delta che la soddisfano.
- M2023, PDF p. 4, sezione "No butterfly arbitrage in the delta notation": non si raggiunge la parametrizzazione dell'insieme Σ_A delle smile senza butterfly arbitrage, ma solo dell'insieme più grande di smile che soddisfano le due condizioni su d_1 e d_2 (condizioni necessarie di Fukasawa, Theorem 2.8 di Fukasawa, richiamate in un Remark a p. 4).
- M2023, PDF p. 19, Conclusione: si ottiene una parametrizzazione dipendente da un numero reale e tre funzioni positive che garantisce le condizioni di "weak no arbitrage" di Fukasawa; caratterizzare le smile in delta senza butterfly arbitrage resta un problema aperto.

**Deduzione mia**
- La parametrizzazione copre un sovrainsieme delle smile senza arbitraggio butterfly: garantisce solo condizioni necessarie, non l'assenza di arbitraggio.

## D09

**Dalla fonte**
- MM2023, PDF p. 26, sezione "Numerical experiments": si calcolano prima le volatilità implicite dai prezzi reali; nella direzione della log-forward moneyness si interpola linearmente (i dati sono abbastanza densi); nella direzione del tempo a scadenza si interpolano linearmente le varianze totali implicite (vol² × time-to-maturity), aggiungendo punti sintetici a scadenza zero con valore 0. I prezzi interpolati sono poi corretti per l'arbitraggio statico secondo CRW2020.
- MM2023, PDF p. 26 (seguito): schema alternativo di confronto: punti sintetici a scadenza zero (prezzi = valore intrinseco) e a moneyness estreme (prezzo = forward scontato a sinistra, nullo a destra), normalizzazione per il forward scontato, spline cubiche monotone in log-forward moneyness e interpolazione lineare nel tempo; i risultati non cambiano significativamente.
- MM2023, PDF p. 28: per il neural-SDE si usa lo stesso algoritmo (interpolazione lineare della vol implicita nella dimensione spaziale e lineare della varianza totale nel tempo).

**Deduzione mia**
- L'interpolazione lineare della varianza totale con punto zero a T=0 è non decrescente nel tempo se lo sono i dati, coerentemente con la condizione di no calendar arbitrage; residui di arbitraggio vengono comunque rimossi con la riparazione CRW2020.

## D10

**Dalla fonte**
- CRW2020, PDF p. 6, sezione "Shape constraints of the call price surface": si definiscono M_{T_i} = S_{T_i}/F_i, k^i_j = K^i_j/F_i (strike normalizzato), c^i_j = C^i_j/(D_i F_i) (prezzo call normalizzato). Senza arbitraggio statico esiste Q tale che c^i_j = E^Q[(M_{T_i} − k^i_j)^+ | F_0]; si definisce la funzione call normalizzata c(T,k) := E^Q[(M_T − k)^+ | F_0]. Si lavora su M, k, c.
- CRW2020, PDF p. 7, stessa sezione: rivedendo la costruzione di Cousot (Def. 2.1–2.3), si aggiunge per ogni scadenza una call con strike 0: K^i_0 = 0, C^i_0 = F_i, cioè k^i_0 = 0 e c^i_0 = 1. Questa aggiunta "is necessary to check arbitrage relationships between call options and forwards". Si definiscono poi le pendenze β(i_1,j_1;i_2,j_2) = (c^{i_1}_{j_1} − c^{i_2}_{j_2})/(k^{i_1}_{j_1} − k^{i_2}_{j_2}) usate nelle strategie test.
- CRW2020, PDF p. 13: i prezzi riparati si riportano a scala con Ĉ = ĉ D_i F_i.
- CRW2020, PDF p. 5, "Assumptions": D_i e F_i sono osservati (bond zero coupon e forward liquidi).

**Deduzione mia**
- La call a strike zero vale il forward scontato (c=1 in forma normalizzata) e funge da ancoraggio: permette di includere nei vincoli lineari (pendenze β, spread verticali) i limiti rispetto al forward, ad es. che la pendenza tra k=0 e il primo strike non sia inferiore a −1.

## D11

**Output dello strumento T2** (`strike_from_delta`, riportato esattamente):
```
"result": {
  "k": 0.04286932926842735,
  "strike": 6680.329546459674
 }
```
- k = 0.04286932926842735
- strike = 6680.329546459674

**Dalla fonte**
- M2023, PDF p. 1, Introduzione: la delta è δ(k) := N(d_1(k, σ̂(k))), con k log-forward moneyness (delta forward, non scontata).

**Deduzione mia**
- k > 0 (strike sopra il forward 6400), coerente con una call OTM di delta 0.25.

## D12

**Dalla fonte**
- MM2023, PDF p. 5, sezione "Introduction", sottosezione "Implied Volatility anchor points": i punti possono essere scelti in log-forward moneyness fissa, delta fissa o rapporto fisso k/√T; poiché i dati di mercato sono più densi attorno all'ATM per le scadenze brevi e si allargano al crescere della scadenza, si preferisce generalmente la griglia a delta fissa: essa implica una griglia in log-forward moneyness di forma triangolare, con range che parte dall'ATM e si allarga con la time-to-maturity.
- MM2023, PDF p. 26, "Numerical experiments": per lo stesso motivo "the most cunning fixed grid should be in delta" (17 delta da 0.015 a 0.985, vol simbolica 0.1); la griglia non è costante in log-forward moneyness tra scadenze diverse.
- MM2023, PDF p. 24: le opzioni sono generalmente backtestate a log-forward moneyness (o delta) e time-to-maturity fisse, non a contratto fisso.

**Deduzione mia**
- La griglia in delta segue la naturale dispersione dei dati (circa ∝ σ√T), evitando punti molto lontani dai dati quotati alle scadenze brevi e punti troppo concentrati alle lunghe.

## D13

**Dalla fonte**
- M2022, PDF p. 17, sezione "Interpolation and extrapolation", sottosezione "Before the 1st maturity": per t < T_1 si pone θ_t = λθ_1, ψ_t = λψ_1, ρ_t = ρ_1 con λ = t/T_1 < 1.
- Stessa pagina: θ e ψ crescenti con ρ costante, insieme alla calibrazione senza arbitraggio della prima scadenza, garantiscono l'assenza di arbitraggio. Infatti la volatilità implicita su t e T_1 coincide a k fissato, quindi le varianze totali sono crescenti in maturità e non può esserci arbitraggio butterfly dato che la smile su T_1 ne è priva.
- Dimostrazione (p. 17): eSSVI(K̃,t) = λ·eSSVI(K,T_1) = (t/T_1)·eSSVI(K,T_1) quando k = k̃, cioè K̃ = K F_0(t)/F_0(T_1).
- Per confronto, M2022 p. 17 "After the last maturity": θ_t estrapolato linearmente con l'ultima pendenza, ψ_t = ψ_N, ρ_t = ρ_N.

**Deduzione mia**
- Poiché w(k,t) = (t/T_1) w(k,T_1), la vol implicita σ² = w/t è la stessa di T_1: la smile in k è identica a quella della prima scadenza (priva di butterfly) e la varianza totale cresce linearmente in t verso 0 per t → 0 (nessun calendar arbitrage).
