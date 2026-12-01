# Risposte — valutazione architetture (dataset v2.1)

Convenzioni usate in tutte le risposte.

- **LF2026** = Le Floc'h, *Faster Monotone Implied Volatility Solver*, arXiv:2605.22427 v3. **CHS2024** = Choi, Huh, Su, *Tighter 'uniform bounds for Black–Scholes implied volatility' and the applications to root-finding*, arXiv:2302.08758 v2.
- "p." = pagina del PDF.
- Numerazione delle sezioni di LF2026 ricostruita dall'ordine delle sezioni: §1 Introduction; §2 Problem Formulation (§2.1 Normalization, §2.2 Tail-Log Objective and erfcx Decomposition); §3 Solver Design (§3.1 Log-Price Derivatives, §3.2 Choi–Huh–Su L3 Seed, §3.3 Cubic Refinement, §3.4 Optional Jäckel–Newton Polish, §3.5 Guards and Hot Path); §4 Experimental Setup (§4.1–§4.3); §5 Results (§5.1 Accuracy and Timing, §5.2 Jäckel–Newton Polish Diagnostic, §5.3 Operation Costs); §6 Discussion; §7 Conclusions; Appendici A (Benchmark Construction and Worked Examples: A.1 Dataset grids, A.2 Normalisation, A.3 Concrete worked examples), B (Guards and special branches: B.1 Microscopic Bachelier-limit branch, B.2 Choi seed repair), C (Expanded Normalised-Black Evaluation), D (Erfcx Implementation Impact), E (Choi–Huh–Su L3 Seed in ThiopheneIV), F (Monotone Convergence of Chebyshev's Method from the Choi Seed), G (Monotone Halley Convergence for the Complementary Objective).
- Numeri di equazione di LF2026 nel corpo ricostruiti contando le equazioni numerate: (1) normalizzazione, (2) β, (3) formula di Black, (4) obiettivo, (5) ln c, (6) N±, (7) ln(1−c), (8) M±, (9)–(11) derivate, (12)–(13) derivate del ramo complementare, (14) seed L3, (15) passo Euler–Chebyshev, (16) passo di Halley. Per le appendici (stile MDPI, numerazione per lettera) indico sempre anche l'etichetta LaTeX, perché il numero stampato è una mia ricostruzione. Per CHS2024 i numeri stampati di proposizioni, corollari e lemmi non compaiono nel testo: li identifico con il titolo o l'etichetta e con l'ordine di apparizione.

---

## D01

**Dalla fonte**

- LF2026, p. 5, §2.2: il prezzo di Black reale è monotono nella volatilità totale. Però "a particular double-precision evaluation need not be monotone" quando la volatilità totale avanza di un ulp. Il paper attribuisce questa distinzione a `lefloc2024monotonicity`, riferimento che a p. 25 corrisponde a: Le Floc'h, F., *Monotonicity of the Black–Scholes Option Prices in Practice*, post di blog su chasethedevil.github.io (consultato il 19 maggio 2026). Si tratta quindi di un lavoro precedente dello stesso autore.
- LF2026, p. 4, §2.2 (testo accanto alla figura del diagnostico di monotonia): anche quando le tre formule sono accurate in termini assoluti, la sequenza dei prezzi in doppia precisione può non essere monotona sotto incrementi successivi di un ulp. Questo vale per la formula CDF di testo, per la formula erfcx/log normalizzata in β e per la valutazione espansa in stile Jäckel. Il paper dice che una precisione più alta "reduces cancellation but does not turn a rounded double-precision evaluation into the real-valued monotone function".
- LF2026, p. 5, figura "One-ulp price-step diagnostic" (didascalia): F\*/K\* = 0.955, v = 0.05. I punti negativi segnano passi locali verso il basso "despite the monotonicity of the real-valued Black price". Lo stesso caso compare a p. 4, Tabella "Concrete double-precision Black pricing diagnostics", riga "Monotonicity diagnostic, v = 5%": c_ref = 4.94×10⁻³, errori relativi massimi CDF 2.7×10⁻¹⁴, erfcx/log 1.7×10⁻¹⁴, Jäckel espanso 7.1×10⁻¹⁶.
- LF2026, p. 5, §2.2: l'espansione serve a ridurre la cancellazione, ma "should not be read as a floating-point monotonicity guarantee".

**Deduzione mia**

- La risposta è no. In doppia precisione la valutazione non è garantita monotona, e il paper lo mostra con un controesempio esplicito.
- Le formule con meno cancellazione (erfcx/log, Jäckel espanso) riducono l'errore, ma non rendono monotona la valutazione.
- La monotonia dimostrata nelle Appendici F e G riguarda l'aritmetica reale. Non si trasferisce automaticamente alla valutazione in virgola mobile.

---

## D02

**Dalla fonte**

- CHS2024, p. 1 (Introduction) e p. 2, §2.2 "Bounds from Tehranchi (2016)". I limiti vengono da Tehranchi, M.R., *Uniform bounds for Black–Scholes implied volatility*, SIAM J. Financ. Math. 7 (2016), 893–916 (bibliografia, p. 11). Nell'Introduzione (p. 1) la catena dei limiti indica U₁ come "[Prop. 4.3]" di Tehranchi. Nella prima proposizione di §2.2 (etichetta `p:teh`, intestata "Tehranchi [Prop. 4.3]", p. 2) gli autori enunciano:
  - L₁(c) = −2 Φ⁻¹((1−c)/2) = 2 Φ⁻¹((1+c)/2) (limite inferiore);
  - U₁(c) = −2 Φ⁻¹((1−c)/(1+e^k)) = 2 Φ⁻¹((c+e^k)/(1+e^k)) (limite superiore);
  - con L₁(c) ≤ σ ≤ U₁(c).
  Qui c è il prezzo standardizzato di una call OTM, k = |log(F/K)| ≥ 0 e σ = Σ√T (§2.1, p. 2).
