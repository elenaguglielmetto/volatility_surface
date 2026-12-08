# Risposte — valutazione assistente T2

## D14

**Dalla fonte**
- CRW2020, p. 8, Sez. 2.3, **Proposizione 1 (Cousot)**: tutte le "test strategies" (spread verticali, calendar spread, calendar vertical spread, butterfly verticali e di calendario, Definizioni 1–2, pp. 7–8) sono non negative e tutti i test vertical spread sono ≤ 1 **se e solo se** esistono m misure risk-neutral {Q_{T_i}}, una per ciascuna scadenza, non decrescenti in ordine convesso (NDCO); inoltre le loro medie sono tutte uguali a M_0 = 1.
- CRW2020, p. 8, Sez. 2.3 (subito dopo la Prop. 1): insieme al teorema di Kellerer, la Proposizione 1 dà condizioni sufficienti per l'esistenza di una Q-martingala (quindi assenza di arbitraggio statico) in termini di vincoli sui prezzi delle test strategies; tali vincoli sono anche necessari se si ammettono strategie semi-statiche (Cousot, Appendice A del riferimento citato).
- CRW2020, p. 8, Sez. 2.4 "Constraints reduction": i vincoli di Cousot contengono ridondanze (es. VS^i_{j2,j1} ≥ 0 e VS^i_{j3,j2} ≥ 0 implicano VS^i_{j3,j1} ≥ 0); per localizzazione sulla superficie il numero di vincoli si riduce da O(N³) a O(m²N), perché i vincoli di forma (eq. (3)) riguardano solo limitatezza, positività, monotonia e convessità, proprietà locali.
- CRW2020, p. 9, **Tabella 1** ("The reduced set of static arbitrage constraints"): categorie C1 Outright (m vincoli), C2 Vertical spread (N+m), C3 Vertical butterfly (N−m), C4 Calendar spread (O(mN)), C5 Calendar vertical spread (O(mN)), C6.1 Calendar butterfly I – convessità di posizione assoluta (O(m²N)), C6.2 Calendar butterfly II – convessità di posizione relativa (O(m²N)).
- CRW2020, p. 8, **Proposizione 2**: se i vincoli C1–C6 sono soddisfatti, allora tutte le test strategies sono non negative e tutti i test vertical spread sono ≤ 1 (dimostrazione in Appendice B; localizzazione in Appendice A). Gli autori affermano quindi che il set ridotto implica i vincoli di Cousot ed è sufficiente e necessario a garantire l'assenza di arbitraggio.
- CRW2020, pp. 8–9, Sez. 3 "Arbitrage repair": i vincoli della Tabella 1 sono disuguaglianze lineari in al più tre prezzi call e si scrivono come A c ≥ b, con R ~ O(m²N) righe; sono ammissibili per costruzione. Se una riga non è soddisfatta c'è arbitraggio; si cerca la perturbazione ε "minima" tale che A(c+ε) ≥ b (problema di programmazione lineare).

**Deduzione mia**
- La Proposizione di Cousot traduce l'assenza di arbitraggio statico su un insieme finito di prezzi (anche non su griglia rettangolare) in un controllo puramente algebrico sui prezzi delle test strategies; la Tabella 1 serve a rendere quel controllo computazionalmente trattabile (meno vincoli, tutti lineari) senza perdere equivalenza, in modo da poterlo usare sia per **rilevare** l'arbitraggio (righe violate di A c ≥ b) sia come insieme di vincoli del LP di **riparazione**.

## D15

**Dalla fonte**
- M2023, p. 2, Sez. 2 "Notations and preliminaries", **Remark 2.1**: la coppia (δ(k), σ̂(k)) permette di ricavare la log-forward moneyness:
  k = ( −N⁻¹(δ(k)) + σ̂(k)√T / 2 ) · σ̂(k)√T.
- La delta è definita in M2023, p. 2, eq. (1): δ(k) := N(d₁(k, σ̂(k))).
- M2023, p. 6, Sez. 3, eq. (7): la stessa relazione è usata tramite la funzione l(δ) := (N⁻¹(δ) − σ(δ)√T/2) σ(δ)√T, con −k = l(δ(k)) (cfr. eq. (8), p. 7).

