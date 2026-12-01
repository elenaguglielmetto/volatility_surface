# Risposte — valutazione architetture (dataset v2.1)

Convenzioni: "LF2026" = Le Floc'h, arXiv:2605.22427v3; "CHS2024" = Choi, Huh, Su, arXiv:2302.08758v2. "p." = pagina del PDF. I numeri di equazione, teorema, tabella e appendice sono quelli stampati nel PDF.

---

## D01

**Dalla fonte**
- LF2026, p. 4, §2.2 (testo che commenta la Figura 2): anche quando le tre formule (CDF da manuale, erfcx/log normalizzata in beta, Jäckel espansa) sono accurate in termini assoluti, la sequenza di prezzi in doppia precisione "need not be monotone" quando la volatilità totale avanza di un ulp alla volta. Il paper dice che questo vale per tutte e tre le valutazioni e che una precisione maggiore riduce la cancellazione ma non trasforma una valutazione arrotondata in doppia precisione nella funzione reale monotona.
- LF2026, p. 5, Figura 2 (diagnostica del passo di prezzo a un ulp, F*/K* = 0.955, v = 0.05): i punti negativi indicano passi locali verso il basso, "despite the monotonicity of the real-valued Black price".
- LF2026, p. 5, §2.2 (paragrafo dopo la Tabella 2): il miglioramento non va scambiato per una garanzia di monotonia stretta in virgola mobile. Il prezzo di Black reale è monotono nella volatilità totale, ma una valutazione in doppia precisione non è necessariamente monotona. L'espansione serve a ridurre la cancellazione, ma la Figura 2 mostra che non va letta come garanzia di monotonia in virgola mobile. Il paper dice che questa distinzione "is highlighted in [4]".
- LF2026, p. 26, bibliografia [4]: Le Floc'h, F., *Monotonicity of the Black–Scholes Option Prices in Practice*, post online su chasethedevil.github.io (consultato il 19 maggio 2026).

**Risposta**: no. Secondo LF2026 una valutazione in doppia precisione non è garantita monotona. Formule con meno cancellazione (erfcx/log, Jäckel espansa) riducono l'errore ma non rendono la valutazione monotona. L'osservazione è ripresa da un post sul blog dello stesso autore ([4]), non da un lavoro di terzi pubblicato su rivista.

**Deduzione mia**: la monotonia vale per la funzione reale (CHS2024, p. 2, §2.1: il prezzo standardizzato è una biiezione monotona crescente). Il problema riguarda solo l'arrotondamento. Per questo le dimostrazioni di convergenza di LF2026, svolte "in exact arithmetic", non si trasferiscono automaticamente al calcolo in doppia precisione.

---

## D02

**Dalla fonte**
- CHS2024, p. 1, §1: nella catena riassuntiva dei limiti, U1 è attribuito a "[11, Prop. 4.3]". [11] è Tehranchi, M.R., 2016, *Uniform bounds for Black–Scholes implied volatility*, SIAM J. Financ. Math. 7, 893–916 (p. 12, bibliografia).
- CHS2024, pp. 3–4, §2.2, **Proposizione 1 (Tehranchi [11, Prop. 4.3])**. Le formule non hanno numero di equazione: L1(c) ≤ σ ≤ U1(c) con
  - L1(c) = −2 Φ⁻¹((1−c)/2) = 2 Φ⁻¹((1+c)/2);
  - U1(c) = −2 Φ⁻¹((1−c)/(1+eᵏ)) = 2 Φ⁻¹((c+eᵏ)/(1+eᵏ)).
  Qui c è il prezzo standardizzato OTM, k = |log(F/K)| ≥ 0 e σ = Σ√T (p. 2, §2.1).
- Argomento per **L1** (p. 3, dimostrazione): un'opzione at-the-money (k = 0) vale più di una out-of-the-money: c = C_BS(σ) ≤ C_BS(σ; k=0) = 1 − 2Φ(−σ/2). Invertendo si ottiene L1.
- Argomento per **U1** (pp. 3–4, dimostrazione): si immagina che il detentore eserciti "incorrectly" quando S_T ≥ K* con K* ≠ K. Il payoff (S_T − K)·1{S_T ≥ K*} ≤ (S_T − K)⁺, con uguaglianza solo se K* = K. Con K* = F: E[(S_T − K)·1{S_T ≥ F}] = 1 − (1+eᵏ)Φ(−σ/2) ≤ c. Invertendo si ottiene U1.

**Deduzione mia**: il limite inferiore viene dalla monotonia del prezzo nella moneyness (l'ATM domina l'OTM). Il limite superiore viene dalla sub-ottimalità di una regola di esercizio sbagliata (soglia al forward invece che allo strike). CHS2024 (p. 7, Remark 5.2) osserva che L1 = U1 = σ quando k = 0. Il lavoro originale di Tehranchi non è tra le fonti, quindi non posso verificare come ve li enuncia: riporto solo ciò che ne dice CHS2024.