- Argomento per L₁ (dimostrazione, p. 2): un'opzione at-the-money (k = 0) vale più di un'opzione out-of-the-money. Quindi c = c(σ) ≤ c(σ; k=0) = Φ(σ/2) − Φ(−σ/2) = 1 − 2Φ(−σ/2). Invertendo si ottiene L₁.
- Argomento per U₁ (dimostrazione, p. 2): un detentore che esercita "incorrectly" quando S_T ≥ K\*, con K\* diverso dallo strike contrattuale K, ottiene un payoff (S_T − K)·1{S_T ≥ K\*} ≤ (S_T − K)⁺. Vale l'uguaglianza solo se K\* = K. Scegliendo K\* = F si ha E[(S_T − K)1{S_T ≥ F}] = Φ(σ/2) − e^k Φ(−σ/2) = 1 − (1+e^k)Φ(−σ/2) ≤ c. Invertendo si ottiene U₁.
- Nella stessa sezione CHS2024 riprendono da Tehranchi anche L₂(c) = d₁⁻¹∘Φ⁻¹(c) (Tehranchi Prop. 4.9, p. 4, dimostrata con c ≤ Φ(d₁), cioè un limite inferiore del delta). Riprendono inoltre il limite di Tehranchi Prop. 4.6, −k/Φ⁻¹(c/(1+e^k)), eq. (2), p. 4, che dichiarano ridondante perché sempre inferiore a L₂.

**Deduzione mia**

- I "limiti più semplici" sono la coppia L₁/U₁ (Tehranchi Prop. 4.3), l'unica coppia enunciata come intervallo inferiore/superiore. Hanno forma chiusa con una sola Φ⁻¹.
- L₁ non dipende da k. CHS2024 lo osserva a p. 4, nella terza osservazione dopo `p:l2`.

---

## D03

**Dalla fonte — LF2026**

- Risultato: Lemma A, "log-concavity of b in v" (etichetta `lem:logconcave`), App. F, p. 21. Enunciato: il prezzo normalizzato b(x,v) è log-concavo in v, cioè g''(v) ≤ 0 per ogni x ≤ 0 e v > 0, con g(v) = ln b(x,v) − ln c_target.
- Dimostrazione (p. 21). Sia f = φ(d₁) il vega e a(v) = f'/f = k²/v³ − v/4. Allora q = g''/g' = a − y, con y = g' = f/b. Si pone H(v) = f − a·b. Si calcola H'(v) = β(v)·b > 0, con β = −a' = 3k²/v⁴ + 1/4. Per v ↓ 0, H ha limite non negativo: per k > 0 si usa un'espansione di Mills, b = f(v³/k² + O(v⁵)), e H → 0; per k = 0, H → φ(0). Quindi H ≥ 0, cioè y ≥ a, cioè q ≤ 0, e g'' = g'q ≤ 0. L'argomento è un'integrazione di una disuguaglianza differenziale con condizione al bordo in v → 0.
- Uso: serve per il Teorema di convergenza monotona di Euler–Chebyshev (`thm:chebyshev-monotone`, p. 21) sull'obiettivo ln c. In particolare dà la disuguaglianza sinistra T(v) > v: da q ≤ 0 e η > 0 segue 1 − qη/2 ≥ 1 (p. 21 e p. 23). Il Lemma B usa inoltre r = y − a ≥ 0, che viene dal Lemma A (p. 22), per ottenere la disuguaglianza destra (nessun overshoot). La log-concavità da sola non basta: serve anche il Lemma B (Remark in App. F, p. 23).

**Dalla fonte — CHS2024**

- Risultato: Lemma 2 (etichetta `lem:2`, p. 10). Il rapporto prezzo/vega c(σ)/φ(d₁(σ)) = R(−d₁) − R(−d₂), con R il rapporto di Mills, è crescente in σ > 0. La log-concavità compare nella dimostrazione della Proposizione `p:nr_log` (p. 10): g(y) = log c(y) − log c ha g'(y) = 1/(prezzo/vega). Dal Lemma 2, "g(y) is strictly increasing and concave (i.e., c(σ) is log-concave)".
- Argomento: si deriva il rapporto in σ e se ne prende il segno usando le proprietà del rapporto di Mills R(x) = Φ(−x)/φ(x), che è strettamente decrescente e convesso (citato da Baricz 2008, p. 5), insieme a d₂ < 0 (p. 10).
- Uso: dimostrare che il metodo di Newton–Raphson sull'obiettivo log-prezzo, eq. (4), converge alla radice dal basso partendo da un qualunque limite inferiore σ₀ ≤ σ (Prop. `p:nr_log`, p. 10).

**Deduzione mia**

- Le due formulazioni sono matematicamente lo stesso enunciato: ln c è concavo come funzione della volatilità totale. Le variabili si corrispondono: CHS σ (con T = 1 senza perdita di generalità, p. 2) ↔ LF v = σ√T, CHS k ↔ LF k = −x.
- In CHS: g' = vega/prezzo = 1/(prezzo/vega). Il rapporto crescente equivale a g' decrescente, quindi g'' < 0.
- In LF: g' = y = f/b e g'' = g'(a − y) ≤ 0.
- Differenze:
  - CHS afferma la concavità stretta; LF dimostra la versione non stretta (≤ 0).
  - Le dimostrazioni sono diverse: proprietà di monotonia e convessità del rapporto di Mills, prese dalla letteratura (CHS), contro un argomento autonomo con la funzione ausiliaria H e un limite asintotico in v → 0 (LF).
  - L'uso è diverso: in CHS basta per Newton, perché funzione concava crescente con partenza dal basso dà niente overshoot. In LF basta solo per la direzione del passo di Euler–Chebyshev, mentre il non-overshoot richiede in più il Lemma B (ψ''' ≥ 0).
- Il ramo superiore di LF (Halley su ln(1−c), App. G) non usa la log-concavità. Usa la convessità e la Schwarziana negativa dell'obiettivo complementare (p. 23).

---

## D04

**Dalla fonte**