**Deduzione mia**
- La formula si ottiene invertendo d₁ = −k/(σ̂√T) + σ̂√T/2 con d₁ = N⁻¹(δ). È valida per la delta call "forward" N(d₁) come definita nell'articolo, a scadenza T fissata.

## D16

**Dalla fonte**
- M2023, p. 2, Sez. 2: per una scadenza T fissata, il prezzo Black-Scholes della call con strike F₀(T)eᵏ, forward F₀(T), fattore di sconto D₀(T) e volatilità implicita σ̂(k) è
  C_BS(k, σ̂(k)) = D₀(T)F₀(T)( N(d₁(k,σ̂(k))) − eᵏ N(d₂(k,σ̂(k))) ),
  con **d₁,₂(k, σ̂(k)) = −k / (σ̂(k)√T) ± σ̂(k)√T / 2** (formula non numerata).
- M2023, p. 2, **eq. (1)**: la delta è definita come δ(k) := N(d₁(k, σ̂(k))), dove N è la funzione di ripartizione gaussiana (p. 1, Sez. 1) e σ̂(k) è la volatilità implicita definita da C_BS(k, σ̂(k)) = C(k).

**Deduzione mia**
- La delta così definita non contiene il fattore di sconto D₀(T): è una delta "forward"/non scontata della call. In particolare d₂ = d₁ − σ̂(k)√T.

## D17

