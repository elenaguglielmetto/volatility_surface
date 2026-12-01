# Risposte

Nota generale sui riferimenti: le pagine sono le pagine del PDF. Quando il numero stampato di un'equazione, proposizione o lemma non è leggibile nei passaggi, indico l'etichetta LaTeX (es. `eq:choi-atm`) e lo dichiaro; non invento numeri.

## D01

**Dalla fonte**
- LF2026, p. 5, Sez. "Tail-Log Objective and erfcx Decomposition": il prezzo di Black reale è monotono nella volatilità totale, ma una particolare valutazione in doppia precisione *non è necessariamente* monotona quando l'input viene aumentato di un ulp; "this distinction is highlighted in" [lefloc2024monotonicity]. L'espansione (formula con meno cancellazione) "is valuable for reducing cancellation", ma non va letta come garanzia di monotonia in floating point.
- LF2026, p. 4, stessa sezione: anche quando tutte e tre le formule (CDF da manuale, erfcx/log beta-normalizzata, forma espansa alla Jäckel) sono accurate in termini assoluti, la sequenza dei prezzi in doppia precisione può non essere monotona per incrementi successivi di un ulp di v; succede per tutte e tre. Una precisione più alta "reduces cancellation but does not turn a rounded double-precision evaluation into the real-valued monotone function".
- LF2026, p. 5, figura `fig:pricing-formula-monotonicity-diagnostic`: diagnostica del passo di prezzo a un ulp per F*/K* = 0.955 e v = 0.05; i punti negativi sono passi locali verso il basso nonostante la monotonia del prezzo reale. La Tabella `tab:pricing-diagnostics` (p. 4) riporta per lo stesso caso errori relativi massimi 2.7e-14 (CDF), 1.7e-14 (erfcx/log), 7.1e-16 (espansa).
- Fonte dell'osservazione (bibliografia LF2026, p. 25): Le Floc'h, F., *Monotonicity of the Black–Scholes Option Prices in Practice*, post online su chasethedevil.github.io (consultato il 19 maggio 2026).

**Deduzione mia**
- Risposta breve: no, la monotonia non è garantita in doppia precisione. Le formule con meno cancellazione riducono l'errore assoluto, ma non eliminano i passi negativi. La monotonia dimostrata nel paper vale solo in aritmetica esatta. L'osservazione viene da un lavoro dello stesso autore: un post del blog, non un articolo con revisione paritaria.

## D02

**Dalla fonte**
- CHS2024 riprendono i limiti più semplici da Tehranchi (2016), *Uniform bounds for Black–Scholes implied volatility*, SIAM J. Financ. Math. 7, 893–916 (bibliografia CHS2024, p. 11).
- Dove: CHS2024, p. 2, Sez. 2.1 "Bounds from Tehranchi (2016)", proposizione etichettata `p:teh` e attribuita a "[Tehranchi 2016, Prop. 4.3]". Nelle variabili standardizzate di CHS2024 (p. 2, Sez. "Standardized Black–Scholes formula": c = prezzo OTM standardizzato, σ = Σ√T, k = |log(F/K)| ≥ 0):
  - L₁(c) = −2 Φ⁻¹((1−c)/2) = 2 Φ⁻¹((1+c)/2);
  - U₁(c) = −2 Φ⁻¹((1−c)/(1+e^k)) = 2 Φ⁻¹((c+e^k)/(1+e^k));
  - con L₁(c) ≤ σ ≤ U₁(c).
- Argomento finanziario (dimostrazione della stessa proposizione, p. 2):
  - **Limite inferiore**: un'opzione at-the-money (k = 0) vale più di una OTM, quindi c = c(σ) ≤ c(σ; k=0) = 1 − 2Φ(−σ/2). Invertendo si ottiene L₁.
  - **Limite superiore**: si immagina un detentore che esercita "in modo errato" quando S_T ≥ K* invece che quando S_T ≥ K. Il payoff (S_T − K)·1{S_T ≥ K*} è sempre ≤ (S_T − K)⁺, con uguaglianza solo se K* = K. Con K* = F si ottiene E[...] = 1 − (1+e^k)Φ(−σ/2) ≤ c, da cui U₁.
- Nell'introduzione (p. 1) CHS2024 riportano anche la catena completa dei limiti: −k/Φ⁻¹(c/(1+e^k)) [Tehranchi Prop. 4.6] ≤ L₂ [Tehranchi Prop. 4.9] ≤ L₃ ≤ L_U23 ≤ σ ≤ U₂₃ ≤ U₃ ≤ U₁ [Tehranchi Prop. 4.3].

**Deduzione mia**
- L₁ non dipende da k: dice solo che il prezzo ATM è il massimo. U₁ invece confronta l'opzione con una strategia di esercizio sub-ottimale e inverte quella stima.
- Il numero stampato della proposizione in CHS2024 (probabilmente "Proposition 1" o "2.1") non è leggibile nei passaggi. Ne riporto quindi solo l'etichetta e l'attribuzione [Tehranchi, Prop. 4.3].

