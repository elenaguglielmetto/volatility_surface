# Risposte D14–D25

## D14

**Dalla fonte**
- CRW2020, PDF p. 8, sez. "Shape constraints of the call price surface", Proposizione di Cousot (label `prop:cousot`, citando Cousot 2004/2007): tutte le strategie di test sono non negative e tutti i test vertical spread sono non maggiori di 1 **se e solo se** esistono m misure risk-neutral {Q_{T_i}}, una per ogni scadenza, che sono "NDCO"; inoltre tutte le loro medie sono uguali a M_0 = 1. Le strategie di test comprendono, tra l'altro, i test butterfly (vertical butterfly e calendar butterfly) definiti alla stessa pagina.
- CRW2020, PDF p. 8: insieme al teorema di Kellerer, la proposizione dà condizioni sufficienti per l'esistenza di una Q-martingala (quindi assenza di arbitraggio statico), espresse come vincoli sui prezzi delle strategie di test; tali vincoli sono anche necessari se si ammettono strategie semi-statiche (Appendice A di Cousot 2007).
- CRW2020, PDF p. 8, sez. "Constraints reduction": i vincoli di Cousot contengono ridondanze (es. due vertical spread adiacenti non negativi implicano quello "lungo"). Per localizzazione sulla superficie (i vincoli di forma — limitatezza, positività, monotonia, convessità — sono proprietà locali) il numero di vincoli passa da O(N^3) a O(m^2 N). L'insieme ridotto è nella Tabella 1 (label `tab:reduced_constraints`): C1 Outright (m vincoli), C2 Vertical spread (N+m; VS ≥ 0 e VS^i_{1,0} ≤ 1), C3 Vertical butterfly (N−m), C4 Calendar spread (O(mN)), C5 Calendar vertical spread (O(mN)), C6 Calendar butterfly (C6.1/C6.2, O(m^2 N)).
- CRW2020, PDF p. 8, Proposizione `prop:reducedConstraint`: se C1–C6 sono soddisfatti, tutte le strategie di test sono non negative e tutti i test vertical spread non superano 1; gli autori affermano che i vincoli ridotti sono quindi sufficienti e necessari per l'assenza di arbitraggio (dimostrazione in appendice, PDF pp. 26–29, Lemmi `arbitrage1`–`arbitrage3`).
- CRW2020, PDF p. 8, sez. "Arbitrage repair": i vincoli della Tabella 1 sono disuguaglianze lineari in al più tre prezzi call, scritte come A c ≥ b con R ~ O(m^2 N) righe, e sono usati nel programma lineare di riparazione dell'arbitraggio; PDF p. 17 ("Computational time"): la riduzione dei vincoli rimpicciolisce il LP e velocizza la riparazione.

**Deduzione mia**
- La proposizione di Cousot traduce "esistenza di distribuzioni risk-neutral coerenti per ciascuna scadenza" in un sistema di disuguaglianze lineari sui prezzi; la Tabella 1 serve a ottenere un sottoinsieme non ridondante di queste disuguaglianze, equivalente ma molto più piccolo, rendendo trattabili sia il rilevamento sia la riparazione (LP). Il significato dell'acronimo "NDCO" non è definito nei passaggi consultati.

## D15

**Dalla fonte**
- M2023, PDF p. 2, sez. Introduction, Remark `remarkFromDeltaToK`: la coppia (δ(k), σ̂(k)) permette di recuperare la log-forward-moneyness k tramite
  k = ( −N^{-1}(δ(k)) + σ̂(k)√T / 2 ) · σ̂(k)√T.
- Stessa pagina: δ(k) := N(d_1(k, σ̂(k))) (eq. `eqDefDelta`), con d_{1,2}(k, σ̂) = −k/(σ̂√T) ± σ̂√T/2; k è la log-forward-moneyness (strike F_0(T)e^k).

