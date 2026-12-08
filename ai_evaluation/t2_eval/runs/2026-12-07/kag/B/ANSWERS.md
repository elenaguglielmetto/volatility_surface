# Risposte — D14–D25

Nota generale sui riferimenti: dove la fonte usa etichette LaTeX (es. `prop:cousot`, `eqDefDelta`) e il numero stampato non è visibile nel testo disponibile, riporto l'etichetta e lo dichiaro.

## D14

**Dalla fonte**
- CRW2020, PDF p. 8, Sez. "Shape constraints of the call price surface", Proposizione di Cousot (etichetta `prop:cousot`, numero stampato non visibile): tutte le strategie test sono non negative e tutti i vertical spread test sono non maggiori di 1 **se e solo se** esistono m misure neutrali al rischio {Q_{T_i}}, una per ciascuna scadenza delle opzioni, che sono NDCO (non-decreasing in convex order); inoltre tutte le loro medie sono uguali a M_0 = 1.
- CRW2020, PDF p. 8: insieme al teorema di Kellerer, la proposizione fornisce condizioni sufficienti per l'esistenza di una Q-martingala (quindi assenza di arbitraggio statico) in termini di vincoli sui prezzi delle strategie test; tali vincoli sono anche necessari se si ammettono strategie semi-statiche per sfruttare l'arbitraggio (Cousot, Appendice A di cousot2007).
- CRW2020, PDF p. 6: se esiste una famiglia di marginali con media indipendente dal tempo e ordinata in ordine convesso, per il teorema di Kellerer esiste una misura martingala markoviana con tali marginali; la famiglia è NDCO se c(T,·) ≤ c(U,·) per T < U.
- CRW2020, PDF p. 7–8: le strategie test sono spread (vertical spread, calendar spread, calendar vertical spread) e butterfly (vertical butterfly, calendar butterfly), definite su prezzi call normalizzati.
- CRW2020, PDF p. 8, Sez. "Constraints reduction": i vincoli di Cousot contengono ridondanze (es. due vertical spread adiacenti non negativi implicano quello complessivo). Con la localizzazione sulla superficie il numero di vincoli passa da O(N^3) a O(m^2 N). La Tabella 1 ("The reduced set of static arbitrage constraints", `tab:reduced_constraints`) elenca: C1 Outright (m vincoli), C2 Vertical spread (N+m), C3 Vertical butterfly (N−m), C4 Calendar spread (O(mN)), C5 Calendar vertical spread (O(mN)), C6.1 Calendar butterfly I e C6.2 Calendar butterfly II (O(m^2 N) ciascuno).
- CRW2020, PDF p. 8, Proposizione `prop:reducedConstraint`: se i vincoli C1–C6 sono soddisfatti, allora tutte le strategie test sono non negative e tutti i vertical spread test sono ≤ 1. Gli autori affermano che i vincoli ridotti sono sufficienti a implicare i vincoli di Cousot e quindi sono necessari e sufficienti a garantire l'assenza di arbitraggio (dimostrazione in appendice, PDF p. 29).
- CRW2020, PDF p. 8–9, Sez. "Arbitrage repair": i vincoli della Tabella 1 sono disuguaglianze lineari su al più tre prezzi call, scritte come A c ≥ b; la riparazione cerca la perturbazione minima ε con A(c+ε) ≥ b (eq. `eq:repair`), formulata come problema di programmazione lineare (abstract, PDF p. 1).

**Deduzione mia**
- In sintesi: la proposizione di Cousot traduce l'assenza di arbitraggio statico su un insieme finito di prezzi in una famiglia di disuguaglianze sulle strategie test, equivalente all'esistenza di marginali neutrali al rischio crescenti in ordine convesso con media 1. La Tabella 1 serve a rendere questo controllo trattabile: un sottoinsieme non ridondante di vincoli lineari che si usa sia per rilevare l'arbitraggio sia come insieme dei vincoli del programma lineare di riparazione.

## D15