## D03

**Dalla fonte**
- **CHS2024**: p. 10, Sez. "New Newton–Raphson methods on the log price" (`ss:nr_log`), Lemma `lem:2` (probabilmente "Lemma 2") e Proposizione `p:nr_log`.
  - Il Lemma 2 afferma che il rapporto prezzo/vega c(σ)/φ(d₁(σ)) = R(−d₁) − R(−d₂), con R il rapporto di Mills, è crescente in σ.
  - Argomento: la derivata vale (d₂/σ)[R'(−d₁) − R'(−d₂)] − R'(−d₂) > 0, perché R è decrescente e convessa e d₂ < 0. CHS2024 (p. 5) richiamano che R è strettamente decrescente e convessa [Baricz 2008].
  - Nella dimostrazione della Proposizione: g(y) = log c(y) − log c ha g' = 1/(prezzo/vega), quindi dal Lemma 2 g è "strictly increasing and concave (i.e., c(σ) is log-concave)".
  - Proprietà dimostrata: il **Newton–Raphson sull'obiettivo log**, avviato da un limite inferiore σ₀ ≤ σ, converge a σ dal basso.
- **LF2026**: p. 21, App. "Monotone Convergence of Chebyshev's Method from the Choi Seed", Lemma A (`lem:logconcave`): b(x,v) è log-concava in v, cioè g''(v) ≤ 0 per ogni x ≤ 0 e v > 0.
  - Argomento: con a(v) = f'/f = k²/v³ − v/4 (f = vega) si ha q = g''/g' = a − y, con y = f/b. Si pone H(v) = f − a·b; risulta H' = β·b con β = 3k²/v⁴ + 1/4 > 0. Il limite di H per v→0 è ≥ 0 (0 per k > 0 tramite l'espansione di Mills; φ(0) per k = 0). Quindi H ≥ 0, da cui q ≤ 0 e g'' ≤ 0.
  - Uso: nel Teorema `thm:chebyshev-monotone` (p. 21), con dimostrazione a p. 23, il lemma serve per la disuguaglianza sinistra T(v) > v del passo **Euler–Chebyshev** su ln(c). La disuguaglianza destra (assenza di overshoot) richiede un secondo lemma, `lem:scalar`, sulla curvatura (p. 23, Remark).
  - LF2026 (p. 23, App. Halley) precisa che il ramo Halley su ln(1−c) **non** usa la log-concavità, ma la Schwarziana negativa.

**Deduzione mia**
- Gli enunciati sono equivalenti nel contenuto. CHS2024 standardizzano con c = prezzo OTM / min(F,K), σ = Σ√T e k = |log(F/K)| ≥ 0 (p. 2). Coincidono con c = C_OTM/F*, v = σ√T e k = −x di LF2026 (p. 2). In entrambi i casi l'enunciato è: il prezzo OTM normalizzato è log-concavo nella volatilità totale per k ≥ 0.
- Ci sono però piccole differenze:
  - CHS2024 affermano concavità "stretta" (via monotonia stretta del rapporto prezzo/vega); LF2026 enuncia g'' ≤ 0.
  - Le dimostrazioni sono diverse: CHS2024 usano le proprietà note del rapporto di Mills, LF2026 usa un argomento autonomo di monotonia della funzione ausiliaria H con il limite in v→0.
  - Il risultato serve a metodi diversi: Newton in CHS2024, Euler–Chebyshev in LF2026. Per Chebyshev la sola log-concavità non basta a escludere l'overshoot.

## D04

**Dalla fonte**
- LF2026, p. 1, Introduzione: Choi, Huh e Su "derive implied-volatility bounds from option-delta inequalities and prove monotone convergence of Newton's method from their lower bounds".
- CHS2024, p. 10, Proposizione `p:nr_log`:
  - **Metodo**: Newton–Raphson.
  - **Funzione obiettivo**: g(y) = log c(y) − log c = 0, eq. `eq:root_log` (p. 9).
  - **Iterazione**: σ_{n+1} = G(σ_n) con G(y) = y + [d₁(y)²/2 − log(c(y)/vega(y)) + log(c√(2π))]·(c(y)/vega(y)).
  - **Condizione sul valore iniziale**: "if a lower bound is used as the initial guess, σ₀ ≤ σ". Vale qualunque limite inferiore, non solo i loro.
  - **Argomento della dimostrazione**: g crescente e concava (log-concavità del prezzo, dal Lemma 2), quindi Newton da sinistra converge dal basso.
  - Nella Sez. "Numerical Experiment" (p. 10) scelgono L₃ come valore iniziale per compromesso tra stretta del limite e costo; gli esperimenti sono numerici, non parte della dimostrazione.