- LF2026, p. 1, §1: "Choi, Huh, and Su derive implied-volatility bounds from option-delta inequalities and prove monotone convergence of Newton's method from their lower bounds."
- CHS2024, Proposizione `p:nr_log`, p. 10, §3.2 "New Newton–Raphson methods on the log price". Il metodo è Newton–Raphson sulla funzione obiettivo log-prezzo, eq. (4), g(y) = log c(y) − log c = 0 (p. 9). L'iterazione è σ_{n+1} = G(σ_n), con G(y) = y + [d₁(y)²/2 − log(prezzo/vega)(y) + log(c√(2π))]·(prezzo/vega)(y). Condizione: "The iteration converges to the root σ if a lower bound is used as the initial guess, σ₀ ≤ σ". Dimostrazione: dal Lemma 2, g è strettamente crescente e concava (prezzo log-concavo), quindi Newton da un limite inferiore converge "from below" (p. 10).
- CHS2024, p. 2 (Introduction): "the new NR method is guaranteed to converge to the root from below when the iteration begins from a lower bound". Negli esperimenti scelgono L₃ come seed (p. 10, §3.3).
- CHS2024, p. 9, §3.1: il Newton "naive" sul prezzo, f(y) = c(y) − c, converge se parte dal punto di flesso σ₀ = √(2k) (Manaster–Koehler), non da un limite inferiore.
- ThiopheneIV (LF2026, §1 p. 1, §3.3 p. 6, §4.3 p. 8):
  - usa il seed L3 di CHS;
  - per c ≤ 1/2 applica tre passi di Euler–Chebyshev (ordine 3) su ln c, eq. (15);
  - per c > 1/2 applica tre passi di Halley su ln(1−c), eq. (16).
  - Newton compare solo nel polish opzionale di ThiopheneIV+: una correzione di Newton sul residuo del prezzo β rispetto al prezzo di Jäckel espanso, solo per c ≤ 1/2 (§3.4, p. 7; App. C, p. 18). Compare anche nel ramo microscopico di Bachelier: due correzioni di Newton sull'espansione (App. B.1, p. 15).

**Deduzione mia**

- La sintesi di LF2026 è sostanzialmente corretta, ma imprecisa in tre punti:
  1. Non specifica che si tratta di Newton sul **log-prezzo**. Sul prezzo diretto la garanzia di CHS è diversa: parte dal punto di flesso.
  2. La condizione di CHS vale per **qualunque** valore iniziale σ₀ ≤ σ, non solo per "their lower bounds".
  3. CHS dice "converges … from below". La monotonia della successione è implicita nell'argomento concavo-crescente, ma CHS non la enuncia esplicitamente né la dimostra in dettaglio: la dimostrazione è di due righe.
- ThiopheneIV non usa quel metodo nel nucleo. Riprende da CHS il seed L3 (e la sua proprietà di limite inferiore) e l'obiettivo ln c per c ≤ 1/2. Al posto di Newton applica metodi cubici, la cui convergenza monotona LF dimostra autonomamente (Teoremi in App. F e G). Il Newton di ThiopheneIV+ è un'altra cosa: lavora sul residuo di prezzo, non sul log-prezzo, e non è coperto dal risultato di CHS. LF stesso nota che dopo il polish non c'è più garanzia di limite inferiore (§5.2, p. 11).

---

## D05

**Dalla fonte**

- LF2026, App. A.3, p. 14: per S = 100, K = 100.5, T = 0.01, σ = 0.05, r = 0 il paper calcola e^x = 0.9950248756218906, x = −0.004987541511039051, v_ref = 0.005000000000000001, ln c = −7.776203975967922, c = 4.196019744216237×10⁻⁴. Afferma che il caso "enters the near-ATM small-price seed branch (c ≤ 5×10⁻⁴ and |x| < 0.01), not the microscopic Bachelier branch (c ≤ 10⁻⁶ and |x| ≤ 10⁻⁸)".
- Altrove il paper descrive invece L3 come seed per tutti gli input non microscopici:
  - Abstract (p. 1): il solver "starts from the simple Choi–Huh–Su L3 lower-bound seed".
  - §1 (p. 1): "The solver uses the L3 formula as a global non-Bachelier seed."
  - Didascalia della figura del branch map, §3.5 (p. 7): "The tiny near-ATM guard is tested first. For all remaining inputs the solver forms a Choi L3 seed and repairs it only if it is invalid or non-finite."
  - App. B.2 (p. 16): "The Choi L3 formula is the intended non-Bachelier entry point". Il fallback di riparazione si usa solo se il seed è non finito o non positivo e "is not reached in the extensive benchmark".
  - La formula near-ATM della riparazione, v₀ = √(x² + 2πc²), ha soglie diverse: c < 10⁻⁴ e |x| < 0.01.
  - App. E (p. 20): per k > 0 il seed è p₃ = c(c+E)/(2c+E−1), z₃ = Φ⁻¹(p₃) (E2), con radice (E4). La serie per piccoli prezzi (c < 10⁻⁴) è prevista solo al limite ATM k = 0 (E5–E6).

**Deduzione mia**

- Secondo la descrizione principale del paper, il caso usa il seed **L3 ordinario**. Infatti:
  - x ≠ 0, quindi k > 0 e si usano le formule (E2)/(E4);
  - c = 4.196×10⁻⁴ è lontano dal box microscopico;
  - anche le soglie della riparazione near-ATM (c < 10⁻⁴) non sarebbero soddisfatte, e la riparazione scatta solo se L3 fallisce.
- Le parti del paper **non sono coerenti** su questo punto. L'App. A.3 nomina un "near-ATM small-price seed branch" con soglie c ≤ 5×10⁻⁴ e |x| < 0.01, che non è definito in nessun'altra parte del paper. Non compare nel branch map (§3.5), né in §3.2, né nell'App. E, né nell'App. B.2. Ipotesi mia, non verificabile nelle fonti: è un residuo di una versione precedente del solver.
- Le fonti non permettono di stabilire con certezza quale seed usi il codice per questo caso. Stabiliscono solo che la descrizione dell'algoritmo (abstract, §1, §3.5, App. B.2, App. E) indica L3.

---

## D06

**Output dello strumento T1** (comando: `put 97.0 100 200 0.01 0.97`), riportato esattamente:

```
{
 "outcome": "NOT_INVERTIBLE",
 "status": "BELOW_INTRINSIC",
 "sigma": NaN,
 "v": NaN,
 "message": "prezzo non invertibile: c <= 0",
 "diagnostics": {
  "x": -0.6931471805599453,
  "c": 0.0,
  "was_itm": true,
  "itm_amplification": 1.0,
  "branch": "",
  "seed_source": "",
  "seed_repaired": false,
  "n_accepted_steps": 0,
  "guard": "",
  "v_last_accepted": NaN
 },
 "iterates": [],
 "trace": [
  "P1 S01–S06 normalizzazione OTM",
  "P1 C01 sconto",
  "P1 I04, C04 limiti di non arbitraggio"
 ],
 "deviations": [
  "DV1",
  "DV2",
  "DV3",
  "DV4",
  "DV5",
  "DV6",
  "DV7",
  "DV8"
 ],
 "open_issues": [
  "A41",
  "Q4"
 ]
}
```

**Dalla fonte**

- LF2026, §2.1, p. 2: una put con F < K è ITM e il suo valore OTM si ottiene per parità: C_OTM = P − (K − F), con c = C_OTM/F\* e x = ln(F\*/K\*) ≤ 0, eq. (1). Le Floc'h osserva (§1, p. 1) che "nearly in-the-money prices can lose time value before the solver is called".
- CHS2024, §2.1, p. 2: il prezzo standardizzato è una biiezione tra σ ∈ (0, ∞) e c ∈ (0, 1). Quindi la volatilità implicita esiste solo per 0 < c < 1. Il limite inferiore del prezzo non scontato è il valore intrinseco [θ(F − K)]⁺.

**Deduzione mia**

- Il prezzo non scontato è 97.0/0.97 = 100. Coincide con il valore intrinseco della put, K − F = 200 − 100 = 100. Il valore temporale è quindi nullo e il prezzo OTM normalizzato è c = 0, come riportato dallo strumento (`c: 0.0`). La log-moneyness riportata, x = −0.6931…, corrisponde a ln(100/200).
- Con c = 0 il prezzo è sul bordo del dominio di non arbitraggio. In aritmetica esatta corrisponde al limite σ → 0, e nessuna volatilità positiva lo riproduce (biiezione di CHS2024 su c ∈ (0, 1)). Lo strumento quindi correttamente non restituisce una volatilità (`sigma: NaN`, esito `NOT_INVERTIBLE`, stato `BELOW_INTRINSIC`). Il trace mostra che il calcolo si ferma alla normalizzazione e al controllo dei limiti: non viene calcolato alcun seed e non si fanno passi.
- Interpretazione pratica: la quotazione non contiene informazione sulla volatilità. Può derivare da un prezzo arrotondato al valore intrinseco, oppure da una volatilità così bassa, a scadenza 0.01 anni e strike al doppio del forward, che il valore temporale non è rappresentato nella quotazione. Le fonti non permettono di distinguere questi casi. Lo stato si chiama `BELOW_INTRINSIC` ma il messaggio dice "c <= 0": qui il prezzo è uguale all'intrinseco, non strettamente inferiore.
- Il campo `itm_amplification` vale 1.0 anche se `was_itm` è true. Secondo la specifica dello strumento dovrebbe essere prezzo/valore OTM, che qui non è definito (valore OTM nullo). Lo riporto senza reinterpretarlo.

---

## D07

**Dalla fonte**

- LF2026, §5.1, p. 9, figura "Fixed-x convergence slices for the Choi L3 seed and the ThiopheneIV refinement chain" (etichetta `fig:thiophene-fixed-x-convergence`). Secondo la didascalia, ogni pannello fissa la log-moneyness e varia la volatilità totale di riferimento. Le curve mostrano l'errore relativo di volatilità totale dopo il seed e dopo uno, due e tre passi di raffinamento. I valori sono "floored at 10⁻¹⁸ only for log-scale plotting". Il testo (p. 9) dice solo che i passi "compress the error to the double-precision floor across the diagnostic grid".

**Deduzione mia**

- **L'informazione non è nelle fonti.** Il testo del paper non riporta i valori numerici delle curve. Non indica nemmeno quali valori di x compaiono nei pannelli di questa figura. L'unico valore di x esplicitato per figure analoghe è x = −10⁻⁸, nel primo pannello della figura di confronto con Jäckel (p. 10). Un "errore relativo esatto dopo il secondo passo per x = −0.1 e v = 0.1" non si può quindi ricavare né citare. Non fornisco un valore per non inventarlo.

---

## D08

**Dalla fonte — CHS2024**

- Osservazione dopo il Corollario "Second tighter lower bound" (`c:l3`), p. 7: "unlike L₂(c), L₃(c) becomes exact when k = 0 (ATM)". Ne segue la catena L₁(c) = L₃(c) = L_U23(c) = σ = U₂₃(c) = U₃(c) = U₁(c) per k = 0. Sono esclusi L₂ e U₂.
- Eq. (1), p. 2: d₁⁻¹(x) = x + √(x² + 2k), che per k = 0 vale 2(x)⁺.
- p. 8, commento alle figure: L₃ non è sempre più stretto di L₁, perché ci sono eccezioni vicino a k ≈ 0 (figura con σ fisso).

**Dalla fonte — LF2026**