**Dalla fonte**
- M2023, PDF p. 2, Sez. "Notations and preliminaries", Osservazione `remarkFromDeltaToK` (numero stampato non visibile): la coppia (δ(k), σ̂(k)) permette di ricavare la log-forward-moneyness k:
  k = ( −N^{-1}(δ(k)) + σ̂(k)√T / 2 ) · σ̂(k)√T.
- Stessa pagina: la delta è definita come δ(k) := N(d1(k, σ̂(k))) (eq. `eqDefDelta`), con d1 = −k/(σ̂√T) + σ̂√T/2.
- M2023, PDF p. 5, Sez. "From a smile in δ to a smile in k": in base a questa osservazione, a una coppia (delta, volatilità) è associata un'unica log-forward-moneyness (argomento usato per dimostrare l'iniettività di k → δ_{δ→k}(k)). La stessa quantità compare come funzione l(δ) := (N^{-1}(δ) − σ(δ)√T/2) σ(δ)√T (eq. `eqDefL`), con −k = l(δ) (eq. `eqllog`, PDF p. 7).

**Deduzione mia**
- La formula si ottiene invertendo N(d1) = δ: d1 = N^{-1}(δ), quindi −k/(σ̂√T) = N^{-1}(δ) − σ̂√T/2, cioè k = −l(δ). Lo strike si ottiene poi come K = F_0(T) e^k (strike F_0(T)e^k, PDF p. 2).

## D16

**Dalla fonte**
- M2023, PDF p. 2, Sez. "Notations and preliminaries": per una scadenza T fissata, C_BS(k, σ̂(k)) è il prezzo Black-Scholes di una call con strike F_0(T)e^k, forward F_0(T), fattore di sconto D_0(T) e volatilità implicita σ̂(k):
  C_BS(k, σ̂(k)) = D_0(T) F_0(T) ( N(d1(k, σ̂(k))) − e^k N(d2(k, σ̂(k))) ),
  d_{1,2}(k, σ̂(k)) = −k / (σ̂(k)√T) ± σ̂(k)√T / 2.
  Quindi d1 = −k/(σ̂√T) + σ̂√T/2 e d2 = −k/(σ̂√T) − σ̂√T/2.
- Stessa pagina: se C(k) sta strettamente tra D_0(T)(F_0(T)−K)^+ e D_0(T)F_0(T), la volatilità implicita σ̂(k) è ben definita da C_BS(k, σ̂(k)) = C(k); questo definisce la delta
  δ(k) := N(d1(k, σ̂(k)))  (eq. `eqDefDelta`, numero stampato non visibile).
- k è la log-forward-moneyness (strike F_0(T)e^k, quindi k = log(K/F_0(T))); N è la funzione di ripartizione gaussiana (M2023, PDF p. 1, Introduzione).
- M2023, PDF p. 10: d2(k) = d1(k) − σ̂(k)√T.

**Deduzione mia**
- È la delta "forward", non scontata (nessun fattore D_0(T) nella definizione di δ).

## D17

**Dalla fonte**
- M2023, PDF p. 5, Sez. "From a smile in δ to a smile in k": Σ_{δ→k} è l'insieme delle smile in delta δ → σ(δ) (continue, positive, con derivate destra/sinistra su ]0,1[) tali che per ogni k ∈ ℝ esiste un unico δ_{δ→k}(k) con δ_{δ→k}(k) = N(d1(k, σ(δ_{δ→k}(k)))) e {δ_{δ→k}(k) | k ∈ ℝ} = ]0,1[.
- M2023, PDF p. 6, Lemma (etichetta non visibile): Σ_{δ→k} coincide con l'insieme delle smile per cui la funzione l(δ) = (N^{-1}(δ) − σ(δ)√T/2) σ(δ)√T (eq. `eqDefL`) è strettamente crescente e suriettiva.
- M2023, PDF p. 6, Lemma `LemmaSigmaKToDelta`: Σ_{k→δ} è l'insieme delle smile in delta per cui esiste una smile in strike k → σ̂(k) tale che k → d1(k, σ̂(k)) è strettamente decrescente e suriettiva e σ̂(k_{k→δ}(δ)) = σ(δ).
- M2023, PDF p. 7, Proposizione `PropEqualSets`: Σ_{δ→k} = Σ_{k→δ} e δ_{δ→k} = δ_{k→δ}. Il testo precisa che una smile in delta ottenuta da una smile in strike può essere ritrasformata nella smile in strike originale, e che ogni smile in delta trasformabile in strike può essere recuperata dalla sua trasformazione (vedi anche Introduzione, PDF p. 2).
- M2023, PDF p. 1 (Introduzione) e p. 19 (Conclusione): la trasformazione è ben definita se la mappa k → δ(k) = N(d1(k, σ̂(k))) è decrescente; il passaggio nei due sensi è caratterizzato dal fatto che d1 sia decrescente e suriettiva, che è una delle due condizioni necessarie di Fukasawa per l'assenza di arbitraggio butterfly (quindi soddisfatta dalle smile senza arbitraggio butterfly).
- M2023, PDF p. 11: per una smile in Σ_{δ→k} la funzione k → δ(k) è biiettiva e si può passare a una smile in k e tornare alla stessa smile in δ.