**Deduzione mia**
- La formula si ottiene invertendo δ = N(d_1): N^{-1}(δ) = −k/(σ̂√T) + σ̂√T/2, e risolvendo per k. Lo strike è poi K = F_0(T) e^k.

## D16

**Dalla fonte**
- M2023, PDF p. 2, sez. Introduction: per maturità T, il prezzo Black-Scholes della call con strike F_0(T)e^k, forward F_0(T), sconto D_0(T) e volatilità implicita σ̂(k) è
  C_BS(k, σ̂(k)) = D_0(T) F_0(T) ( N(d_1(k,σ̂(k))) − e^k N(d_2(k,σ̂(k))) ),
  con **d_{1,2}(k, σ̂(k)) = −k/(σ̂(k)√T) ± σ̂(k)√T/2**.
- Stessa pagina: se C(k) sta strettamente tra D_0(T)(F_0(T)−K)^+ e D_0(T)F_0(T), la volatilità implicita è ben definita da C_BS(k, σ̂(k)) = C(k), e la **delta** è definita come
  **δ(k) := N(d_1(k, σ̂(k)))** (eq. `eqDefDelta`), dove N è la funzione di ripartizione gaussiana (PDF p. 1, Introduction).

**Deduzione mia**
- È una delta "forward", non scontata (nessun fattore D_0(T)); d_2 = d_1 − σ̂√T. Coerente con M2022 (PDF p. 2), che scrive d_1 = σ√T/2 − k/(σ√T), d_2 = d_1 − σ√T.

## D17

**Dalla fonte**
- M2023, PDF p. 1, Introduction: la trasformazione di una smile in strike in una smile in delta è ben definita sotto l'ipotesi che la mappa k → δ(k) := N(d_1(k, σ̂(k))) sia **decrescente**; per un risultato di Fukasawa ciò vale per smile senza arbitraggio butterfly.
- M2023, PDF p. 7, sez. Assumptions, Proposizione `PropEqualSets`: Σ_{δ→k} = Σ_{k→δ} e δ_{δ→k} = δ_{k→δ}; cioè una smile in delta ottenuta da una smile in strike può essere ri-trasformata nella smile in strike originale e viceversa (anche PDF p. 2, Introduction).
- M2023, PDF p. 7 (dopo la dimostrazione): le smile in δ trasformabili univocamente in una smile in k sono quelle la cui smile in k soddisfa la prima condizione necessaria di Fukasawa, **d_1(k, σ̂(k)) decrescente e suriettiva**; una smile in strike trasformata in delta e ri-trasformata coincide necessariamente con quella iniziale. Per ogni k esiste un unico δ(k) con δ(k) = N(d_1(k, σ(δ(k)))).
- M2023, PDF p. 19, Conclusion: la possibilità di passare da delta a strike e viceversa è caratterizzata richiedendo d_1 decrescente e suriettiva.

**Deduzione mia**
- Condizione: k → d_1(k, σ̂(k)) strettamente decrescente e suriettiva (su ℝ), il che rende k → δ(k) una biiezione su ]0,1[ (PDF p. 5 indica che, sotto le ipotesi del Remark `remarkHypothesis`, il range di δ è ]0,1[); in particolare basta l'assenza di arbitraggio butterfly (più le ipotesi di regolarità/suriettività dell'articolo).

## D18

**Dalla fonte (output dello strumento T2, operazione `coordinates`, riportato esattamente)**
Input: strike 6600, forward 6400, sigma 0.1245827980015196, maturity 0.0821917808219178.
```
"k": 0.030771658666753687,
"w": 0.0012756882376345835,
"d1": -0.8436879291309125,
"d2": -0.8794047072279718,
"delta": 0.19942190726013004
```
(execution_id a7de64782f8d2d54)

Definizioni di riferimento: k = log(K/F_0(T)), w = σ²T (GJ2014, PDF p. 2, Notations), d_{1,2} = −k/(σ√T) ± σ√T/2 e δ = N(d_1) (M2023, PDF p. 2, eq. `eqDefDelta`).