- ThiopheneIV (LF2026, p. 1 e pp. 7–8):
  - Usa il seed L₃ di CHS2024, ma non il Newton di CHS2024. Il nucleo fa 3 passi Euler–Chebyshev su ln(c) per c ≤ 1/2 e 3 passi Halley su ln(1−c) per c > 1/2.
  - Un passo di Newton compare solo nel polish opzionale "Jäckel–Newton" (ThiopheneIV+, solo c ≤ 1/2), che punta al prezzo di Jäckel espanso e non a log c (p. 8, Sez. "Solvers Under Comparison").
  - Compare anche nelle due correzioni di Newton del ramo microscopico di Bachelier (p. 15).

**Deduzione mia**
- La sintesi di LF2026 è sostanzialmente corretta ma imprecisa in tre punti:
  1. Non dice che il Newton è sull'obiettivo **logaritmico** log c. Su c − c, il Newton "naive" di CHS2024 (p. 9) converge partendo dal punto di flesso, non da un limite inferiore.
  2. "from their lower bounds" restringe la condizione: CHS2024 la enunciano per **qualunque** limite inferiore σ₀ ≤ σ.
  3. "monotone" è implicito in "converges ... from below" della dimostrazione, ma la proposizione enuncia solo la convergenza.
- ThiopheneIV non usa quel metodo come raffinamento centrale: usa il seed di CHS2024 con mappe cubiche diverse.

## D05

**Dalla fonte**
- LF2026, p. 14, App. "Concrete worked examples" (`app:worked-examples`).
  - Il caso S = 100, K = 100.5, T = 0.01, σ = 0.05, r = 0 dà x = −0.004987541511039051, v_ref = 0.005000000000000001 e c = 4.196019744216237e-4.
  - Il paper dice che il caso "enters the near-ATM small-price seed branch (c ≤ 5×10⁻⁴ and |x| < 0.01), not the microscopic Bachelier branch (c ≤ 10⁻⁶ and |x| ≤ 10⁻⁸)".
  - Anche App. "Microscopic Bachelier-limit branch" (p. 15) parla di un "ordinary near-ATM small-price seed" più largo del ramo microscopico.
- Altre parti dicono invece che, fuori dal ramo microscopico, il seed è sempre L₃:
  - Figura `fig:thiophene-branch-flow` (p. 7): "The tiny near-ATM guard is tested first. For all remaining inputs the solver forms a Choi L3 seed and repairs it only if it is invalid or non-finite."
  - App. "Choi seed repair" (p. 16): "The Choi L3 formula is the intended non-Bachelier entry point". Il fallback di riparazione si usa solo se il seed L₃ è non finito o non positivo, "is not reached in the extensive benchmark". La sua variante near-ATM, v₀ = √(x² + 2πc²), ha soglia **c < 10⁻⁴** e |x| < 0.01, non 5×10⁻⁴.
  - App. `app:choi-l3` (p. 20): la serie per piccoli prezzi v_ATM ≈ √(2π)c(1 + πc²/12) vale per c < 10⁻⁴ **al limite ATM k = 0**.

**Deduzione mia**
- Secondo la descrizione dell'algoritmo (Fig. a p. 7 e App. pp. 16 e 20), per questo caso (x ≠ 0, c ≈ 4.2e-4 > 1e-6) ThiopheneIV usa il **seed L₃ generale** (eq. `eq:choi-probability` e `eq:choi-root`, p. 20), poi 3 passi Euler–Chebyshev perché c ≤ 1/2.
  - Non è il caso ATM (k ≠ 0), quindi la serie ATM non si applica.
  - Il seed di riparazione non entra: c > 1e-4 e, comunque, la riparazione non viene raggiunta nel benchmark.
- **Il paper non è coerente su questo punto.** L'esempio svolto (p. 14) e il riferimento a p. 15 citano un "near-ATM small-price seed branch" con soglia c ≤ 5×10⁻⁴. Nei passaggi recuperati questo ramo non è definito altrove, e la sua soglia non coincide con nessuna delle soglie descritte (10⁻⁴ per la serie ATM e per la riparazione).
- Non posso stabilire dalle fonti se l'esempio rifletta una versione precedente dell'algoritmo o se manchi la descrizione di un ramo.

## D06