**Dalla fonte**
- M2023, p. 1, Sez. 1: la trasformazione da smile in strike a smile in delta è ben definita sotto l'ipotesi che la mappa k → δ(k) := N(d₁(k, σ̂(k))) sia decrescente.
- M2023, p. 6, Sez. 4, **Lemma 4.1**: l'insieme Σ_{k→δ} delle smile in delta ottenibili da una smile in strike è quello per cui esiste k → σ̂(k) con **k → d₁(k, σ̂(k)) strettamente decrescente e suriettiva** (e σ̂(k_{k→δ}(δ)) = σ(δ)).
- M2023, p. 6, Sez. 3, **Lemma 3.1**: Σ_{δ→k} (smile in delta convertibili in smile in strike) coincide con l'insieme delle smile per cui l(δ) (eq. (7)) è strettamente crescente e suriettiva.
- M2023, p. 7, **Proposizione 4.2**: Σ_{δ→k} = Σ_{k→δ} e δ_{δ→k} = δ_{k→δ}. Commento successivo (p. 7): una smile in strike trasformata in smile in delta può essere ritrasformata in una smile in strike che coincide necessariamente con quella iniziale; le smile in delta trasformabili senza ambiguità sono esattamente quelle la cui smile in k soddisfa la prima condizione necessaria di Fukasawa (d₁ decrescente e suriettiva). Eq. (10), p. 7: per ogni δ ∈ ]0,1[ esiste un unico k(δ) con δ = N(d₁(k(δ), σ(δ))).
- M2023, p. 3, Remark 2.2 ed eq. (3): la suriettività è legata alle ipotesi lim_{k→∞} d₁ = −∞ (e lim_{k→−∞} d₂ = +∞, eq. (5)), che garantiscono che la delta copra tutto ]0,1[ (p. 4, Prop. 2.3).

**Deduzione mia**
- Condizione operativa: d₁(k, σ̂(k)) strettamente decrescente in k e suriettiva su ℝ (equivalentemente δ(k) biiettiva da ℝ su ]0,1[). Secondo M2023 (p. 1; Remark 2.4, p. 4) questo è automaticamente vero per smile prive di arbitraggio butterfly che soddisfano anche le ipotesi del Remark 2.2.

## D18

**Dalla fonte (output dello strumento T2, operazione `coordinates`, riportato esattamente)**

Input: strike 6600, forward 6400, sigma 0.1245827980015196, maturity 0.0821917808219178.

```
"result": {
  "k": 0.030771658666753687,
  "w": 0.0012756882376345835,
  "d1": -0.8436879291309125,
  "d2": -0.8794047072279718,
  "delta": 0.19942190726013004
 }
```

- log-forward-moneyness k = 0.030771658666753687
- varianza totale w = 0.0012756882376345835
- d1 = -0.8436879291309125
- d2 = -0.8794047072279718
- delta = 0.19942190726013004

Le definizioni corrispondenti sono in M2023, p. 2, Sez. 2 (d₁,₂ = −k/(σ√T) ± σ√T/2) ed eq. (1) (δ = N(d₁)); la varianza totale w = σ²t è definita in GJ2014, p. 2, "Notations".

**Deduzione mia**
- Strike sopra il forward (k > 0), quindi call OTM con delta < 0.5, coerente con il valore ottenuto.

## D19

**Dalla fonte**
- MM2023, p. 26, Sez. 6.3 "Coverage performances of the short-term model-free VaR": schema principale = interpolazione lineare della volatilità implicita lungo la log-forward moneyness; lungo la scadenza, interpolazione lineare delle varianze totali implicite con punti sintetici a scadenza zero pari a 0; i prezzi interpolati sono poi corretti per eliminare l'arbitraggio statico come in CRW2020 (rif. [6]).
- MM2023, pp. 26–27, Sez. 6.3: **schema alternativo di confronto**: (i) aggiunta di punti sintetici a scadenza zero (prezzi pari al valore intrinseco) e per moneyness estreme (prezzi pari al forward scontato a sinistra e nulli a destra); (ii) normalizzazione di tutti i prezzi per il forward scontato; (iii) **spline cubiche monotone** lungo la log-forward moneyness e **interpolazione lineare** lungo la scadenza.
- MM2023, p. 27: "The final results reported in this section do not significantly change" — i risultati finali della sezione non cambiano in modo significativo.

**Deduzione mia**
- Lo schema alternativo lavora direttamente sui prezzi normalizzati anziché su volatilità/varianze totali; il fatto che i risultati non cambino suggerisce che le conclusioni sul VaR (copertura e prociclicità) non dipendono in modo critico dalla scelta di interpolazione. La fonte non riporta i numeri ottenuti con lo schema alternativo.

## D20

**Dalla fonte**
- GJ2014, p. 3, Sez. 2.1 "Calendar spread arbitrage", **Lemma 2.1**: **se i dividendi sono proporzionali al prezzo del sottostante**, la superficie di volatilità w è priva di arbitraggio di calendario se e solo se ∂_t w(k,t) ≥ 0 per ogni k ∈ ℝ e t > 0.
- GJ2014, pp. 3–4, dimostrazione: con dividendi proporzionali X_t = S_t/F_t è una martingala; a moneyness costante K₁/F_{t₁} = K₂/F_{t₂} = eᵏ, C₂/K₂ ≥ C₁/K₁, cioè i prezzi sono non decrescenti nella scadenza; poiché C_BS(k, w) è strettamente crescente in w, w(k,·) deve essere non decrescente a k fissato.
- GJ2014, p. 4, **Definizione 2.2**: w è priva di arbitraggio di calendario se ∂_t w(k,t) ≥ 0 per ogni k e t > 0. Varianza totale definita come w(k,t) = σ²_BS(k,t)·t (p. 2, "Notations").
- GJ2014, p. 3, Definizione 2.1: assenza di arbitraggio statico = assenza di arbitraggio di calendario + assenza di arbitraggio butterfly su ogni slice.

**Deduzione mia**
- In sintesi: varianza totale non decrescente nella scadenza a log-moneyness (forward) fissata, sotto l'ipotesi di dividendi proporzionali.

## D21

**Dalla fonte**
- MM2023, p. 26, Sez. 6.3: lungo la scadenza l'interpolazione è fatta sulle varianze totali implicite (vol² × tempo a scadenza), aggiungendo punti sintetici a scadenza zero pari a 0 e interpolando linearmente; p. 28, Sez. 6.4: "total variances' linear interpolation in the time direction".
- GJ2014, p. 3, Lemma 2.1 / p. 4, Def. 2.2: con dividendi proporzionali, assenza di arbitraggio di calendario ⇔ w(k,·) non decrescente per ogni k fissato.
- GJ2014, p. 22, Sez. 5.3, Lemma 5.1: date due slice prive di butterfly arbitrage con w(k,t₂) ≥ w(k,t₁) per ogni k, esiste un'interpolazione priva di arbitraggio statico (costruita interpolando i prezzi normalizzati C/K con un peso α_t, non la varianza totale).
- CRW2020, p. 9 (Tabella 1, C4 "Calendar spread") e p. 7 (Def. 1): il calendar spread è uno dei vincoli verificati; MM2023 (p. 26) applica comunque a valle la correzione di CRW2020.

**Deduzione mia**
- Se due scadenze T₁ < T₂ sono prive di arbitraggio di calendario, allora (GJ2014 Lemma 2.1) w(k,T₂) ≥ w(k,T₁) per ogni k. L'interpolazione lineare a k fissato dà w(k,t) = (1−λ)w(k,T₁) + λ w(k,T₂) con λ = (t−T₁)/(T₂−T₁) ∈ [0,1], quindi ∂_t w(k,t) = (w(k,T₂) − w(k,T₁))/(T₂−T₁) ≥ 0: w è non decrescente in t per ogni k, cioè la condizione di GJ2014 è soddisfatta su tutto [T₁,T₂] (e tra i nodi, per transitività, anche fra scadenze interpolate di intervalli diversi). Allo stesso modo il nodo sintetico w(k,0) = 0 ≤ w(k,T₁) rende monotono il tratto [0,T₁].
- Limiti: (i) la conclusione richiede l'ipotesi di dividendi proporzionali di GJ2014; (ii) vale a log-forward-moneyness fissata, mentre la griglia di MM2023 è fissa in delta e quindi varia in k con la scadenza (p. 26): occorre che l'interpolazione temporale sia fatta a k comune (dopo l'interpolazione in k), cosa che MM2023 non esplicita; (iii) l'interpolazione lineare in w non garantisce di per sé l'assenza di arbitraggio butterfly nelle slice intermedie (cosa che GJ2014 Lemma 5.1 ottiene con un altro schema), il che è coerente con la correzione successiva via CRW2020 in MM2023. MM2023 non enuncia esplicitamente questa dimostrazione: il collegamento è mio.

## D22

**Dalla fonte**
- MM2023, p. 26, Sez. 6.3: si identificano **17 punti di delta da 0.015 a 0.985**, calcolando la log-forward moneyness corrispondente con una volatilità simbolica di 0.1, sulla griglia di scadenze 2, 5, 10, 21, 42, 63, 126 e 252 giorni; la griglia non è quindi costante in log-forward moneyness al variare della scadenza. MM2023, p. 27: i fattori di rischio FHS sono i 17×8 punti della griglia di volatilità implicita.
- **La spaziatura dei 17 punti non è specificata nella fonte** (non si dice se sono equispaziati né si elencano i valori intermedi).

**Deduzione mia**
- Se fossero equispaziati, il passo sarebbe (0.985 − 0.015)/16 = 0.060625; ma questa è solo un'ipotesi non confermata dalla fonte.

## D23

**Dalla fonte**
- MM2023, p. 26, Sez. 6.3: nell'interpolazione temporale sulle varianze totali si aggiungono punti sintetici a scadenza zero pari a 0 e si interpola linearmente. (Nello schema alternativo, pp. 26–27, il punto a scadenza zero è dato in prezzi pari al valore intrinseco.)
- M2022, pp. 16–17, Sez. 5.2.1 "Before the 1st maturity": per t < T₁ si pone θ_t = λθ₁, ψ_t = λψ₁, ρ_t = ρ₁ con λ = t/T₁ < 1 (procedura ripresa dal riferimento [3], Sez. 5.2–5.3). M2022, p. 17: a k fissato eSSVI(K̃,t) = λ·eSSVI(K,T₁) = (t/T₁)·eSSVI(K,T₁) con K̃ = K F₀(t)/F₀(T₁); la volatilità implicita su t e T₁ è la stessa a k fissato, quindi le varianze totali crescono con la scadenza e non c'è butterfly arbitrage dato che la slice T₁ ne è priva.
- GJ2014, pp. 22–23, Sez. 5.3: in alternativa, a t₀ = 0 la call vale il valore intrinseco e si può interpolare tra t₀ e t₁ con l'algoritmo del Lemma 5.1.

**Deduzione mia**
- Tra 0 e la prima scadenza, l'interpolazione lineare di MM2023 fra w(k,0) = 0 e w(k,T₁) dà w(k,t) = (t/T₁)·w(k,T₁) a k fissato: è esattamente la stessa forma dell'estrapolazione eSSVI di M2022 (varianza totale scalata per t/T₁, volatilità implicita costante a k fissato). Le due procedure coincidono quindi nella sostanza per t < T₁ (MM2023 applicata ai dati interpolati, M2022 ai parametri eSSVI), e in entrambe l'assenza di arbitraggio deriva dalla monotonia in t e dall'assenza di butterfly sulla prima slice (la slice a t è un riscalamento, che in M2022 è dimostrato privo di butterfly). Nessuna delle due fonti afferma esplicitamente questa equivalenza: il collegamento è mio. Differenza: lo schema alternativo di MM2023 fissa il punto a scadenza zero in prezzi (valore intrinseco) e interpola linearmente i prezzi, che non coincide con la formula di M2022.

## D24

**Dalla fonte**
- M2023, p. 4, Sez. 2.2, **Remark 2.4** ("Weak no butterfly arbitrage conditions / Fukasawa necessary no butterfly arbitrage conditions"): se k → C(k) non ha arbitraggio butterfly, allora **k → d₁(k, σ̂(k)) e k → d₂(k, σ̂(k)) sono strettamente decrescenti**. Le condizioni sono attribuite a **Fukasawa, Theorem 2.8** di [2] (M. Fukasawa, "The normalizing transformation of the implied volatility smile", Mathematical Finance 22(4), 2012; bibliografia p. 20).
- M2023, p. 1, Abstract: Fukasawa (Math. Financ., 2012) ha introdotto due condizioni necessarie per l'assenza di butterfly arbitrage che richiedono che d₁ e d₂ siano decrescenti.
- M2023, p. 12, Sez. 6.2: prima condizione di Fukasawa (Theorem 2.8 di [2]) = d₁ decrescente; nello stesso teorema Fukasawa prova che anche d₂ è decrescente. Con le ipotesi del Remark 2.2 (suriettività) seguono le condizioni di Lee sulle ali, σ̂(k)√T < √(2k) per k ≫ 0 e σ̂(k)√T < √(−2k) per k ≪ 0 (Lee [7], Lemmi 3.1 e 3.3; anche Prop. 2.3, p. 4).
- M2023, p. 3, Sez. 2.1: la caratterizzazione completa (convessità, non crescenza, limiti dei prezzi) è ricondotta a Tehranchi [13].

**Deduzione mia**
- M2023 chiama "weak arbitrage-free" le smile che soddisfano queste due condizioni (più la suriettività), insieme Σ_WA (p. 10, Sez. 6); sono necessarie ma non sufficienti per l'assenza di butterfly arbitrage.

## D25

**Dalla fonte**
- M2023, p. 3, Sez. 2.1 "No butterfly arbitrage": in mercato perfetto, una funzione di prezzo call nello strike è priva di butterfly arbitrage se e solo se è convessa, non crescente e compresa in ]D₀(T)(F₀(T)−K)⁺, D₀(T)F₀(T)[ (rif. Tehranchi [13]); con prezzi da Black-Scholes tramite volatilità implicita la terza proprietà è automatica e la prima implica la seconda, quindi **non c'è butterfly arbitrage se e solo se i prezzi call sono convessi**.
- M2023, p. 3, **eq. (2)**: come mostrato in Roper [11], Theorem 2.9, condizione (IV3), per volatilità implicite derivabili due volte la convessità dei prezzi corrisponde a richiedere che
  σ̂''(k) + d₁'(k, σ̂(k)) d₂'(k, σ̂(k)) σ̂(k)
  sia **non negativa**. Questo requisito è chiamato **condizione di Durrleman**.
- M2023, p. 10, Sez. 6: le funzioni σ(δ) due volte derivabili appartengono a Σ_A (smile in delta senza butterfly arbitrage) se e solo se soddisfano la versione in delta della positività di eq. (2); tale condizione si può scrivere solo per smile due volte derivabili.

**Deduzione mia**
- Quindi la condizione di Durrleman garantisce (per smile C²) la convessità dei prezzi call nello strike, ossia l'assenza di arbitraggio butterfly sulla singola scadenza (densità risk-neutral non negativa), nel contesto delle ipotesi di M2023.