**Deduzione mia**
- k > 0: call out-of-the-money (strike sopra il forward), coerente con delta ≈ 0.20 < 0.5 e d_1 < 0. Nessun calcolo indipendente è stato sostituito all'output.

## D19

**Dalla fonte**
- MM2023, PDF p. 26, sez. Numerical experiments: schema principale = interpolazione lineare della volatilità implicita in log-forward moneyness e interpolazione lineare delle varianze totali implicite in tempo, con punti sintetici a scadenza zero pari a 0; i prezzi interpolati vengono poi corretti per l'arbitraggio statico come in Cohen et al. (CRW2020).
- MM2023, PDF p. 26: "per confronto" è stato implementato un secondo schema: (1) aggiunta di punti sintetici a scadenza zero (prezzi pari al valore intrinseco) e per moneyness estreme (prezzi pari al forward scontato a sinistra e nulli a destra); (2) normalizzazione di tutti i prezzi per il forward scontato; (3) **spline cubiche monotone** in direzione log-forward moneyness e **interpolazione lineare** in direzione time-to-maturity.
- Effetto: "i risultati finali riportati in questa sezione non cambiano significativamente".

**Deduzione mia**
- Lo schema alternativo lavora sui prezzi normalizzati anziché sulle volatilità/varianze totali; il fatto che i risultati (VaR sui portafogli calendar ATM 1M–6M e butterfly 3M, PDF p. 26) restino sostanzialmente invariati suggerisce robustezza rispetto alla scelta dell'interpolazione. Le fonti non quantificano la differenza.

## D20

**Dalla fonte**
- GJ2014, PDF p. 3, sez. "Calendar spread arbitrage", Lemma `lem:noCalendarArb`: **se i dividendi sono proporzionali al prezzo del sottostante**, la superficie di varianza totale w è priva di arbitraggio di calendario **se e solo se ∂_t w(k,t) ≥ 0 per ogni k ∈ ℝ e t > 0**.
- Dimostrazione (stessa pagina): con dividendi proporzionali X_t = S_t/F_t è una martingala; a moneyness costante K_1/F_{t1} = K_2/F_{t2} = e^k si ha C_2/K_2 ≥ C_1/K_1, quindi i prezzi sono non decrescenti nella scadenza; poiché C_BS(k, w) è strettamente crescente in w, w(k,·) deve essere non decrescente.
- GJ2014, PDF p. 3: l'arbitraggio di calendario è usualmente espresso come monotonia dei prezzi call rispetto alla scadenza; la condizione si trova anche in Fengler e Gatheral (2004). PDF p. 2: w(k,t) = σ_BS²(k,t) t.
- Per la superficie SSVI, GJ2014 PDF p. 11, Teorema `thm:arbitrarySkew`: assenza di arbitraggio di calendario sse ∂_t θ_t ≥ 0 e 0 ≤ ∂_θ(θφ(θ)) ≤ (1/ρ²)(1+√(1−ρ²)) φ(θ).