**Deduzione mia**
- Risposta: la condizione è che k → d1(k, σ̂(k)) sia strettamente decrescente e suriettiva su ℝ (equivalentemente, nel lato delta, che l(δ) sia strettamente crescente e suriettiva). In tal caso k ↔ δ è una biiezione e l'andata e ritorno strike → delta → strike riporta esattamente la smile di partenza.

## D18

**Dalla fonte (output dello strumento T2, operazione `coordinates`, riportato esattamente)**

Input: strike 6600, forward 6400, sigma 0.1245827980015196, maturity 0.0821917808219178.

```
{
 "tool": "t2_coordinates_grid",
 "op": "coordinates",
 "execution_id": "a7de64782f8d2d54",
 "args": {
  "strike": 6600,
  "forward": 6400,
  "sigma": 0.1245827980015196,
  "maturity": 0.0821917808219178
 },
 "result": {
  "k": 0.030771658666753687,
  "w": 0.0012756882376345835,
  "d1": -0.8436879291309125,
  "d2": -0.8794047072279718,
  "delta": 0.19942190726013004
 }
}
```

- k (log-forward-moneyness) = 0.030771658666753687
- w (varianza totale) = 0.0012756882376345835
- d1 = -0.8436879291309125
- d2 = -0.8794047072279718
- delta = 0.19942190726013004

Definizioni usate (M2023, PDF p. 2, Sez. "Notations and preliminaries"): strike F_0(T)e^k, d_{1,2} = −k/(σ̂√T) ± σ̂√T/2, δ(k) = N(d1) (eq. `eqDefDelta`). Varianza totale w = σ²T (GJ2014, PDF p. 2, "Notations": w(k,t) = σ_BS²(k,t) t).

**Deduzione mia**
- I valori sono coerenti con le formule: strike sopra il forward (k > 0) dà d1 < 0 e una delta di call inferiore a 0.5; d1 − d2 = σ√T. Non ho sostituito alcun valore con calcoli miei.

## D19

**Dalla fonte**
- MM2023, PDF p. 26, Sez. "Numerical experiments" / "Coverage performances of the short-term model-free VaR": lo schema principale interpola linearmente le volatilità implicite nella direzione della log-forward-moneyness e linearmente le varianze totali implicite nella direzione del tempo, con punti sintetici nulli a scadenza zero; i prezzi interpolati sono poi corretti per eliminare l'arbitraggio statico come in Cohen et al. (cohen2020detecting).
- MM2023, PDF p. 26: "Per confronto" gli autori implementano un secondo schema di interpolazione:
  1. aggiunta di punti sintetici a scadenza zero (prezzi pari al valore intrinseco) e per moneyness estreme (prezzi pari al forward scontato a sinistra e nulli a destra);
  2. normalizzazione di tutti i prezzi per il forward scontato;
  3. spline cubiche monotone nella direzione della log-forward-moneyness e interpolazione lineare nella direzione del tempo a scadenza.