---

## D03

**Dalla fonte — CHS2024**
- p. 9, §3.2, **Lemma 2**: il rapporto prezzo/vega C_V(σ) = C_BS/V_BS = R(−d1) − R(−d2), con R il rapporto di Mills, è monotono crescente in σ > 0. Dimostrazione: si calcola C_V′ e se ne mostra la positività usando che R è decrescente e convessa e che d2 < 0.
- p. 9, **Proposizione 6** (enunciato), e p. 10 (dimostrazione): per l'obiettivo g(y) = log C_BS(y) − log c (eq. (4), p. 9), si ha g′ = 1/C_V. Dal Lemma 2, "g(y) is strictly increasing and concave (i.e., C_BS(σ) is log-concave)". Quindi l'iterazione di Newton–Raphson sul log-prezzo, partendo da un limite inferiore σ0 ≤ σ, converge a σ dal basso.
- **Metodo**: Newton–Raphson sul log-prezzo. **Proprietà**: convergenza (monotona) dal basso partendo da un limite inferiore.

**Dalla fonte — LF2026**
- p. 21, Appendice F, **Lemma A1**: il prezzo di Black normalizzato b(x, v) è log-concavo in v, cioè g″(v) ≤ 0 per ogni x ≤ 0 e v > 0. Dimostrazione (eq. (A10) e seguenti): sia a(v) = f′/f = k²/v³ − v/4, con f la vega. Si definisce H(v) = f − a·b e si ha H′ = β·b > 0 con β = 3k²/v⁴ + 1/4. Il limite per v↓0 è non negativo: 0 se k > 0, tramite l'espansione di Mills; φ(0) se k = 0. Quindi H ≥ 0, cioè y = g′ ≥ a, cioè q = g″/g′ = a − y ≤ 0.
- Uso: pp. 21–23, **Teorema A1** (eq. (A9)): per la mappa di **Euler–Chebyshev** T(v) = v + η(1 − ½qη) sul ramo ln(c). Il Lemma A1 dà la disuguaglianza sinistra 0 < T(v) − v, cioè passo positivo e iterazione crescente (p. 21–23, "From Lemma A1, q ≤ 0 and η > 0"). La disuguaglianza destra T(v) − v ≤ v* − v (assenza di overshoot) richiede inoltre il **Lemma A2** (disuguaglianza di curvatura (A13), pp. 21–22) e la (A24) (p. 23).
- p. 23, Appendice G: il ramo complementare ln(1−c) usa invece un argomento diverso (Schwarziano negativo), non la log-concavità.

**Equivalenza**
- *Deduzione mia*: gli enunciati sono matematicamente la stessa proprietà. Il prezzo standardizzato OTM di CHS2024, in funzione di σ = Σ√T con k ≥ 0, coincide con b(x, v) di LF2026 con x = −k ≤ 0 e v = σ√T (confronta CHS2024 p. 2, §2.1, con LF2026 p. 2, eq. (3)). Inoltre "C_V crescente" ⇔ "g′ = 1/C_V decrescente" ⇔ "g concava". Ci sono però differenze:
  1. CHS2024 afferma una concavità stretta ("strictly"), mentre LF2026 enuncia g″ ≤ 0.
  2. Le dimostrazioni sono diverse: CHS2024 usa le proprietà del rapporto di Mills (Lemma 2); LF2026 usa la funzione ausiliaria H e un argomento di limite per v↓0.
  3. Lo scopo è diverso: in CHS2024 la log-concavità (con la crescenza) basta da sola per Newton. In LF2026 basta solo per il segno del passo di Euler–Chebyshev; per il limite superiore serve il Lemma A2.
- *Deduzione mia*: la dimostrazione di CHS2024 è molto sintetica. Il passo "g concava e crescente ⇒ Newton da sotto converge" è dato come immediato, senza dettagli.

---

## D04

**Dalla fonte**
- LF2026, p. 1, §1: Choi, Huh e Su "derive implied-volatility bounds from option-delta inequalities and prove monotone convergence of Newton's method from their lower bounds".
- CHS2024, p. 9, eq. (4) e **Proposizione 6**; p. 10, dimostrazione:
  - metodo: Newton–Raphson;
  - funzione obiettivo: log-prezzo g(y) = log C_BS(y) − log c;
  - iterazione: σ_{n+1} = G(σ_n), con G(y) = y + [d1(y)²/2 − log C_V(y) + log(c√(2π))]·C_V(y);
  - condizione: σ0 ≤ σ, cioè un qualsiasi limite inferiore, non necessariamente L3;
  - dimostrazione: Lemma 2 (C_V crescente) ⇒ g strettamente crescente e concava ⇒ Newton da un limite inferiore converge a σ "from below".