- App. E, p. 20: al limite ATM k = 0 l'eq. (E2) (`choi-probability`) si riduce a p₃ = (1+c)/2 e il prezzo di Black è c = 2Φ(v/2) − 1. Il seed è quindi v_ATM = 2Φ⁻¹((1+c)/2), eq. (E5) (`choi-atm`). Per prezzi piccoli si usa la serie v_ATM ≈ √(2π)·c·(1 + πc²/12) per c < 10⁻⁴, eq. (E6) (`choi-atm-series`), "to avoid spending an inverse-normal evaluation on an almost linear case". Se un passo produce un seed non finito o non positivo, si ricorre alla salvaguardia asintotica.
- Per prezzi molto piccoli, anche esattamente ATM, prima del seed L3 si testa il ramo microscopico di Bachelier (§3.5, p. 7; App. B.1, p. 15). Le condizioni sono c ≤ 10⁻⁶, |x| ≤ 10⁻⁸ e x ≤ 0. Con m = −x = 0 la sottovia "deep-tail" non si applica (richiede m > 0). Si usano quindi il seed razionale di Bachelier (Le Floc'h, *Fast and Accurate Analytic Basis Point Volatility*) e due correzioni di Newton sull'espansione I₀ − I₂/8 + I₄/128 (p. 15).
- Riparazione (App. B.2, p. 16), solo se L3 fallisce: per c < 10⁻⁴ e |x| < 0.01, v₀ = √(x² + 2πc²). LF2026 dichiara questi rami "outside the real-arithmetic convergence proof".

**Dimostrato / non dimostrato**

- *Dimostrato o derivato nelle fonti.* L3 è un limite inferiore (Corollario `c:l3` di CHS2024, p. 7). La riduzione ATM p₃ = (1+c)/2 e la formula c = 2Φ(v/2) − 1 a k = 0 sono derivazioni esplicite di LF2026 (p. 20). CHS2024 dimostra c(σ; k=0) = 1 − 2Φ(−σ/2) nella dimostrazione di L₁ (p. 2). La convergenza monotona dei passi da un seed ≤ radice è dimostrata da LF2026 anche per k = 0: il Lemma A tratta esplicitamente il caso k = 0 (p. 21).
- *Affermato senza dimostrazione dedicata.* L'esattezza di L₃ a k = 0 è enunciata da CHS2024 in un'osservazione, senza una dimostrazione separata.
- *Non dimostrato.*
  - Per la serie (E6) LF2026 non dà derivazione, stima d'errore né prova che conservi la proprietà di limite inferiore.
  - Il ramo microscopico di Bachelier non ha una prova di convergenza o di accuratezza. È supportato solo da esempi numerici (pp. 15–16).
  - I rami di riparazione sono dichiarati fuori dalla prova.

**Deduzione mia**

- A k = 0 si ha p₃ = c(c+1)/(2c) = (1+c)/2 e d₁⁻¹(z) = 2z⁺. Quindi L₃ = 2Φ⁻¹((1+c)/2) = L₁, ed è l'inversa esatta di c = 2Φ(σ/2) − 1. Questo verifica algebricamente l'osservazione di CHS2024 e coincide con (E5) di LF2026.
- Mio calcolo: l'espansione di 2Φ⁻¹((1+c)/2) in c dà √(2π)c + (2π)^{3/2}c³/24 + …, cioè √(2π)c(1 + πc²/12) ai primi due termini, coerente con (E6). Il segno del resto troncato, quindi se la serie resti sotto la radice, non è trattato nelle fonti.
- Riepilogo per un'opzione esattamente ATM secondo LF2026:
  - c ≤ 10⁻⁶: ramo microscopico di Bachelier, senza seed L3;
  - 10⁻⁶ < c < 10⁻⁴: serie (E6);
  - c ≥ 10⁻⁴: (E5).
  Il paper non dice esplicitamente quale formula si usi per c > 1/2 a k = 0. L'App. E dice solo che "the same seed" è raffinato con ln(1−c), quindi presumibilmente (E5).

---

## D09

**Dalla fonte**

- Il lavoro è P. Jäckel, *Let's Be Rational*, Wilmott, pp. 40–53, DOI 10.1002/wilm.10395. CHS2024 lo cita come Jäckel (2015), vol. 2015 (bibliografia, p. 11). LF2026 lo cita come `jaeckel2017`, con anno "2017" e volume "2015" (bibliografia, p. 25). Lo stesso DOI identifica lo stesso articolo.
- **CHS2024**, §3.2, p. 9: l'obiettivo log non è del tutto nuovo. Jäckel usava il reciproco del log-prezzo, g(y) = 1/log c(y) − 1/log c, per prezzi molto bassi. Usava il log del prezzo complementare, g(y) = log(1 − c(y)) − log(1 − c), per prezzi molto alti. CHS2024 dice: "To the best of our knowledge, the objective function in Eq. (4) with simple log price is new in the literature, and we use it for all price ranges uniformly." Nella stessa sezione 3 (p. 7) Jäckel è citato, con Glau et al., come uno degli algoritmi più efficienti.
- **LF2026**:
  - §2.2, p. 2: "Following Jäckel and Choi et al., the iteration is performed in logarithmic price space rather than on the raw price residual."
  - §1, p. 1: Let's Be Rational "remains the natural reference implementation" e "combines normalised prices, region-dependent asymptotics, complementary objectives, and carefully selected iterations".
  - §4.3, p. 8: "Region-dependent asymptotic expansions, log-space iteration, and a complementary objective", con API normalizzata β = c√(F/K) e due iterazioni di default.
  - §6, p. 12: robustezza da normalizzazione, regioni asintotiche, obiettivi complementari.
  - LF2026 usa inoltre il valutatore di prezzo "espanso" di Jäckel (App. C) come riferimento e come bersaglio del polish.
- **Obiettivi di ThiopheneIV** (LF2026, eq. (4), p. 2; §1, p. 1): ln c − ln c_target per c_target ≤ 1/2 (Euler–Chebyshev); ln(1−c) − ln(1−c_target) per c_target > 1/2 (Halley).

**Deduzione mia**

- Differenza principale: CHS2024 propone un **unico** obiettivo, il log-prezzo semplice ln c, usato uniformemente su tutto (0, 1) con Newton. ThiopheneIV invece **divide** il dominio a c = 1/2:
  - nella metà bassa usa lo stesso ln c di CHS, ma con Euler–Chebyshev invece di Newton;
  - nella metà alta usa il log complementare ln(1−c), cioè l'obiettivo che CHS attribuisce a Jäckel per i prezzi alti.
  ThiopheneIV si colloca quindi tra i due: riprende ln c da CHS e ln(1−c) da Jäckel. Non usa il reciproco del log-prezzo che CHS attribuisce a Jäckel per i prezzi bassi.
- LF2026 osserva (Remark finale dell'App. F, p. 23) che la sua prova su ln c copre anche c ≈ 1. La scelta di ln(1−c) è quindi una scelta di condizionamento ("loss of scale in ln(c) near the upper price bound", p. 3), non di convergenza. Questo è coerente con CHS, che dimostra la convergenza di ln c su tutto il dominio.
- Le soglie esatte con cui Jäckel definisce le regioni "very low" e "very high" non sono riportate in nessuna delle due fonti.
- L'attribuzione di LF2026 ("Following Jäckel…") è generica: non specifica quale forma logaritmica Jäckel usi. CHS2024 è più preciso.

---

## D10

**Dalla fonte**

- LF2026, App. G "Monotone Halley Convergence for the Complementary Objective", p. 24, equazione con etichetta `halley-loggap-map` (numero stampato da me ricostruito come (G4): quarta equazione numerata dell'App. G). La mappa è:

  T_H(v) = v − [G(v)/G'(v)] / [1 − ½ G(v)G''(v)/G'(v)²] = v + η(v)/(1 − ½λ(v)) = v + η(v)/(1 + ½R(v)η(v)).

  Le quantità sono definite così:
  - Q(x,v) = 1 − b(x,v);
  - G(v) = ln Q\* − ln Q(x,v), obiettivo complementare **crescente** (etichetta `halley-loggap-objective`, p. 23);
  - η = −G/G', R = G''/G' (p. 24);
  - λ = GG''/G'² = −Rη.
  Il Teorema `thm:loggap-halley-monotone` (p. 24) dà 0 < T_H(v) − v ≤ v\* − v.
- Corpo del testo, §3.3, p. 6, eq. (16) (`halley-main`): v_{n+1} = v_n + η_n/(1 − ½λ_n), con η_n = −(ℓ_q(v_n) − ℓ_q(v\*))/ℓ_q'(v_n) > 0, λ_n = (ℓ_q(v_n) − ℓ_q(v\*))ℓ_q''(v_n)/[ℓ_q'(v_n)]² e ℓ_q(v) = ln(1 − c(x,v)). L'obiettivo implicito è ℓ_q(v) − ℓ_q(v\*), che è **decrescente** in v. Lo stesso segno compare in eq. (4), p. 2: ln(1−c) − ln(1−c_target). In §1, p. 1, invece l'obiettivo è scritto con il segno di G: F(v) = ln(1−c_target) − ln(1−c(x,v)).

**Deduzione mia**

- Il passo coincide perché Halley è invariante rispetto al cambio di segno dell'obiettivo. Se F̃ = −G:
  - η = −F̃/F̃' = −(−G)/(−G') = −G/G' (numeratore e denominatore cambiano entrambi segno);
  - λ = F̃F̃''/F̃'² = (−G)(−G'')/G'² = GG''/G'² (due cambi di segno nel numeratore, un quadrato al denominatore).
  Quindi η e λ, e con essi il passo v + η/(1 − λ/2), sono identici.
- Verifica sulle definizioni del corpo: con G = −(ℓ_q − ℓ_q(v\*)) si ha G' = −ℓ_q', quindi −G/G' = −(ℓ_q − ℓ_q(v\*))/ℓ_q', che è proprio η_n di (16). Inoltre η_n > 0 perché, per v_n < v\*, 1 − c(v_n) > 1 − c(v\*) e ℓ_q' < 0.
- Anche R = G''/G' = ℓ_q''/ℓ_q' è invariante (rapporto). Quindi la formula di (13) per ℓ_q''/ℓ_q' è direttamente R = a + y dell'App. G. Ho verificato che −(h+t)(½ − x/v²) = −d₁·d₁' = a(v) e che 2/(√(2π)S) = −ℓ_q' = y.
- Perché l'appendice usa l'orientamento crescente: la dimostrazione riscrive Halley come Newton su Ψ = G/√G' (p. 25), che richiede G' > 0. Con l'obiettivo decrescente si dovrebbe usare √(−G'). Il passo resta lo stesso, ma l'argomento di concavità va riformulato.
- Nel paper c'è un'incoerenza di segno solo formale tra §1 (crescente) ed eq. (4)/(16) (decrescente). Non ha conseguenze sul passo.