- Effetto: "The final results reported in this section do not significantly change", cioè i risultati finali riportati nella sezione non cambiano in modo significativo.

**Deduzione mia**
- Il secondo schema lavora sui prezzi normalizzati invece che su volatilità e varianze totali; il fatto che i risultati non cambino indica che le conclusioni sulla copertura del VaR sono robuste rispetto alla scelta dell'interpolazione. Le fonti non riportano i numeri del confronto.

## D20

**Dalla fonte**
- GJ2014, PDF p. 3, Sez. "Calendar spread arbitrage", Lemma `lem:noCalendarArb` (numero stampato non visibile): **se i dividendi sono proporzionali al prezzo del sottostante**, la superficie di volatilità w è priva di arbitraggio di calendario se e solo se ∂_t w(k,t) ≥ 0 per ogni k ∈ ℝ e t > 0.
- Dimostrazione (stessa pagina): con dividendi proporzionali X_t = S_t/F_t è una martingala; a moneyness costante K_1/F_{t1} = K_2/F_{t2} = e^k, C_2/K_2 ≥ C_1/K_1, quindi i prezzi sono non decrescenti nella scadenza; poiché C_BS(k, w) è strettamente crescente in w, per k fissato w(k,·) deve essere non decrescente.
- GJ2014, PDF p. 3, Definizione `def:CalendarArb`: una superficie w è libera da arbitraggio di calendario se ∂_t w(k,t) ≥ 0 per ogni k e t > 0. Il risultato si trova anche in Fengler e Gatheral (2004), come indicato dagli autori.
- GJ2014, PDF p. 2 (Introduzione) e p. 3 (Definizione `def:NoArbVol`): l'assenza di arbitraggio statico richiede sia assenza di arbitraggio di calendario sia assenza di arbitraggio butterfly per ogni slice; l'assenza di arbitraggio statico implica che la varianza totale sia crescente nella scadenza.

**Deduzione mia**
- In breve: la varianza totale implicita deve essere non decrescente nel tempo a log-moneyness (forward) fissata, sotto l'ipotesi di dividendi proporzionali.

## D21

**Dalla fonte**
- MM2023, PDF p. 26, Sez. "Numerical experiments": l'interpolazione nella direzione del tempo è fatta sulle varianze totali implicite (volatilità implicita al quadrato per il tempo a scadenza), aggiungendo punti sintetici a scadenza zero pari a 0 e interpolando linearmente; la griglia è in log-forward-moneyness. I prezzi interpolati sono poi corretti per l'arbitraggio statico come in Cohen et al. (CRW2020).
- GJ2014, PDF p. 3, Lemma `lem:noCalendarArb`: con dividendi proporzionali, assenza di arbitraggio di calendario ⇔ ∂_t w(k,t) ≥ 0 per ogni k e t > 0.
- M2022, PDF p. 3, Sez. "Calendar spread arbitrage": l'assenza di arbitraggio di calendario è garantita dal fatto che il prezzo call sia non decrescente nel tempo a scadenza a moneyness fissata.
- GJ2014, PDF p. 21–22, Lemma `lem:interpolation`: date due smile prive di arbitraggio butterfly con w(k,t_2) ≥ w(k,t_1) per ogni k, esiste un'interpolazione priva di arbitraggio statico per t_1 < t < t_2 (nella dimostrazione GJ interpolano i prezzi normalizzati C/K con pesi α_t, non la varianza totale).