- CHS2024, p. 2, §1, e p. 10, §3.3: L3 è scelto come seed negli esperimenti per compromesso tra precisione e costo. CHS2024, p. 9, §3.1: il Newton "naive" sul prezzo converge partendo dal punto di flesso σ0 = √(2k), risultato attribuito a [7] (Manaster–Koehler), non a un limite inferiore.
- LF2026, p. 6, §3.3, eq. (15), e p. 7, eq. (16); p. 8, §4.3: ThiopheneIV usa Euler–Chebyshev sul ramo ln(c) per c ≤ 1/2 e Halley su ln(1−c) per c > 1/2. Newton compare solo nel polish opzionale di ThiopheneIV+ (p. 7, §3.4; Appendice C, p. 19: correzione Jäckel–Newton sul residuo di prezzo β) e nelle due correzioni di Newton del ramo di Bachelier microscopico (p. 15, Appendice B.1).

**Valutazione della sintesi (deduzione mia)**: la sintesi è sostanzialmente corretta ma imprecisa.
1. Non dice che si tratta di Newton sul **log-prezzo**. "Newton's method" senza qualificazione può far pensare al Newton sul prezzo, la cui convergenza in CHS2024 è garantita invece dal flesso.
2. "From their lower bounds" restringe il risultato. CHS2024 lo enuncia per qualsiasi σ0 ≤ σ, non solo per i propri limiti.
3. La monotonia ("from below") è effettivamente affermata da CHS2024.

**ThiopheneIV usa quel metodo?** No. Il nucleo di ThiopheneIV (non polished) non usa Newton sul log-prezzo. Riprende da CHS2024 solo il seed L3 e l'idea dell'obiettivo logaritmico, e lo raffina con Euler–Chebyshev o Halley, dimostrati a parte nelle Appendici F e G. Nemmeno ThiopheneIV+ usa il metodo di CHS2024: il suo Newton finale lavora sul residuo di prezzo β contro il prezzo Jäckel espanso, non sul log-prezzo.

---

## D05

**Dalla fonte**
- LF2026, p. 14, Appendice A.3: per S = 100, K = 100.5, T = 0.01, σ = 0.05, r = 0 si ottengono x = −0.004987541511039051, v_ref = 0.005000000000000001, c = 4.196019744216237×10⁻⁴. Il caso "enters the near-ATM small-price seed branch (c ≤ 5×10⁻⁴ and |x| < 0.01), not the microscopic Bachelier branch (c ≤ 10⁻⁶ and |x| ≤ 10⁻⁸)".
- LF2026, p. 15, Appendice B.1: il ramo microscopico è "deliberately narrower than the ordinary near-ATM small-price seed".
- LF2026, in contrasto:
  - p. 1, §1: il seed L3 è un "global non-Bachelier seed".
  - p. 7, Figura 3 (didascalia): prima si testa solo la guardia "tiny near-ATM"; poi, "for all remaining inputs the solver forms a Choi L3 seed and repairs it only if it is invalid or non-finite".
  - p. 20, Appendice E, eq. (A2)–(A4): L3 generale per k > 0. Le formule speciali sono solo per k = 0: (A5) e la serie (A6) per c < 10⁻⁴.
  - p. 16, Appendice B.2: la riparazione near-ATM v0 = √(x² + 2πc²) vale per c < 10⁻⁴ e |x| < 0.01. Si usa solo se il seed L3 è non finito o non positivo, e "it is not reached in the extensive benchmark".

**Risposta**: secondo l'App. A.3, il caso usa un "near-ATM small-price seed branch" con soglia c ≤ 5×10⁻⁴, |x| < 0.01. Il paper non fornisce in nessun punto la formula di questo ramo con questa soglia.

**Coerenza (deduzione mia)**: le parti del paper non sono coerenti.
- Corpo del testo, Figura 3 e App. E: per k = 0.00499 > 0 il seed dovrebbe essere L3 generale ((A2), (A4)).
- App. A.3 (e implicitamente App. B.1): esiste un ramo seed near-ATM dedicato con soglia 5×10⁻⁴, che non è documentato altrove.
- L'unica regola near-ATM documentata (riparazione, App. B.2) ha soglia c < 10⁻⁴. Non si applicherebbe a c ≈ 4.2×10⁻⁴, e comunque scatta solo se L3 fallisce.
- Anche la serie ATM (A6) ha soglia c < 10⁻⁴ e vale solo per k = 0.

La lettura più supportata dalla descrizione principale dell'algoritmo è il seed L3 generale. L'App. A.3 sembra descrivere un ramo di una versione diversa del codice.

---

## D06

**Output dello strumento T1** (chiamata: `put 97.0 100 200 0.01 0.97`), riportato esattamente:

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