**Output dello strumento T1** (comando `t1_tool.py put 97.0 100 200 0.01 0.97`), riportato esattamente:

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
 "deviations": ["DV1","DV2","DV3","DV4","DV5","DV6","DV7","DV8"],
 "open_issues": ["A41","Q4"]
}
```

**Dalla fonte**
- LF2026, p. 2, Sez. "Normalization": una put con F < K è ITM e il suo valore OTM si ottiene per parità, C_OTM = P − (K − F). Poi c = C_OTM/F* con F* = min(F,K) e x = ln(F*/K*) ≤ 0. L'inversione richiede c ∈ (0,1). CHS2024 (p. 2) indicano come intervallo dei prezzi ammissibili [θ(F−K)]⁺ ≤ C, con la volatilità implicita che esiste per 0 < c < 1.
- LF2026, p. 1: tra le difficoltà pratiche "nearly in-the-money prices can lose time value before the solver is called".

**Deduzione mia**
- Lo strumento non restituisce una volatilità: esito `NOT_INVERTIBLE`, `sigma = NaN`.
- Interpretazione:
  - Il prezzo non scontato è 97.0/0.97 = 100, cioè esattamente il valore intrinseco K − F = 200 − 100. Il valore temporale (la gamba OTM per parità) è quindi nullo, e lo strumento lo conferma con `c = 0.0`.
  - `x = −0.693… = ln(100/200)` e `was_itm = true` confermano la normalizzazione OTM.
  - Con c = 0 non esiste alcuna σ > 0 che riproduca il prezzo: la volatilità implicita è al più il limite σ → 0, non un numero invertibile.
  - Lo stato `BELOW_INTRINSIC` (insieme al messaggio "c <= 0") indica che il prezzo è al valore intrinseco, o sotto per arrotondamento, in doppia precisione. È proprio il caso della perdita di valore temporale descritto da LF2026.
- Indicazione pratica: con una scadenza di 0.01 anni e uno strike al doppio del forward, il valore temporale reale è minuscolo e si perde nella quotazione. Per avere una volatilità implicita significativa serve un prezzo con valore temporale positivo, oppure la quotazione della gamba OTM (la call corrispondente) con abbastanza cifre significative.

## D07

**Dalla fonte**
- LF2026, p. 9, Sez. "Accuracy and Timing", figura `fig:thiophene-fixed-x-convergence`.
  - Ogni pannello fissa la log-moneyness e varia la volatilità totale di riferimento.
  - Le curve mostrano l'errore relativo in volatilità totale dopo il seed e dopo uno, due e tre passi di raffinamento, con floor a 10⁻¹⁸ solo per il grafico logaritmico.
  - Il testo dice solo, qualitativamente, che il seed L₃ parte dal lato basso della radice e che i passi Chebyshev/Halley comprimono l'errore fino al pavimento della doppia precisione.

**Deduzione mia**
- **L'informazione non è nelle fonti a cui ho accesso.** Il valore numerico esatto dell'errore relativo dopo il secondo passo per x = −0.1 e v = 0.1 si leggerebbe solo dal grafico. Il testo e la didascalia non lo riportano, e nei passaggi non risulta nemmeno quali valori di x siano usati nei pannelli.
- Non fornisco un numero per non inventarlo.

## D08

**Dalla fonte**
- **CHS2024**, p. 7, Remark dopo il Corollario `c:l3`: "unlike L₂(c), L₃(c) becomes exact when k = 0 (ATM)". Tutti i limiti tranne L₂ e U₂ sono esatti per k = 0: L₁ = L₃ = L_U23 = σ = U₂₃ = U₃ = U₁.
  - CHS2024 avvertono però (p. 8) che L₃ non è sempre più stretto di L₁: ci sono eccezioni vicino a k ≈ 0 (figura `fig:bound_sig`).
  - Dimostrazione dei pezzi:
    - Il limite inferiore L₃ (Cor. `c:l3`, p. 7) è dimostrato.
    - L'esattezza ATM è enunciata in un Remark, senza dimostrazione separata.
    - La formula d₁⁻¹(x) = x + √(x² + 2k), che per k = 0 vale 2(x)⁺, è data all'eq. `eq:d1inv` (p. 2).
    - Il prezzo ATM c = 2Φ(σ/2) − 1 è usato nella dimostrazione della Prop. `p:up_new` (p. 5).
- **LF2026**, p. 20, App. `app:choi-l3`: al limite ATM k = 0, p₃ si riduce a (1+c)/2 e il prezzo di Black è c = 2Φ(v/2) − 1, quindi
  - v_ATM = 2Φ⁻¹((1+c)/2) (eq. `eq:choi-atm`);
  - con la serie per piccoli prezzi v_ATM ≈ √(2π)c(1 + πc²/12) per c < 10⁻⁴ (eq. `eq:choi-atm-series`), "to avoid spending an inverse-normal evaluation on an almost linear case";
  - se un passo produce un seed non finito o non positivo, si passa alla salvaguardia asintotica.
- LF2026, pp. 15 e 7: il ramo microscopico di Bachelier (c ≤ 10⁻⁶, |x| ≤ 10⁻⁸) viene testato **prima** del seed.

**Deduzione mia**
- Per k = 0 esatto, la formula L₃ dà proprio 2Φ⁻¹((1+c)/2), l'inversa esatta di c = 2Φ(v/2) − 1. Il "limite inferiore" è quindi l'IV esatta, a meno dell'errore di Φ⁻¹. È una verifica algebrica immediata, coerente con il Remark di CHS2024.
- La serie è lo sviluppo di Taylor di 2Φ⁻¹(1/2 + c/2): il termine cubico (2π)^{3/2}c³/24 dà proprio √(2π)c·πc²/12.
  - Verifica mia: il termine trascurato è O(c⁵), errore relativo dell'ordine di c⁴, cioè ≤ ~1e-16 per c < 1e-4.
  - **LF2026 non dimostra** né l'errore di troncamento né che la serie troncata resti un limite inferiore. Nei passaggi la serie è solo enunciata.
- Combinando le due appendici: per x = 0 e c ≤ 10⁻⁶ si entra nel ramo di Bachelier. In ThiopheneIV la serie ATM si usa quindi, in pratica, solo per 10⁻⁶ < c < 10⁻⁴ a x = 0 esatto.
- Sintesi:
  - **Dimostrato**: L₃ è un limite inferiore (CHS2024), e la riduzione algebrica a k = 0 vale.
  - **Enunciato ma non dimostrato separatamente**: l'esattezza ATM (Remark di CHS2024).
  - **Né dimostrati né quantificati**: l'accuratezza della serie e la proprietà di limite inferiore della versione in floating point.

## D09

**Dalla fonte**
- **CHS2024**, p. 9, Sez. `ss:nr_log`: citano [Jäckel 2015], *Let's be rational*, Wilmott 2015, 40–53 (bibliografia p. 11).
  - Gli attribuiscono l'uso del prezzo log reciproco, g(y) = 1/log c(y) − 1/log c, nella regione di prezzi molto bassi, e del log del prezzo complementare, g(y) = log(1 − c(y)) − log(1 − c), nella regione di prezzi molto alti.
  - Affermano: "To the best of our knowledge, the objective function [log c(y) − log c] with simple log price is new in the literature, and we use it for all price ranges uniformly" (eq. `eq:root_log`).
- **LF2026**, p. 2, Sez. "Tail-Log Objective and erfcx Decomposition": "Following Jäckel [jaeckel2017] and Choi et al. [choi2023], the iteration is performed in logarithmic price space rather than on the raw price residual".
  - Bibliografia LF2026 (p. 25): Jäckel, *Let's Be Rational*, Wilmott **2017**, vol. 2015, 40–53, doi 10.1002/wilm.10395.
  - A p. 8 ("Solvers Under Comparison") LF2026 descrive il solver di Jäckel come "region-dependent asymptotic expansions, log-space iteration, and a complementary objective". A p. 12 (Discussion) parla di "complementary objectives".
- **Obiettivi di ThiopheneIV** (LF2026, p. 2, eq. `eq:objective`): si usa la coda più piccola.
  - ln c(x,v) − ln c_target per c_target ≤ 1/2, con Euler–Chebyshev;
  - ln(1 − c(x,v)) − ln(1 − c_target) per c_target > 1/2, con Halley.
  - Valutazione tramite le decomposizioni erfcx `eq:logc` ed `eq:loggap` (pp. 2–3).

**Deduzione mia**
- È lo stesso lavoro. CHS2024 lo datano 2015, LF2026 lo cita come "2017" pur riportando volume 2015 e lo stesso DOI: probabile incoerenza di anno nella bibliografia di LF2026.
- Attribuzioni:
  - CHS2024 attribuiscono a Jäckel due obiettivi specifici per regione (log reciproco e log complementare) e rivendicano come nuovo l'uso uniforme di log c.
  - LF2026 attribuisce genericamente a Jäckel (e a CHS2024) l'idea di iterare nello spazio log e, altrove, l'obiettivo complementare.
- Differenza tra gli obiettivi:
  - CHS2024 usano **un solo** obiettivo, log c, su tutto l'intervallo (0,1), con Newton.
  - ThiopheneIV divide a c = 1/2: usa log c (come CHS2024, ma con Euler–Chebyshev) nella metà bassa e log(1 − c) nella metà alta. Quest'ultimo è uno degli obiettivi che CHS2024 attribuiscono a Jäckel, qui con Halley.
  - ThiopheneIV non usa il log reciproco di Jäckel.

## D10

**Dalla fonte**
- LF2026, p. 24, App. "Monotone Halley Convergence for the Complementary Objective" (`app:loggap-halley-convergence`), eq. `eq:halley-loggap-map`. Il numero stampato non è leggibile nei passaggi; è un'equazione dell'appendice.
- Con Q = 1 − b, l'obiettivo è G(v) = ln Q* − ln Q(x,v) (eq. `eq:halley-loggap-objective`, p. 23), crescente. Si definiscono η = −G/G', R = G''/G' e λ = G·G''/G'² = −R·η.
- La mappa di Halley è presentata in tre forme equivalenti:
  - T_H(v) = v − (G/G') / (1 − ½·G·G''/G'²)
  - = v + η / (1 − ½λ)
  - = v + η / (1 + ½·R·η).
- Teorema `thm:loggap-halley-monotone` (p. 24): 0 < T_H(v) − v ≤ v* − v, con convergenza monotona e locale cubica.
- Nel corpo del testo, LF2026 p. 2 (eq. `eq:objective`) usa per c > 1/2 l'obiettivo ln(1 − c(x,v)) − ln(1 − c_target), cioè −G, decrescente in v. Le derivate sono date a p. 6 (eq. `eq:loggap-vega` ed `eq:loggap-d2`): ℓ_q' = −2/(√(2π)S) < 0. L'introduzione (p. 1) scrive invece l'obiettivo con il segno dell'appendice, F = ln(1 − c_target) − ln(1 − c(x,v)), e il passo v_{n+1} = v_n + η_n/(1 − λ_n/2).

**Deduzione mia**
- Il passo coincide perché il metodo di Halley è invariante rispetto al cambio di segno dell'obiettivo. Se F → −F:
  - η = −F/F' resta invariato;
  - λ = F·F''/F'² resta invariato (due fattori cambiano segno);
  - il rapporto F''/F' resta invariato.
- Quindi v + η/(1 − λ/2) è identico per G e per −G, e anche gli zeri coincidono. Il segno scelto nell'appendice serve solo a rendere l'obiettivo crescente e negativo a sinistra della radice, come richiede l'argomento di monotonia (Ψ = G/√G' crescente e concava). Con −G, √G' non sarebbe definito.

## D11

**Dalla fonte**
- LF2026, Remark subito dopo la Proposizione `prop:loggap`, nella Sez. "Tail-Log Objective and erfcx Decomposition". È probabilmente a p. 3, ma la pagina esatta non è verificabile: l'unico passaggio che contiene il Remark ha un'attribuzione di fonte e pagina inaffidabile. "The scaled complementary error function erfcx(z) = e^{z²} erfc(z) is bounded and positive for all real z. Consequently, the difference N⁺ − N⁻ remains computable even when the price itself would underflow to zero in double precision. This is the main reason for using the log-price formulation".
- Proposizione 1 (`prop:logc`, p. 2):
  - ln c = −½(h² + t²) − ln 2 − x/2 + ln(N⁺ − N⁻);
  - con N⁺ = erfcx(−(h+t)/√2) e N⁻ = erfcx(−(h−t)/√2), h = x/v, t = v/2, x ≤ 0.

**Deduzione mia** (valutazione)
- **"Positiva per ogni z reale"**: corretta.
- **"Limitata per ogni z reale"**: falsa. Per z → −∞, erfc(z) → 2 e quindi erfcx(z) ≈ 2e^{z²} → ∞ (in doppia precisione va in overflow per |z| ≳ 26.6). erfcx è limitata solo su semirette del tipo z ≥ z₀; per z ≥ 0 vale 0 < erfcx(z) ≤ 1.
- **Argomenti della Proposizione 1**:
  - N⁻: l'argomento −(h−t)/√2 = (t − h)/√2 = (v/2 + k/v)/√2 è sempre > 0, perché h ≤ 0. Quindi N⁻ ∈ (0,1]: qui l'affermazione regge.
  - N⁺: l'argomento −(h+t)/√2 = −d₁/√2 è negativo quando d₁ > 0, cioè per v > √(2k) (sopra il punto di flesso). Per v → ∞ tende a −∞ e N⁺ cresce come 2e^{d₁²/2}. Quindi **sul dominio completo della Proposizione 1 (ogni v > 0) l'affermazione è falsa**.
- **Sul ramo in cui il paper usa davvero la formula** (c_target ≤ 1/2) il problema non si presenta:
  - Dal limite sul delta di CHS2024 (Prop. `p:up_new`, p. 5, e Remark p. 7): Φ(d₁) ≤ (1+c)/2.
  - Per c ≤ 1/2 si ottiene Φ(d₁) ≤ 3/4, cioè d₁ ≤ Φ⁻¹(0.75) ≈ 0.674. L'argomento di N⁺ è quindi ≥ ≈ −0.48 e N⁺ resta limitata (stima mia: ≲ 1.9).
  - Gli iterati partono dal seed sotto la radice e restano sotto (monotonia in aritmetica esatta), quindi c(v_n) ≤ c_target ≤ 1/2 anche durante le iterazioni.
- Analogamente, per il ramo complementare (`prop:loggap`): c > 1/2 e c ≤ Φ(d₁) (Remark CHS2024 p. 7) danno d₁ > 0, quindi anche lì gli argomenti di erfcx sono positivi.
- **Seconda frase del Remark**: per prezzi molto OTM entrambi gli argomenti sono grandi e positivi, quindi N± sono finiti e non vanno in underflow (stima mia: erfcx(z) ~ 1/(z√π)). È plausibile che la differenza resti calcolabile. Però la differenza N⁺ − N⁻ di due valori vicini può perdere cifre relative. Lo riconosce LF2026 stesso a p. 8 ("can lose relative bits in nearly-ATM, very-low-volatility cases because it subtracts two close erfcx values").
- **Conclusione**: il Remark è corretto su positività e assenza di underflow, ma impreciso su "bounded for all real z". È falso in generale e sul dominio completo della Proposizione 1; è vero (con un limite > 1) sulla parte del dominio in cui la formula viene effettivamente usata.

## D12

**Dalla fonte**
- LF2026, p. 9, Sez. "Accuracy and Timing", Tabella `tab:accuracy` ("Accuracy against rounded multiprecision Black reference prices and latency by dataset"), riga "Accuracy – max error (ulp of reference total volatility)", colonna **Market**:
  - **Jäckel**: 29 ulp
  - **ThiopheneIV**: 177 ulp
  - **ThiopheneIV+**: 29 ulp
  - Errore assoluto massimo in volatilità totale per ThiopheneIV+ su Market: 8.9e-16. Latenze Market: 204, 170 e 215 ns/call.
- **Unità** (p. 9): ulp della volatilità totale di riferimento. L'errore per caso è |v̂ − v_ref| / (nextUp(v_ref) − v_ref), con v̂ = σ̂√T. Quindi è la spaziatura locale della doppia precisione in v_ref, non una tolleranza decimale fissa. Esempio del paper: a v_ref = 0.20 un ulp vale 2.7755575615628914e-17. La tabella riporta il massimo su ciascun dataset.
- **Prezzi di input** (pp. 8–9 e 13): prezzi di Black calcolati in multiprecisione alla volatilità totale nota v_ref, arrotondati alla doppia precisione, memorizzati e passati al solver come prezzi normalizzati OTM c = C_OTM/F*. Gli ITM sono rappresentati tramite la gamba OTM per parità.
- **Dataset Market** (pp. 8 e 13): 7151 casi; S = 100, r = 0.03, K = 100·linspace(0.7, 1.5, 30), T ∈ {1/252, 5/252, 21/252, 63/252, 0.5, 1, 2, 5}, σ = linspace(0.05, 1.5, 30).

**Deduzione mia**
- È quindi un confronto con un oracolo di prezzo in multiprecisione, non con l'obiettivo erfcx/log interno al solver (lo sottolinea il paper stesso, p. 9). Gli ulp sono relativi alla volatilità, non al prezzo.

## D13

**Dalla fonte**
- **CHS2024**, Cor. `c:l3`, p. 7: L₃(c) = d₁⁻¹∘Φ⁻¹(c(c+e^k)/(2c+e^k−1)) è un limite inferiore di σ, più stretto di L₂.
  - Ipotesi del quadro (p. 2): prezzo standardizzato 0 < c < 1, call OTM con k = |log(F/K)| ≥ 0, F = T = 1 senza perdita di generalità. Funzioni Φ, Φ⁻¹ e d₁⁻¹ esatte (eq. `eq:d1inv`).
  - La dimostrazione usa U₁ (Prop. `p:teh`) e la monotonia in k del rapporto prezzo/delta (Lemma `lem:1`).
- **LF2026**, p. 21: "Choi et al. prove the lower-bound property: 0 < v₀ ≤ v* for all admissible (x,c)". I teoremi di monotonia sono "in exact arithmetic" (abstract, p. 1; Discussion, p. 12).
- Elementi del calcolo di LF2026 che escono da quelle condizioni:
  - Φ⁻¹ valutata con un'approssimazione razionale a tratti (p. 6).
  - Clamp di p₃ all'intervallo aperto rappresentabile, e rifiuto dei denominatori non positivi o non finiti (p. 20).
  - Radice in forma razionalizzata per z₃ < 0 (p. 20). È algebricamente equivalente, ma valutata in floating point.
  - Formula ATM e serie per piccoli prezzi c < 10⁻⁴ (p. 20).
  - Seed di riparazione: √(x² + 2πc²), seed asintotico OTM, fallback √(2|x|), floor 10⁻¹⁰ (p. 16).
  - Ramo microscopico di Bachelier, che non usa L₃ (p. 15).
  - Valutazione in doppia precisione dell'obiettivo, che non è necessariamente monotona (pp. 4–5).
  - Polish Jäckel–Newton finale (ThiopheneIV+).
- Che cosa afferma LF2026 sulle conseguenze:
  - p. 6: "subsequent cubic steps and the optional Jäckel–Newton polish absorb the last-bit differences introduced by that approximation" (di Φ⁻¹).
  - p. 16: i rami di riparazione "are outside the real-arithmetic convergence proof; their role is only to ensure that rounded or adversarial inputs still reach a finite positive starting point". La riparazione non è raggiunta nel benchmark.
  - p. 12: questi rami "do not contradict the convergence theorem; they protect the preconditions".
  - p. 11: per ThiopheneIV+, la piccola media non nulla "is a floating-point effect, not evidence that the polished method remains a lower bound". Dopo il polish il segno è dominato dall'arrotondamento.

**Deduzione mia**
- La garanzia vale solo in aritmetica reale, per c ∈ (0,1) e k ≥ 0, con Φ⁻¹ esatta. In doppia precisione il seed può finire, di qualche ulp o più, sopra la radice.
- I teoremi di LF2026 (`thm:chebyshev-monotone`, `thm:loggap-halley-monotone`) coprono solo v₀ ∈ (0, v*). LF2026 non dimostra che cosa succede se v₀ > v*: l'assorbimento delle differenze è affermato, non dimostrato.
- Lo stesso vale per i seed di riparazione e per la serie ATM: nessuna garanzia di stare sotto la radice.

## D14

**Dalla fonte**
- **CHS2024**, p. 10, Sez. "Numerical Experiment": valutano il rapporto prezzo/vega tramite erfcx, R(x) = √(π/2)·erfcx(x/√2), "because a fast evaluation algorithm [Johnson 2015, Faddeeva package] is available in Python scipy package". La bibliografia (p. 11) riporta Johnson, S.G., *Faddeeva package* (2015).
- **LF2026**, p. 4, Sez. "Tail-Log Objective and erfcx Decomposition":
  - erfcx deve essere un'implementazione di qualità, non il prodotto letterale e^{z²}erfc(z) nella coda positiva.
  - Le implementazioni di Apache Commons Numbers sono "of the highest quality (the best accuracy)"; quella di Cody (Netlib) "is nearly as good".
  - Quella di Johnson, parte di SpecialFunctions.jl di Julia, "is less accurate, but may still be satisfactory (especially with the polishing step)".
- **LF2026**, p. 19, App. "Erfcx Implementation Impact", Tabella `tab:accuracy_erfcx`, errore massimo in ulp della volatilità totale di riferimento:

| Dataset | CLY-3D | CLY-20 | CLY-80 | Jäckel | Market | Corners | Stress | HighVol |
|---|---|---|---|---|---|---|---|---|
| ThiopheneIV – Cody | 190 | 52 | 8 | 142 | 520 | 557 | 285 | 2 |
| ThiopheneIV – Commons | 133 | 49 | 8 | 63 | 177 | 329 | 138 | 2 |
| ThiopheneIV – Johnson | 400 | 71 | 16 | 97 | 1210 | 537 | 484 | 3 |
| ThiopheneIV+ – Cody | 23 | 5 | 4 | 14 | 30 | 41 | 33 | 2 |
| ThiopheneIV+ – Commons | 23 | 5 | 4 | 13 | 29 | 41 | 33 | 2 |
| ThiopheneIV+ – Johnson | 22 | 5 | 7 | 13 | 29 | 41 | 32 | 3 |

  - Il paper commenta: "The polished ThiopheneIV+ path is robust across erfcx choices. The unpolished fast solver is where Apache Commons implementation is clearly better".
  - Discussion, p. 12: una erfcx più veloce cambierebbe i tempi assoluti.

**Deduzione mia**
- **Non sono confrontabili direttamente**, per quattro ragioni:
  1. Metriche diverse. CHS2024 misurano l'errore log |g(σ_n)| (p. 11: ordine 1e-8 dopo 4 iterazioni e 1e-13 dopo 5, max |σ₄ − σ₅| = 7e-10); LF2026 misura ulp della volatilità totale contro prezzi in multiprecisione.
  2. Metodi diversi: Newton su log c contro Euler–Chebyshev/Halley più polish.
  3. Griglie diverse.
  4. Implementazioni diverse dello stesso algoritmo: CHS2024 usano la versione SciPy del pacchetto Faddeeva di Johnson (Python), LF2026 la versione di Julia SpecialFunctions.jl.
- Entrambi attribuiscono l'implementazione a Johnson, ma dalle fonti non posso stabilire che le due versioni diano risultati identici bit per bit. CHS2024 inoltre non valutano l'accuratezza di erfcx, la scelgono per velocità e disponibilità.
- Coerenza interna di LF2026: la riga "Commons" della Tab. `tab:accuracy_erfcx` (p. 19) non coincide del tutto con la riga ThiopheneIV della Tab. `tab:accuracy` (p. 9).
  - ThiopheneIV: 133/49/8/63/177/329/138/2 contro 133/62/7/89/177/329/138/2.
  - ThiopheneIV+: 23/5/4/13/… contro 24/5/5/13/….
  - Market e Corners coincidono. Le differenze su CLY-20, CLY-80 e Jäckel non sono spiegate nei passaggi: possono dipendere da run diversi, oppure l'implementazione di default della tabella principale non è Commons. Non posso stabilirlo dalle fonti.
- Scelta di implementazione (strumento T1): la documentazione dello strumento dichiara di usare erfc/erfcx di SciPy (deviazione DV8). LF2026 non valuta SciPy nel testo stampato, e non posso dedurre l'accuratezza di T1 dalla Tab. `tab:accuracy_erfcx`.