**Deduzione mia**
- Siano t_1 < t_2 due scadenze senza arbitraggio di calendario tra loro: per il Lemma di GJ, w(k,t_2) ≥ w(k,t_1) per ogni k. L'interpolazione lineare a k fissato è w(k,t) = (1−λ) w(k,t_1) + λ w(k,t_2), con λ = (t−t_1)/(t_2−t_1). Quindi ∂_t w(k,t) = (w(k,t_2) − w(k,t_1))/(t_2 − t_1) ≥ 0 in tutto l'intervallo. Per il Lemma di GJ (con dividendi proporzionali) la superficie interpolata è priva di arbitraggio di calendario. Lo stesso vale tra 0 e la prima scadenza, perché il punto sintetico w = 0 a t = 0 è ≤ di ogni varianza totale positiva.
- Il punto chiave è che l'interpolazione avviene a log-forward-moneyness fissata, cioè proprio la variabile in cui GJ formulano la condizione; interpolare linearmente la volatilità, o interpolare a strike fisso, non darebbe questa garanzia in modo automatico.
- Limite: la linearità della varianza totale garantisce solo la monotonia nel tempo, non l'assenza di arbitraggio butterfly nelle slice intermedie (la convessità dei prezzi non è preservata dalla combinazione convessa delle varianze). Anche per questo MM2023 applicano la correzione di CRW2020; il Lemma `lem:interpolation` di GJ ottiene l'assenza di butterfly interpolando i prezzi, non le varianze.

## D22

**Dalla fonte**
- MM2023, PDF p. 26, Sez. "Numerical experiments": gli autori individuano 17 punti di delta da 0.015 a 0.985 e calcolano la log-forward-moneyness corrispondente per una volatilità simbolica di 0.1, sulla griglia di scadenze di 2, 5, 10, 21, 42, 63, 126 e 252 giorni; la griglia quindi non è costante in log-forward-moneyness tra scadenze diverse.
- MM2023, PDF p. 5: in generale la griglia a delta fissa è preferita perché corrisponde a una griglia triangolare in log-forward-moneyness che parte dal punto ATM e si allarga al crescere della scadenza.
- **La spaziatura dei 17 punti (uniforme o no) non è indicata nei passaggi delle fonti disponibili.**

**Deduzione mia**
- Se la spaziatura fosse uniforme, il passo sarebbe (0.985 − 0.015)/16 = 0.060625 e il punto centrale sarebbe 0.5 (ATM in delta). Questa è solo un'ipotesi: le fonti non lo affermano.

## D23

**Dalla fonte**
- MM2023, PDF p. 26, Sez. "Numerical experiments": nella direzione del tempo si interpolano linearmente le varianze totali implicite, aggiungendo punti sintetici a scadenza zero pari a 0 (nel secondo schema il punto a scadenza zero è dato dai prezzi uguali al valore intrinseco).
- M2022, PDF p. 17, Sez. "Before the 1st maturity" (in "Interpolation and extrapolation"): per t < T_1 si pone θ_t = λθ_1, ψ_t = λψ_1, ρ_t = ρ_1 con λ = t/T_1 < 1. A log-forward-moneyness uguale (k = k̃, cioè K̃ = K F_0(t)/F_0(T_1)) vale eSSVI(K̃,t) = λ eSSVI(K,T_1) = (t/T_1) eSSVI(K,T_1): la volatilità implicita a t e a T_1 è la stessa per k fissato, quindi la varianza totale cresce con la scadenza e non c'è arbitraggio butterfly, dato che la smile a T_1 ne è priva. Le metodologie sono riprese da Corbetta et al. (M2022, PDF p. 16).
- GJ2014, PDF p. 23: un'estrapolazione analoga parte da t_0 = 0, dove il prezzo della call è il valore intrinseco, e interpola tra t_0 e t_1 con l'algoritmo del Lemma `lem:interpolation`.

**Deduzione mia**
- Interpolare linearmente in t la varianza totale tra il punto sintetico (0, w = 0) e la prima scadenza T_1, a k fisso, dà w(k,t) = (t/T_1) w(k,T_1): è esattamente la relazione ottenuta in M2022 con θ_t = λθ_1, ψ_t = λψ_1, ρ_t = ρ_1. In entrambi i casi la volatilità implicita è costante nel tempo a log-forward-moneyness fissata prima della prima scadenza e pari a quella della prima slice. Il punto a scadenza zero di MM2023 riproduce quindi, in forma non parametrica e su griglia, l'estrapolazione eSSVI prima della prima scadenza di M2022, e ne eredita le proprietà: varianza totale crescente nel tempo (nessun arbitraggio di calendario) e smile riscalate della prima scadenza. Le fonti non dichiarano esplicitamente questo collegamento; è una mia deduzione dal confronto delle formule.
- Differenza: in M2022 la proprietà vale per la forma eSSVI e garantisce l'assenza di butterfly perché la smile a T_1 ne è priva; in MM2023 la smile a T_1 deriva da un'interpolazione lineare dei dati, quindi l'assenza di butterfly non è automatica (da qui la correzione CRW2020). Il secondo schema di MM2023 (prezzi intrinseci a scadenza zero) corrisponde invece all'approccio di GJ2014, PDF p. 23.