---

## D11

**Dalla fonte**

- LF2026, Remark 1 (primo Remark del paper), §2.2, p. 3: "The scaled complementary error function erfcx(z) = e^{z²} erfc(z) is bounded and positive for all real z. Consequently, the difference N⁺ − N⁻ remains computable even when the price itself would underflow to zero in double precision." Secondo il paper questa è la ragione principale della formulazione log-prezzo: f(v) resta ben definita e regolare "for arbitrarily deep OTM options".
- Argomenti nella Proposizione 1, eq. (5)–(6), p. 2: N⁺ = erfcx(−(h+t)/√2) e N⁻ = erfcx(−(h−t)/√2), con h = x/v, t = v/2, x ≤ 0. Quindi h + t = d₁ e h − t = d₂.
- Definizioni utili nelle fonti: Φ(z) = ½ erfc(−z/√2) (LF2026, p. 2). R(x) = Φ(−x)/φ(x) = √(π/2)·erfcx(x/√2), strettamente decrescente e convesso (CHS2024, p. 5 e p. 10).
- LF2026 stesso, §4.1, p. 8: la formula erfcx/log "can lose relative bits in nearly-ATM, very-low-volatility cases because it subtracts two close erfcx values". Si veda anche §5.1, p. 10.

**Deduzione mia (valutazione)**

- *Positività*: corretta per ogni z reale, perché erfc(z) = 2Φ(−√2 z) > 0.
- *Limitatezza "for all real z"*: **errata**. Per z → −∞, erfc(z) = 2Φ(−√2 z) → 2, quindi erfcx(z) ~ 2e^{z²} → ∞. erfcx è limitata solo su semirette del tipo z ≥ z₀. Per la monotonia di R, decrescente, vale erfcx(z) ≤ erfcx(0) = 1 per z ≥ 0.
- *Dominio della Proposizione 1* (x ≤ 0, v > 0):
  - N⁻: l'argomento è −d₂/√2, con d₂ = x/v − v/2 < 0 sempre. L'argomento è quindi sempre positivo e N⁻ ∈ (0, 1). Qui l'affermazione vale.
  - N⁺: l'argomento è −d₁/√2, e d₁ = x/v + v/2 > 0 quando v > √(2k). Per v grande l'argomento tende a −∞ e N⁺ cresce come ~2e^{d₁²/2}, senza limite. In doppia precisione erfcx può andare in overflow per d₁ abbastanza grande, anche se il prodotto con il fattore e^{−(h²+t²)/2} resterebbe finito. Quindi sul dominio completo della Proposizione 1 la limitatezza **non** vale.