**Interpretazione**
- *Dalla fonte*:
  - CHS2024, p. 2, §2.1: il prezzo standardizzato c = (C − [θ(F−K)]⁺)/min(K,F) è in biiezione con σ ∈ (0, ∞) solo per c ∈ (0, 1). La volatilità implicita esiste "for a given price, 0 < c < 1".
  - LF2026, p. 2, §2.1: un'opzione ITM viene ricondotta al suo valore OTM via parità, C_OTM = P − (K − F) per una put con F < K, e c = C_OTM/F*.
  - Documentazione T1: `NOT_INVERTIBLE` significa c ≤ 0 o c ≥ 1.
- *Deduzione mia*: la put è ITM (K = 200 > F = 100). Il prezzo non scontato è 97.0/0.97 = 100, cioè esattamente il valore intrinseco K − F = 100. Il valore temporale (la parte OTM) è quindi zero e c = 0, come mostra lo strumento. Con c = 0 non esiste alcuna σ > 0 che lo riproduca: corrisponderebbe solo al limite σ → 0, escluso dal dominio. Il risultato corretto è quindi "non invertibile", non un numero.
- Lo status `BELOW_INTRINSIC` è un'etichetta un po' impropria: il prezzo è uguale all'intrinseco, non inferiore. Il messaggio ("c <= 0") è comunque coerente.
- Lo strumento non dichiara alcuna volatilità e non va interpretato come volatilità zero. In pratica la quotazione ha perso tutto il valore temporale (o è arrotondata all'intrinseco), quindi non contiene informazione sulla volatilità.

---

## D07

**Dalla fonte**
- LF2026, p. 11, §5.1, Figura 5 ("Fixed-x convergence slices"): ogni pannello fissa la log-moneyness e fa variare la volatilità totale di riferimento. Le curve mostrano l'errore relativo in volatilità totale dopo il seed e dopo uno, due e tre passi; i valori sono troncati inferiormente a 10⁻¹⁸ solo per la scala logaritmica.
- LF2026, p. 10, §5.1: le curve scendono fino al livello della doppia precisione sulla griglia diagnostica.

**Risposta**: l'informazione **non è nelle fonti** in forma numerica. Il testo, la didascalia e la sorgente LaTeX non riportano valori puntuali della figura, né elencano quali log-moneyness hanno i pannelli; non posso nemmeno confermare che esista un pannello x = −0.1. Un "errore relativo esatto" dopo il secondo passo per x = −0.1 e v = 0.1 non si può ricavare dalla fonte, e non lo invento.

**Deduzione mia**: al massimo si potrebbe leggere un ordine di grandezza dal grafico, ma non sarebbe un valore esatto e non ho potuto verificarlo.

---

## D08

**Dalla fonte — CHS2024**
- p. 7, **Remark 5.2**: "unlike L2(c), L3(c) becomes exact when k = 0 (ATM)". Inoltre L1 = L3 = L_U23 = σ = U23 = U3 = U1 per k = 0.
- p. 7, Corollario 5.2 (definizione e dimostrazione): L3(c) = d1⁻¹∘Φ⁻¹(c(c+eᵏ)/(2c+eᵏ−1)), con d1⁻¹(x) = x + √(x²+2k), che vale 2(x)⁺ per k = 0 (eq. (1), p. 2).

**Dalla fonte — LF2026**
- p. 20, Appendice E:
  - per k = 0 la (A2) si riduce a p3 = (1+c)/2 e c = 2Φ(v/2) − 1, quindi si usa **(A5)** v_ATM = 2Φ⁻¹((1+c)/2);
  - per c < 10⁻⁴ si usa la serie **(A6)** v_ATM ≈ √(2π)·c·(1 + πc²/12), "to avoid spending an inverse-normal evaluation on an almost linear case";
  - se il seed risulta non finito o non positivo, si ricade sulla protezione asintotica.
- p. 15, Appendice B.1, e p. 7, Figura 3: per c ≤ 10⁻⁶ e |x| ≤ 10⁻⁸ (incluso quindi x = 0) si entra **prima** nel ramo di Bachelier microscopico. Lì si usa il seed razionale di Bachelier di Le Floc'h [12] (p. 26, *Fast and Accurate Analytic Basis Point Volatility*) più due correzioni di Newton sull'espansione (p. 15). Il sottoramo deep-tail richiede m > 0 e quindi non si applica a x = 0.

**Cosa è dimostrato e cosa no**
- *Esattezza di L3 per k = 0*: in CHS2024 è affermata nel Remark 5.2 senza dimostrazione separata. *Deduzione mia*: segue direttamente sostituendo k = 0 nel Cor. 5.2: p3 = (1+c)/2 e d1⁻¹(z) = 2z danno 2Φ⁻¹((1+c)/2), che inverte esattamente c = 2Φ(σ/2) − 1 (formula di C_BS(σ; k=0) nella dim. della Prop. 1, p. 3). È quindi una verifica algebrica immediata.
- *(A5)*: LF2026 la ricava con la stessa riduzione (p. 20). È esatta in aritmetica reale.
- *Serie (A6)*: LF2026 non dà né una dimostrazione né una stima dell'errore. *Deduzione mia*: è lo sviluppo di Taylor di 2Φ⁻¹((1+c)/2) troncato al termine in c³ (lo sviluppo che ho fatto io coincide con (A6)). Il resto è di ordine c⁵, positivo, quindi la serie troncata sta sotto il valore esatto e resta un limite inferiore in aritmetica reale. Per c < 10⁻⁴ l'errore relativo è dell'ordine di c⁴ < 10⁻¹⁶. Il paper non lo afferma.
- *Ramo di Bachelier per c ≤ 10⁻⁶*: è fuori dalle dimostrazioni. LF2026, p. 16, App. B.2, dice esplicitamente che i rami di riparazione sono "outside the real-arithmetic convergence proof". Per il ramo di Bachelier il paper fornisce esempi numerici (pp. 15–16), non dimostrazioni.
- *Convergenza dei passi da questo seed*: il Teorema A1 (p. 21) e il Lemma A1 (che tratta esplicitamente il caso k = 0, p. 21) coprono anche x = 0, in aritmetica reale.

---

## D09

**Dalla fonte**
- Il lavoro è P. Jäckel, *Let's Be Rational*, Wilmott, pp. 40–53, doi 10.1002/wilm.10395. Citazioni bibliografiche: CHS2024 p. 12, rif. [5], anno 2015; LF2026 p. 26, rif. [3], "Wilmott 2017, 2015, 40–53", con lo stesso DOI.
- **CHS2024**, p. 9, §3.2: Jäckel [5] ha usato la reciproca del log-prezzo, g(y) = 1/log C_BS(y) − 1/log c, e il log-prezzo complementare, g(y) = log(1 − C_BS(y)) − log(1 − c), rispettivamente per regioni di prezzo molto basso e molto alto. CHS2024 dichiara che, a loro conoscenza, l'obiettivo log semplice dell'eq. (4) g(y) = log C_BS(y) − log c è nuovo, e lo usano "for all price ranges uniformly". (p. 7, §3: [5] è anche indicato tra gli algoritmi più efficienti.)
- **LF2026**:
  - p. 2, §2.2: "Following Jäckel [3] and Choi et al. [5], the iteration is performed in logarithmic price space rather than on the raw price residual."
  - p. 1, §1: Let's Be Rational combina prezzi normalizzati, asintotiche per regioni, obiettivi complementari e iterazioni scelte con cura.
  - p. 8, §4.3: "log-space iteration, and a complementary objective".
- Obiettivi di ThiopheneIV (LF2026, p. 2, eq. (4)): ln c(x,v) − ln c_target per c_target ≤ 1/2, e ln(1 − c(x,v)) − ln(1 − c_target) per c_target > 1/2. Nell'Introduzione (p. 1) e nell'App. G (p. 23, eq. (A26)) il ramo superiore è scritto con il segno opposto, G = ln Q* − ln Q(v), cioè in forma crescente.

**Differenza (deduzione mia)**
- CHS2024 propone **un solo** obiettivo, ln c, su tutto (0, 1), con Newton.
- ThiopheneIV divide a c = 1/2: ln c sotto, ln(1 − c) sopra. Il ramo superiore è proprio il log-prezzo complementare che CHS2024 attribuisce a Jäckel. ThiopheneIV non usa invece la reciproca del log-prezzo di Jäckel.
- ThiopheneIV usa metodi del terzo ordine (Euler–Chebyshev, eq. (15); Halley, eq. (16); pp. 6–7), non Newton.
- LF2026 (p. 23, Remark A1) nota che la dimostrazione su ln c copre anche c ≈ 1. Il ramo ln(1−c) è una scelta di condizionamento numerico, non una necessità per la convergenza.

---

## D10

**Dalla fonte** — LF2026, p. 23, Appendice G.
- Obiettivo complementare: Q(x,v) = 1 − b(x,v) (A25) e G(v) = ln Q* − ln Q(x,v) (A26), crescente.
- Notazione (A27): η(v) = −G(v)/G′(v), R(v) = G″(v)/G′(v), λ(v) = G G″/[G′]² = −R η.
- **Mappa di Halley, eq. (A28)**, nelle tre forme equivalenti presentate:

  T_H(v) = v − [G(v)/G′(v)] / [1 − ½·G(v)G″(v)/[G′(v)]²]
        = v + η(v) / (1 − ½λ(v))
        = v + η(v) / (1 + ½R(v)η(v)).

- Teorema A2, eq. (A29), p. 23: 0 < T_H(v) − v ≤ v* − v per ogni v ∈ (0, v*).
- Nel corpo del testo, p. 7, §3.3, **eq. (16)**: v_{n+1} = v_n + η_n/(1 − ½λ_n), con η_n = −(ℓ_q(v_n) − ℓ_q(v*))/ℓ′_q(v_n) > 0 e λ_n = (ℓ_q(v_n) − ℓ_q(v*))·ℓ″_q(v_n)/[ℓ′_q(v_n)]², dove ℓ_q = ln(1−c). È lo stesso segno dell'obiettivo dell'eq. (4), p. 2, cioè decrescente in v.

**Perché il passo coincide (deduzione mia)**: il corpo usa F = ℓ_q(v) − ℓ_q(v*) = −G(v). Sostituendo F = −G:
- η = −F/F′ = −(−G)/(−G′) = −G/G′: invariato;
- λ = F F″/F′² = (−G)(−G″)/(−G′)² = G G″/G′²: invariato.

Le quantità η e λ sono omogenee di grado 0 rispetto al segno dell'obiettivo. Più in generale Halley, come Newton, è invariante per moltiplicazione dell'obiettivo per una costante non nulla. Le due formulazioni producono quindi la stessa mappa (16) = (A28).

Il paper non fa esplicitamente questa osservazione. Il fatto che η_n > 0 nel corpo sia coerente lo conferma: con ℓ_q decrescente e v_n < v* si ha ℓ_q(v_n) − ℓ_q(v*) > 0 e ℓ′_q < 0 (eq. (12), p. 6), quindi η_n > 0. Il segno opposto conta solo per la proprietà "G crescente e convessa" usata nella dimostrazione (p. 24, eq. (A30) e seguenti), non per il passo.

---

## D11

**Dalla fonte** — LF2026, p. 3, §2.2, **Remark 1**: la funzione erfcx(z) = e^{z²} erfc(z) "is bounded and positive for all real z". Di conseguenza la differenza N⁺ − N⁻ resta calcolabile anche quando il prezzo andrebbe in underflow, ed è la ragione principale della formulazione logaritmica.

Nella Proposizione 1 (p. 3, eq. (5)–(6)): N⁺ = erfcx(−(h+t)/√2) e N⁻ = erfcx(−(h−t)/√2), con h = x/v ≤ 0 e t = v/2 > 0. Quindi gli argomenti sono −d1/√2 e −d2/√2.

**Valutazione (deduzione mia)**
1. **Positiva per ogni z reale**: corretto.
2. **Limitata per ogni z reale**: **falso** come enunciato globale. Per z → −∞, erfc(z) → 2, quindi erfcx(z) ≈ 2e^{z²} → ∞. erfcx è limitata solo su semirette [a, ∞) (su [0, ∞) vale al più 1).
3. **Sul dominio della Prop. 1**:
   - L'argomento di N⁻, −d2/√2 = (k/v + v/2)/√2, è sempre > 0. Quindi N⁻ ∈ (0, 1] ed è limitato.
   - L'argomento di N⁺, −d1/√2, è negativo quando d1 > 0, cioè per v > √(2k). La Prop. 1 è enunciata per ogni v > 0, e per v grande d1 ≈ v/2 → ∞. Su tutto il dominio formale della Proposizione N⁺ **non** è limitato. In doppia precisione andrebbe in overflow per |z| ≳ 26.6 (e^{z²} > ~1.8×10³⁰⁸), cioè d1 ≳ 37.7.
   - Però ThiopheneIV usa la (5) solo per c_target ≤ 1/2 (eq. (4), p. 2), e le iterazioni restano sotto la radice in aritmetica reale (Teorema A1, p. 21). Siccome d1 cresce con v, d1 resta ≤ d1(v*) ≤ d1 al prezzo c = 1/2. Calcolo mio:
     - per k = 0, d1 = Φ⁻¹(3/4) ≈ 0.674, quindi argomento ≈ −0.48 e erfcx ≈ 1.9;
     - numericamente, per k = 1, 10, 50, 100, 200, 300, 500, d1(c=1/2) va da circa 0.48 a 0.03.
     Nel dominio effettivamente usato l'argomento resta quindi ≳ −0.48 e erfcx è limitata (≲ 2). Non ho però una dimostrazione per ogni k.
   - Per la Prop. 2 (eq. (7)–(8)), usata per c > 1/2: c > 1/2 implica Φ(d1) ≥ c > 1/2, quindi d1 > 0. Entrambi gli argomenti, d1/√2 e −d2/√2, sono positivi, e M⁺, M⁻ ∈ (0, 1].
4. **Il "consequently" è troppo forte**: limitatezza e positività dei singoli termini non garantiscono che la **differenza** N⁺ − N⁻ si calcoli con precisione. Quando N⁺ ≈ N⁻ c'è cancellazione, e lo stesso LF2026 lo riconosce: p. 8, §4.1 (l'obiettivo erfcx/log "can lose relative bits in nearly-ATM, very-low-volatility cases because it subtracts two close erfcx values"); p. 10, §5.1 (pannello x = −10⁻⁸). Anche nell'esempio deep-tail dell'App. B.1 (p. 16) "the direct erfcx Black log-price difference collapses".