## D24

**Dalla fonte**
- M2023, PDF p. 4, Sez. "Assumptions", Osservazione "Weak no butterfly arbitrage conditions / Fukasawa necessary no butterfly arbitrage conditions": se k → C(k) non ha arbitraggio butterfly, allora k → d1(k, σ̂(k)) e k → d2(k, σ̂(k)) sono strettamente decrescenti. L'autore le attribuisce a **Fukasawa**, Teorema 2.8 di fukasawa2012normalizing (Fukasawa, Math. Finance, 2012; abstract, PDF p. 1).
- M2023, PDF p. 1 (Introduzione) e PDF p. 10 (Sez. "Symmetric transformation"): sono chiamate condizioni di "weak arbitrage"/arbitraggio debole; l'insieme Σ_WA è quello delle smile che soddisfano la monotonia (e suriettività) di d1 e d2 trovata da Fukasawa. La condizione su d2 deriva dalla simmetria: una smile è senza arbitraggio butterfly se e solo se lo è la sua simmetrica, e d1 della smile simmetrica è −d2(−k).
- M2023, PDF p. 4, Proposizione `PropLee` e osservazione seguente: le condizioni di Lee sulle ali (σ̂(k)√T < √(2k) per k ≫ 0, σ̂(k)√T < √(−2k) per k ≪ 0) valgono sotto le ipotesi dell'articolo; parti della dimostrazione sono nei Lemmi 3.2 e 3.5 di Fukasawa.
- Per completezza, M2023, PDF p. 3, Sez. "No butterfly arbitrage": la caratterizzazione completa (necessaria e sufficiente) è che il prezzo call in funzione dello strike sia convesso, non crescente e compreso in ]D_0(T)(F_0(T)−K)^+, D_0(T)F_0(T)[, con riferimento a Tehranchi (tehranchi2020black); con prezzi Black-Scholes la terza proprietà è automatica, e la convessità implica la seconda.

**Deduzione mia**
- Le condizioni richiamate sono necessarie ma non sufficienti: M2023 parametrizza le smile che le soddisfano (arbitraggio "debole") e lascia aperta la caratterizzazione completa dell'assenza di arbitraggio butterfly in delta (Conclusione, PDF p. 19).

## D25

**Dalla fonte**
- M2023, PDF p. 3, Sez. "No butterfly arbitrage": nel contesto dell'articolo (prezzi Black-Scholes tramite volatilità implicita) non c'è arbitraggio butterfly se e solo se i prezzi call sono convessi. Come mostrato nel Teorema 2.9, condizione (IV3), di Roper (roper2010arbitrage), per volatilità implicite derivabili due volte la convessità dei prezzi equivale alla non negatività della funzione
  σ̂''(k) + d1'(k, σ̂(k)) d2'(k, σ̂(k)) σ̂(k)  (eq. `eqButtArbitrage`, numero stampato non visibile).
  Questa richiesta è detta **condizione di Durrleman**.
- M2023, PDF p. 10, Sez. "Symmetric transformation": le funzioni σ(δ) derivabili due volte appartengono a Σ_A (smile senza arbitraggio butterfly) se e solo se soddisfano la versione in delta della positività di `eqButtArbitrage`; la condizione si può scrivere solo per smile derivabili due volte, perché coinvolge derivate seconde.

**Deduzione mia**
- La condizione di Durrleman garantisce quindi la convessità dei prezzi call nello strike, cioè l'assenza di arbitraggio butterfly per la singola scadenza (densità non negativa), per smile di classe C². Non riguarda l'arbitraggio di calendario.