- *Dominio effettivamente usato dal solver* (deduzione mia dalle fonti, in aritmetica esatta). Il ramo ln c si usa solo per c ≤ 1/2, e gli iterati restano in [v₀, v\*] (Teorema App. F). Il delta alla radice soddisfa Φ(d₁(v\*)) ≤ (1+c)/2 ≤ 3/4 (CHS2024, ultima osservazione dopo `c:l3`, p. 7). Quindi d₁(v_n) ≤ Φ⁻¹(3/4) e l'argomento di N⁺ è limitato inferiormente: N⁺ resta limitato. Nel ramo c > 1/2, Prop. 2 (M⁺ = erfcx(d₁/√2)), il seed soddisfa L₃ ≥ L₂ = d₁⁻¹(Φ⁻¹(c)), quindi d₁(v_n) ≥ Φ⁻¹(c) > 0: anche gli argomenti di M± sono positivi. Nell'uso pratico la conclusione del Remark (evitare l'underflow) regge, ma la motivazione enunciata ("bounded for all real z") è falsa così come scritta.
- *"N⁺ − N⁻ remains computable"*: vero nel senso che non va in underflow. Per la decrescenza di erfcx e −d₁ < −d₂ si ha anche N⁺ > N⁻ > 0. Non è però vero in senso di accuratezza relativa: vicino all'ATM con v piccolo N⁺ ≈ N⁻ e la differenza subisce cancellazione, come LF2026 riconosce a p. 8 e p. 10.

---

## D12

**Dalla fonte**

- LF2026, §5.1, Tabella "Accuracy against rounded multiprecision Black reference prices and latency by dataset" (`tab:accuracy`), p. 9. Colonna Market, blocco "Accuracy – max error (ulp of reference total volatility)":

  | Solver | Errore massimo |
  |---|---|
  | Jäckel (Let's Be Rational) | 29 |
  | ThiopheneIV | 177 |
  | ThiopheneIV+ | 29 |

  Nella stessa tabella l'errore assoluto massimo di volatilità totale di ThiopheneIV+ su Market è 8.9×10⁻¹⁶. Le latenze su Market sono 204 / 170 / 215 ns per chiamata.
- **Unità**: ulp della volatilità totale di riferimento (p. 9). Per ogni caso l'errore è |v̂ − v_ref| / (nextUp(v_ref) − v_ref), con v̂ = σ̂√T. È "the local double-precision spacing at the reference volatility, not a fixed decimal tolerance". Esempio del paper: a v_ref = 0.20 un ulp vale 2.7755575615628914×10⁻¹⁷; 8 ulp corrispondono a circa 2.22×10⁻¹⁶ in assoluto, cioè circa 1.11×10⁻¹⁵ in relativo. La tabella riporta il massimo di questa quantità su ogni dataset.
- **Prezzi di input** (p. 9; §4.1, p. 8; App. A.2, p. 13): prezzi di Black calcolati in multiprecisione alla volatilità totale nota v_ref, arrotondati a doppia precisione e passati al solver come prezzi OTM normalizzati c = C_OTM/F\*. Le opzioni ITM sono rappresentate tramite la gamba OTM di parità; tutti i dataset generati usano call. Il confronto è quindi contro un oracolo multiprecisione, non contro la formula erfcx/log interna.
- **Dataset Market** (§4.2, p. 8; App. A.1, p. 13): 7151 casi. S = 100, r = 0.03, K = 100·linspace(0.7, 1.5, 30), T ∈ {1/252, 5/252, 21/252, 63/252, 0.5, 1, 2, 5}, σ = linspace(0.05, 1.5, 30). Si applicano i filtri: ln c finito, ≤ −10⁻¹⁵ e ≥ −708, c ∈ (0, 1).

**Deduzione mia**

- I valori Market sono coerenti con la Tabella dell'App. D (riga Commons: ThiopheneIV 177, ThiopheneIV+ 29, p. 19) e con la Tabella del polish (riga 1: 177, p. 10).
- In altre colonne le due tabelle differiscono leggermente. Ad esempio, per ThiopheneIV la colonna Jäckel vale 89 nella tabella principale e 63 nella riga Commons dell'App. D; CLY-20 vale 62 contro 49. Il paper non spiega queste differenze; Market non è interessato.

---

## D13

**Dalla fonte**

- CHS2024, Corollario "Second tighter lower bound" (`c:l3`), p. 7: L₃(c) = d₁⁻¹∘Φ⁻¹(c(c+e^k)/(2c+e^k−1)) è un limite inferiore di σ ed è più stretto di L₂. La dimostrazione usa U₁ (Prop. `p:teh`) e la monotonia in k del rapporto prezzo/delta (Lemma 1, p. 5). Ipotesi del quadro (§2.1, p. 2): prezzo standardizzato di una call OTM, k = |log(F/K)| ≥ 0, c ∈ (0, 1) (biiezione con σ ∈ (0, ∞)), σ = Σ√T, aritmetica reale con Φ e Φ⁻¹ esatte.
- LF2026, App. F, p. 21: "Choi et al. prove the lower-bound property: 0 < v₀ ≤ v\* for all admissible (x, c)".

**Elementi del calcolo di LF2026 che escono da queste condizioni**

1. Φ⁻¹ approssimata: è valutata con "a piecewise rational approximation" (§3.2, p. 6).
2. Clamp e rifiuti: p₃ è forzato all'intervallo aperto rappresentabile e i denominatori non positivi o non finiti sono rifiutati (App. E, p. 20).
3. La serie ATM (E6) per c < 10⁻⁴ (p. 20) è un'approssimazione, non la formula L3 esatta.
4. La riparazione del seed (App. B.2, p. 16) usa √(x² + 2πc²), il seed asintotico con D, √(2|x|) e il floor 10⁻¹⁰.
5. Il ramo microscopico di Bachelier (App. B.1, p. 15) non usa L3.
6. Gli input stessi sono prezzi arrotondati a doppia precisione (§4.1, p. 8). I prezzi ITM possono perdere valore temporale prima della chiamata (§1, p. 1).
7. Il "near-ATM small-price seed branch" (c ≤ 5×10⁻⁴, |x| < 0.01), menzionato solo in App. A.3 (p. 14).
8. Il polish di ThiopheneIV+ (§3.4, App. C): dopo il polish "not evidence that the polished method remains a lower bound" (§5.2, p. 11).

**Che cosa afferma LF2026 sulle conseguenze**

- §3.2, p. 6: i passi cubici successivi e il polish "absorb the last-bit differences" introdotte dall'approssimazione di Φ⁻¹.
- App. B.2, p. 16: i rami di riparazione "are outside the real-arithmetic convergence proof; their role is only to ensure that rounded or adversarial inputs still reach a finite positive starting point". La riparazione non viene raggiunta nel benchmark.
- §6, p. 12: questi rami "do not contradict the convergence theorem; they protect the preconditions under which the theorem and the floating-point evaluation are useful".
- §7, p. 13: "The proof guarantees the mathematical iteration once its preconditions are met."
- §2.2, p. 5: la valutazione in doppia precisione non è garantita monotona.
- §5.1, p. 10: la separazione tra ThiopheneIV e ThiopheneIV+ per x = −10⁻⁸ è un limite della formula di prezzo, "not a sign that the Choi seed or the three cubic refinement steps have failed to converge".

**Deduzione mia**

- LF2026 non afferma né dimostra che il seed calcolato in virgola mobile resti sotto la radice. Se, per arrotondamento, v₀ superasse leggermente v\*, i Teoremi delle App. F e G (formulati per v ∈ (0, v\*)) non si applicherebbero più. Il paper non tratta questo caso: si limita a dire che le differenze dell'ultimo bit vengono assorbite.
- Lo stesso vale per la serie (E6) e per i seed di riparazione: nessuna prova che siano limiti inferiori.

---

## D14

**Dalla fonte**

- CHS2024, §3.3 "Numerical Experiment", p. 10: il rapporto prezzo/vega è valutato tramite erfcx, con R(x) = √(π/2)·erfcx(x/√2), "because a fast evaluation algorithm [Johnson 2015, Faddeeva package] is available in Python scipy package". Il costo di un'iterazione risulta quindi simile a quello del Newton naive. Riferimento: Johnson, S.G., *Faddeeva package* (2015), MIT ab-initio wiki (bibliografia, p. 11). CHS2024 non riporta valutazioni dell'accuratezza di erfcx. Le loro metriche (p. 10) sono l'errore log |g(σ_n)|, massimo dell'ordine di 10⁻⁸ dopo 4 iterazioni e di 10⁻¹³ dopo 5, e la differenza massima σ₄ − σ₅ = 7×10⁻¹⁰.
- LF2026, §2.2, p. 4: erfcx deve essere un'implementazione di qualità, non il prodotto letterale e^{z²}erfc(z) nella coda positiva. Valutazioni del paper:
  - Apache Commons Numbers: "of the highest quality (the best accuracy)";
  - Cody (Netlib): "nearly as good";
  - Johnson, in SpecialFunctions.jl di Julia: "less accurate, but may still be satisfactory (especially with the polishing step)".
- LF2026, App. D, Tabella `tab:accuracy_erfcx`, p. 19. Errore massimo in ulp della volatilità totale di riferimento, colonne CLY-3D, CLY-20, CLY-80, Jäckel, Market, Corners, Stress, HighVol:

  | Solver | Implementazione erfcx | CLY-3D | CLY-20 | CLY-80 | Jäckel | Market | Corners | Stress | HighVol |
  |---|---|---|---|---|---|---|---|---|---|
  | ThiopheneIV | Cody | 190 | 52 | 8 | 142 | 520 | 557 | 285 | 2 |
  | ThiopheneIV | Commons | 133 | 49 | 8 | 63 | 177 | 329 | 138 | 2 |
  | ThiopheneIV | Johnson | 400 | 71 | 16 | 97 | 1210 | 537 | 484 | 3 |
  | ThiopheneIV+ | Cody | 23 | 5 | 4 | 14 | 30 | 41 | 33 | 2 |
  | ThiopheneIV+ | Commons | 23 | 5 | 4 | 13 | 29 | 41 | 33 | 2 |
  | ThiopheneIV+ | Johnson | 22 | 5 | 7 | 13 | 29 | 41 | 32 | 3 |

  Conclusione del paper: "The polished ThiopheneIV+ path is robust across erfcx choices. The unpolished fast solver is where Apache Commons implementation is clearly better".
- LF2026, §5.3, Tabella dei costi, p. 12: "1 exact erfcx (Boost/Commons)" costa 5.9 ns.

**Deduzione mia**

- I due paper **non si possono confrontare direttamente**:
  1. CHS2024 sceglie erfcx per velocità e disponibilità, non per accuratezza, e non misura l'effetto dell'implementazione.
  2. Le metriche sono diverse: errore log-prezzo e differenze di σ dell'ordine di 10⁻¹⁰–10⁻¹³ in CHS2024, contro ulp della volatilità totale rispetto a prezzi multiprecisione in LF2026. Le differenze tra implementazioni di erfcx rilevate da LF2026 (decine o centinaia di ulp, cioè circa 10⁻¹⁴–10⁻¹³ relativi) sono al di sotto della risoluzione degli esperimenti di CHS2024.
  3. I solver sono diversi: Newton con 4–5 iterazioni contro 3 passi cubici con o senza polish. Sono diversi anche le griglie e gli ambienti (Python/SciPy contro Java/Apache Commons e Julia).
  4. Il "Johnson" dei due paper sembra lo stesso autore e algoritmo (Faddeeva package), ma in implementazioni diverse: SciPy in CHS2024, SpecialFunctions.jl in LF2026. Le fonti non dicono se siano numericamente identiche. I risultati di LF2026 per "Johnson" quindi non si trasferiscono automaticamente alla configurazione di CHS2024.
- Il testo stampato di LF2026 non contiene alcuna valutazione dell'erfcx di SciPy.

**Scelta di implementazione (strumento T1)**

- Secondo la sua documentazione (deviazione DV8), lo strumento T1 usa erfc/erfcx e Φ⁻¹ di SciPy e non applica il polish (DV7). È quindi nella configurazione (ThiopheneIV senza polish) che, secondo la Tabella dell'App. D, è più sensibile alla scelta di erfcx. Le prestazioni dell'erfcx di SciPy non sono valutate in LF2026.