**Conclusione**: l'affermazione è corretta per la positività, falsa come limitatezza su tutto ℝ e su tutto il dominio formale della Prop. 1. È sostanzialmente vera solo sul sottodominio c ≤ 1/2 in cui la (5) viene usata, e nemmeno lì implica la calcolabilità accurata della differenza.

---

## D12

**Dalla fonte** — LF2026, p. 9, §5.1, **Tabella 4**: "Accuracy – max error (ulp of reference total volatility)", colonna Market:

| Solver | Max errore Market |
|---|---|
| Jäckel (Let's Be Rational) | 29 |
| ThiopheneIV | 177 |
| ThiopheneIV+ | 29 |

La stessa tabella riporta anche:
- errore assoluto massimo in volatilità totale di ThiopheneIV+ su Market: 8.9×10⁻¹⁶;
- latenze Market: 204 / 170 / 215 ns per chiamata.

- **Unità** (p. 9, §5.1): ulp della volatilità totale di riferimento. L'errore per singolo caso è |v̂ − v_ref| / (nextUp(v_ref) − v_ref), con v̂ = σ̂√T. È la spaziatura locale in doppia precisione a v_ref, "not a fixed decimal tolerance". Esempio del paper: a v_ref = 0.20 un ulp è 2.7755575615628914×10⁻¹⁷; 8 ulp ≈ 2.22×10⁻¹⁶ assoluti, ≈ 1.11×10⁻¹⁵ relativi. La tabella riporta il massimo su ciascun dataset.
- **Prezzi di input** (p. 9, §5.1; p. 8, §4.1; p. 14, App. A.2):
  - prezzi generati con un valutatore di Black in multiprecisione alla v_ref nota;
  - arrotondati in doppia precisione;
  - memorizzati e passati al solver come prezzi OTM normalizzati c = C_OTM/F*;
  - prezzi ITM ricostruiti via parità.
  Il confronto è quindi contro prezzi multiprecisione arrotondati, "not merely against the internal objective of the unpolished solver".
- **Dataset Market** (p. 8, Tabella 3; p. 13, App. A.1): 7 151 casi; S = 100, r = 0.03, K = 100·linspace(0.7, 1.5, 30), T ∈ {1/252, 5/252, 21/252, 63/252, 0.5, 1, 2, 5}, σ = linspace(0.05, 1.5, 30).

**Deduzione mia**: la Tabella A1 (p. 19, App. D, riga "Commons") riporta di nuovo 177 (ThiopheneIV) e 29 (ThiopheneIV+) per Market, quindi la colonna Market è coerente. Altre colonne non lo sono del tutto tra Tabella 4 e Tabella A1:
- ThiopheneIV: CLY-20 62 vs 49; Jäckel 89 vs 63;
- ThiopheneIV+: CLY-3D 24 vs 23; CLY-80 5 vs 4.
Il paper non spiega queste differenze.

---

## D13

**Dalla fonte — condizioni della garanzia**
- CHS2024, p. 7, **Corollario 5.2**: L3(c) è un limite inferiore di σ ed è più stretto di L2. Le condizioni sono quelle dell'impianto del paper (p. 2, §2.1):
  - prezzo standardizzato OTM con 0 < c < 1;
  - k = |log(F/K)| ≥ 0;
  - σ = volatilità totale;
  - funzioni valutate esattamente: la dimostrazione usa Lemma 1, Prop. 1 e la monotonia di d1⁻¹∘Φ⁻¹.
  Si tratta di un risultato di analisi reale, non di virgola mobile.
- LF2026, p. 21, App. F: "Choi et al. [5] prove the lower-bound property: 0 < v0 ≤ v* for all admissible (x, c)". LF2026 pp. 12–13, §6–7: la garanzia vale "in real arithmetic" / "in exact arithmetic".

**Dalla fonte — elementi del calcolo LF2026 che escono da queste condizioni**
1. Φ⁻¹ valutata con un'approssimazione razionale a tratti (p. 6, §3.2).
2. p3 calcolato in virgola mobile e clamp all'intervallo aperto rappresentabile; rifiuto dei denominatori non positivi o non finiti (p. 20, App. E, dopo (A2)).
3. Serie per piccoli prezzi ATM (A6), che è un'approssimazione (p. 20).
4. Riparazione del seed (p. 16, App. B.2): v0 = √(x² + 2πc²), seed asintotico OTM, √(2|x|), floor 10⁻¹⁰. Il paper dice: "These branches are outside the real-arithmetic convergence proof".
5. Ramo di Bachelier microscopico (pp. 15–16, App. B.1), che non usa affatto L3.
6. Il prezzo di input è arrotondato in doppia precisione (p. 8, §4.1), e la valutazione del prezzo in doppia precisione non è monotona (pp. 4–5).
7. Il polish di ThiopheneIV+: p. 11, §5.2, l'ultimo Newton non preserva la proprietà di limite inferiore ("not evidence that the polished method remains a lower bound").

**Dalla fonte — cosa afferma LF2026 sulle conseguenze**
- p. 6, §3.2: le differenze all'ultimo bit introdotte dall'approssimazione di Φ⁻¹ sono "absorbed" dai passi cubici successivi e dal polish opzionale.
- p. 16, App. B.2: la riparazione serve solo a garantire un punto di partenza finito e positivo. Non viene raggiunta nel benchmark, ma fa parte del solver di produzione (esempio avverso x ≈ −720, c = nextUp(0)).
- p. 12, §6: questi rami "do not contradict the convergence theorem; they protect the preconditions under which the theorem and the floating-point evaluation are useful".
- p. 13, §7: la dimostrazione garantisce l'iterazione matematica "once its preconditions are met".

**Deduzione mia**: LF2026 non analizza il caso in cui, per arrotondamento, il seed calcolato superi la vera radice, né che cosa facciano in quel caso le mappe di Euler–Chebyshev o Halley. La monotonia "dal basso" non è quindi garantita in doppia precisione. Il paper lo riconosce solo in termini generali e lo affronta empiricamente (benchmark, Figura 5, p. 11).

---

## D14

**Dalla fonte — CHS2024**
- p. 10, §3.3: C_V(·) è valutato tramite Erfcx, con R(x) = √(π/2)·Erfcx(x/√2), "because a fast evaluation algorithm [6] is available in Python scipy package".
- p. 12, rif. [6]: Johnson, S.G., 2015, *Faddeeva package*, http://ab-initio.mit.edu/wiki/index.php/Faddeeva_Package. Gli esperimenti usano quindi l'implementazione di Johnson (Faddeeva) tramite SciPy.
- Le metriche riportate (p. 10) sono l'errore log |g(σ_n)| su una griglia (k, c), dell'ordine di 10⁻⁸ dopo 4 iterazioni e di 10⁻¹³ dopo 5. CHS2024 non confronta implementazioni diverse di erfcx.

**Dalla fonte — LF2026**
- p. 4, §2.2: erfcx deve essere una funzione di alta qualità, non il prodotto letterale e^{z²}erfc(z) nella coda positiva.
  - Apache Commons Numbers: "highest quality (the best accuracy)".
  - Cody (Netlib): "nearly as good".
  - Johnson, nella versione di Julia SpecialFunctions.jl: "less accurate, but may still be satisfactory (especially with the polishing step)".
- p. 19, App. D, **Tabella A1** (max errore in ulp della volatilità totale; ordine dei dataset: CLY-3D, CLY-20, CLY-80, Jäckel, Market, Corners, Stress, HighVol):
  - ThiopheneIV (senza polish):
    - Cody 190, 52, 8, 142, 520, 557, 285, 2;
    - Commons 133, 49, 8, 63, 177, 329, 138, 2;
    - Johnson 400, 71, 16, 97, 1210, 537, 484, 3.
  - ThiopheneIV+ (con polish):
    - Cody 23, 5, 4, 14, 30, 41, 33, 2;
    - Commons 23, 5, 4, 13, 29, 41, 33, 2;
    - Johnson 22, 5, 7, 13, 29, 41, 32, 3.
  - Commento del paper: "The polished ThiopheneIV+ path is robust across erfcx choices. The unpolished fast solver is where Apache Commons implementation is clearly better".
- p. 3, §2.2, e p. 4: la diagnostica dei prezzi (Tabelle 1–2) usa Apache Commons erfcx.

**Confronto diretto? (deduzione mia)** No, i due paper non si possono confrontare direttamente:
1. **Implementazione**: entrambi usano l'algoritmo di Johnson, ma CHS2024 tramite SciPy e LF2026 tramite Julia SpecialFunctions.jl. Sono codici diversi, e le fonti non dicono se siano numericamente equivalenti.
2. **Metodo**: CHS2024 usa Newton sul log-prezzo con 4–5 iterazioni; LF2026 usa Euler–Chebyshev/Halley con 3 passi, con o senza polish.
3. **Metrica**: CHS2024 misura l'errore log-prezzo |g(σ_n)| (più la differenza σ4 − σ5 e l'errore in σ di un esempio); LF2026 misura ulp della volatilità totale contro prezzi multiprecisione arrotondati.
4. **Dati**: la griglia (k, c) di CHS2024, fino a c = 10⁻⁴⁰, è diversa dagli otto dataset di LF2026.

CHS2024 non valuta l'accuratezza di erfcx in sé. Il giudizio di LF2026 ("Johnson meno accurato") riguarda il suo port in Julia e il suo benchmark. Non si può trasferire automaticamente ai risultati di CHS2024, né smentirli.