**Deduzione mia**
- In parole: le fette di varianza totale non devono incrociarsi (cfr. GJ2014 PDF p. 9, dove l'assenza di arbitraggio di calendario tra due fette SVI viene ricondotta alla non intersezione delle fette); l'ipotesi chiave è quella dei dividendi proporzionali.

## D21

**Dalla fonte**
- MM2023, PDF p. 26 (anche PDF p. 28): l'interpolazione nella direzione time-to-maturity è fatta sulle varianze totali implicite (vol² × tempo), aggiungendo punti sintetici a scadenza zero uguali a 0 e interpolando linearmente; i prezzi interpolati vengono poi corretti per l'arbitraggio statico come in CRW2020.
- GJ2014, PDF p. 3, Lemma `lem:noCalendarArb`: con dividendi proporzionali, assenza di arbitraggio di calendario ⇔ ∂_t w(k,t) ≥ 0 per ogni k, t (w a log-moneyness k fissa).
- M2022, PDF p. 3, sez. "Calendar spread arbitrage": l'assenza di arbitraggio di calendario è garantita dalla richiesta che il prezzo call sia non decrescente in time-to-maturity a moneyness fissa.

**Deduzione mia**
- Se le due scadenze T_1 < T_2 sono prive di arbitraggio di calendario, per il Lemma di GJ2014 vale w(k,T_1) ≤ w(k,T_2) per ogni k. L'interpolazione lineare a k fisso w(k,t) = w(k,T_1) + (t−T_1)/(T_2−T_1)·(w(k,T_2) − w(k,T_1)) ha derivata in t pari a (w(k,T_2) − w(k,T_1))/(T_2−T_1) ≥ 0 su tutto [T_1,T_2]; quindi w(k,·) resta non decrescente e, per lo stesso Lemma, non nasce arbitraggio di calendario. Lo stesso vale per il tratto [0,T_1] con il punto sintetico w = 0 (w(k,T_1) ≥ 0).
- Limiti: (i) il ragionamento richiede l'ipotesi di dividendi proporzionali del Lemma; (ii) vale a log-forward-moneyness fissa, mentre la griglia di MM2023 in k varia con la scadenza (PDF p. 26), quindi l'interpolazione va intesa a k fisso; (iii) l'interpolazione lineare di w non garantisce di per sé l'assenza di arbitraggio butterfly nella fetta intermedia (GJ2014, PDF pp. 21–22, Lemma `lem:interpolation`, ottiene la garanzia completa interpolando i prezzi normalizzati C/K, non w). Ciò è coerente con il fatto che MM2023 applichi comunque la correzione di CRW2020 dopo l'interpolazione.

## D22

**Dalla fonte**
- MM2023, PDF p. 26, sez. Numerical experiments: si identificano **17 punti di delta da 0.015 a 0.985**, e si calcola la log-forward moneyness corrispondente con una volatilità simbolica di 0.1, sulla griglia di scadenze 2, 5, 10, 21, 42, 63, 126, 252 giorni; la griglia non è costante in log-forward moneyness al variare della scadenza.

**Deduzione mia**
- **La spaziatura dei 17 punti non è specificata nei passaggi consultati** (né equispaziata né altra regola è dichiarata). Se fossero equispaziati il passo sarebbe (0.985−0.015)/16 = 0.060625, ma questa è solo un'ipotesi, non un'affermazione della fonte.

## D23

**Dalla fonte**
- MM2023, PDF p. 26: nell'interpolazione in tempo sulle varianze totali si aggiungono punti sintetici a scadenza zero con varianza totale **0**, poi si interpola linearmente. (Nello schema alternativo, il punto a scadenza zero è dato da prezzi pari al valore intrinseco, PDF p. 26.)
- M2022, PDF p. 17, sez. "Before the 1st maturity" (procedura tratta da Corbetta et al. 2019, PDF p. 16): per t < T_1 si pone θ_t = λθ_1, ψ_t = λψ_1, ρ_t = ρ_1, con λ = t/T_1 < 1. Per k fisso eSSVI(K̃,t) = λ·eSSVI(K,T_1) = (t/T_1)·eSSVI(K,T_1), quindi la volatilità implicita alla stessa k è la stessa a t e a T_1; le varianze totali sono crescenti in maturità e non c'è arbitraggio butterfly perché la fetta in T_1 ne è priva.
- GJ2014, PDF p. 23: in modo analogo propone di partire da t_0 = 0 dove la call vale il valore intrinseco e interpolare fino a t_1 con l'algoritmo del Lemma `lem:interpolation`.

**Deduzione mia**
- I due approcci coincidono nella sostanza: con w(k,0) = 0 e interpolazione lineare in t a k fisso, MM2023 ottiene w(k,t) = (t/T_1)·w(k,T_1) per t ∈ [0,T_1], esattamente la relazione di M2022 (eSSVI(t) = (t/T_1)·eSSVI(T_1)). In entrambi i casi la volatilità implicita prima della prima scadenza è costante nel tempo a k fisso ("flat-vol" all'indietro), la varianza totale parte da 0 e cresce linearmente, e quindi non c'è arbitraggio di calendario. La differenza è che M2022 lo esprime sui parametri eSSVI (θ, ψ scalati, ρ costante) mentre MM2023 lo applica nodo per nodo sulla griglia non parametrica; le fonti non affermano esplicitamente questo collegamento.

## D24

**Dalla fonte**
- M2023, PDF p. 4, sez. Assumptions, Remark "Weak no butterfly arbitrage conditions / Fukasawa necessary no butterfly arbitrage conditions": se k → C(k) non ha arbitraggio butterfly, allora **k → d_1(k, σ̂(k)) e k → d_2(k, σ̂(k)) sono strettamente decrescenti**. Le condizioni sono attribuite a **Fukasawa**, Teorema 2.8 di Fukasawa (2012) (anche abstract, PDF p. 1: "Fukasawa introduced in [Fukasawa, Math Financ, 2012] two necessary conditions...").
- M2023, PDF p. 12, sez. "Parametrization of Σ_WA": la prima condizione di Fukasawa (d_1 decrescente; suriettiva sotto `remarkHypothesis`) implica la condizione di Lee per l'ala destra σ̂(k)√T < √(2k) per k ≫ 0 (Lee 2004, Lemma 3.1); la seconda (d_2 decrescente) implica la condizione di Lee per l'ala sinistra σ̂(k)√T < √(−2k) per k ≪ 0 (Lee 2004, Lemma 3.3), che vale per ogni smile senza arbitraggio sse P(S_T = 0) < 1/2 (anche PDF p. 4).
- M2023, PDF p. 3: richiama anche la condizione necessaria e sufficiente di Durrleman (da Roper 2010, Teorema 2.9, condizione (IV3)) — vedi D25.
- M2023, PDF p. 19, Conclusion: l'insieme delle smile che soddisfano le condizioni deboli di Fukasawa (Σ_WA) è parametrizzato da un numero reale e tre funzioni positive.

**Deduzione mia**
- Le condizioni "deboli" di Fukasawa sono necessarie ma non sufficienti: M2023 caratterizza l'insieme che le soddisfa, più grande dell'insieme Σ_A delle smile davvero prive di arbitraggio butterfly (PDF p. 4).

## D25

**Dalla fonte**
- M2023, PDF p. 3, sez. "No butterfly arbitrage": nel contesto dell'articolo non c'è arbitraggio butterfly sse i prezzi call sono convessi. Come mostrato nel Teorema 2.9, condizione (IV3), di Roper (2010), per volatilità implicite due volte derivabili la convessità dei prezzi corrisponde alla richiesta che la funzione
  **σ̂''(k) + d_1'(k, σ̂(k)) · d_2'(k, σ̂(k)) · σ̂(k)** (eq. `eqButtArbitrage`)
  sia **non negativa**. Tale requisito è chiamato **condizione di Durrleman**.

**Deduzione mia**
- Garantisce quindi la convessità della funzione prezzo call in strike, cioè (per M2023) l'assenza di arbitraggio butterfly per la fetta, sotto l'ipotesi di σ̂ due volte derivabile. È l'analogo, in termini di volatilità implicita, della funzione g(k) di GJ2014 (PDF p. 4, Lemma `lem:NoButterflyArb`), espressa sulla varianza totale w: lì la slice è priva di arbitraggio butterfly sse g(k) ≥ 0 per ogni k e lim_{k→+∞} d_+(k) = −∞, con densità p(k) = g(k)/√(2πw(k)) · exp(−d_−(k)²/2). Il collegamento tra le due formulazioni non è dichiarato esplicitamente in M2023.
