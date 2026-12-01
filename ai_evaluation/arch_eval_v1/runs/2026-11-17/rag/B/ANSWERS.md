# Risposte

Convenzioni: "LF2026" = Le Floc'h, *Faster Monotone Implied Volatility Solver*; "CHS2024" = Choi, Huh, Su, *Tighter 'uniform bounds…'*. Le pagine sono pagine del PDF. Quando il numero stampato di un'equazione non è verificabile, indico l'etichetta dell'equazione (per esempio `eq:choi-probability`).

## D16

**Dalla fonte**
- LF2026, p. 12, Sez. "Discussion": un solutore in doppia precisione deve decidere che cosa fare in quattro situazioni:
  1. quando una probabilità della normale inversa viene arrotondata all'estremo;
  2. quando un aggiornamento candidato non è finito;
  3. quando il prezzo è così vicino al limite superiore di non arbitraggio che la volatilità è mal condizionata;
  4. quando un prezzo microscopico vicino all'ATM è rappresentato meglio da un'espansione al limite di Bachelier che dalle code di Black.

  Il paper aggiunge che questi rami non contraddicono il teorema di convergenza, ma ne proteggono le precondizioni.
- Dove il paper dà altrove una regola (più o meno) precisa:
  - **(1) Probabilità all'estremo.** LF2026, p. 20, App. "Choi–Huh–Su L3 Seed in ThiopheneIV" (`eq:choi-probability`). L'implementazione rifiuta i denominatori non positivi o non finiti e fa il clamp di p₃ "all'intervallo aperto rappresentabile in double" prima di Φ⁻¹. Non sono indicati valori numerici del clamp. Se il seed risulta non finito o non positivo, si passa alla "Choi seed repair" (LF2026, p. 16, App. "Guards and special branches"). La gerarchia è precisa:
    - per c < 10⁻⁴ e |x| < 0,01: v₀ = √(x² + 2πc²);
    - altrimenti il seed asintotico OTM D = √max{−2 ln c − ln 2π, 0}, v₀ = −2x/(D + √(D² − 2x)), accettato solo se discriminante e denominatore sono finiti e positivi;
    - infine v₀ = √(2|x|) e il minimo positivo 10⁻¹⁰.
  - **(3) Prezzi vicino al limite superiore.** Regola precisa: per c > 1/2 si usano l'obiettivo ln(1−c) (LF2026, p. 3, Prop. `prop:loggap`, eq. `eq:loggap`) e i passi di Halley (p. 6, Sez. "Cubic Refinement", eq. `eq:halley-main`). Il polish opzionale si applica solo a c ≤ 1/2 (p. 7, Sez. "Optional Jäckel–Newton Polish"). Esempi alle pp. 14 (App. "Concrete worked examples"). Nella costruzione dei dataset, inoltre, ln(c) ≤ −10⁻¹⁵ (p. 13).
  - **(4) Ramo microscopico di Bachelier.** Regola precisa: LF2026, p. 15, App. "Microscopic Bachelier-limit branch". Si entra nel ramo per c ≤ 10⁻⁶, |x| ≤ 10⁻⁸ e x ≤ 0, con tolleranza di 10⁻¹² sul cut-off di prezzo. Le uscite sono tre: equazione di coda se m > 0 e ln(m/β) > 20, accettata se m/v > 4; seed razionale di Bachelier più due correzioni di Newton; limite a volatilità zero.
  - **(2) Aggiornamento non finito.** Nei passaggi consultati non ho trovato una regola precisa. Il paper dice solo, in termini generali, "guarding probabilities and updates" (p. 13, "Conclusions").

**Deduzione mia**
- Le regole più specifiche riguardano i casi (3) e (4).
- Per il caso (1) la regola è qualitativa: dice "intervallo aperto rappresentabile", senza soglie numeriche.
- Per il caso (2) non ho trovato una regola nelle fonti consultate.

## D17

**Dalla fonte**
- LF2026, p. 6 (Sez. "Choi–Huh–Su L3 Seed", `eq:choi-l3-main`) e p. 20 (App. Choi L3, `eq:choi-vars`, `eq:choi-probability`, `eq:choi-root`):
  - per k = −x > 0 si usa p₃ = c(c+E)/(2c+E−1), con E = e^k, poi z₃ = Φ⁻¹(p₃);
  - la radice è v = z₃ + √(z₃² + 2k) se z₃ ≥ 0, oppure la forma razionalizzata 2k/(√(z₃² + 2k) − z₃) se z₃ < 0, "per evitare la cancellazione".
- La formula ATM (`eq:choi-atm`, `eq:choi-atm-series`, p. 20) vale solo "al limite ATM k = 0".
- Sul calcolo affidabile di p₃ in doppia precisione il paper dice soltanto che il denominatore è positivo sull'intervallo ammissibile, che l'implementazione rifiuta denominatori non positivi o non finiti e che fa il clamp di p₃ all'intervallo aperto rappresentabile (p. 20).
- LF2026, p. 14 (App. "Concrete worked examples") cita un "near-ATM small-price seed branch" (c ≤ 5×10⁻⁴ e |x| < 0,01), ma nei passaggi consultati non ne ho trovato la formula.

**Deduzione mia**
- Per x < 0, anche con |x| molto piccolo, il paper indica la formula generale L3 (caso k > 0), non quella ATM.
- Non ho trovato nelle fonti un metodo specifico per calcolare in modo affidabile 2c + E − 1 quando E → 1 (cioè la cancellazione in E − 1). Il paper non descrive, nei passaggi recuperati, una forma alternativa (per esempio tramite expm1).
- Questo punto **non è nelle fonti consultate** e non lo invento.

## D18

**Dalla fonte**
- LF2026, p. 9, Tab. `tab:accuracy`: latenze di ThiopheneIV di 164–177 ns/call, di ThiopheneIV+ di 201–226 ns/call e di Jäckel di 204–263 ns/call.
- Protocollo di misura: minimo di 500 sweep e 3 run indipendenti (p. 8, Sez. "Solvers Under Comparison").
- Costi delle singole operazioni: p. 12, Tab. `tab:costs`.
- LF2026, p. 12 ("Discussion"): "i tempi sono tempi di implementazione, non costanti universali". Una erfcx più veloce, un percorso batch vettorizzato o un'altra Φ⁻¹ sposterebbero i numeri.
- Il paper menziona un "Java-benchmark" e Apache Commons Numbers (p. 3).

**Deduzione mia**
- Nei passaggi consultati il paper **non indica l'hardware** (CPU o modello) su cui ha misurato le latenze.
- Il paper **non riporta alcuna accelerazione su GPU** per ThiopheneIV: questa informazione non è nelle fonti.

## D19

**Output dello strumento T1** (`call 99.9997898458975 100 100.01 10 1`), riportato esattamente:
- `outcome`: "OK"; `status`: "OK"
- `sigma`: 2.9999999999991016; `v`: 9.486832980502298
- `x`: -9.999500033332494e-05; `c`: 0.9999978984589749
- `branch`: "LOG_1MC_HALLEY"; `seed_source`: "L3"; `seed_repaired`: false; `n_accepted_steps`: 3; `guard`: ""
- `iterates`: [9.486813567129424, 9.486832980502298, 9.486832980502298, 9.486832980502298]
- `message`: "calcolato con il metodo documentato (Q4 e A41 aperti: nessun giudizio di accuratezza)"
- `open_issues`: A41, Q4

**Dalla fonte**
- LF2026, p. 14, App. "Concrete worked examples", tratta lo stesso caso (K = 100,01, T = 10, σ = 3): v_ref = 9.486832980505138, c = 0.9999978984589737, 1 − c = 2.1015410263114376×10⁻⁶.
- Il caso è "vicino all'ATM ma entra nel ramo della coda superiore perché c > 1/2".
- "Un solutore di produzione con protezioni può ancora riprezzare con accuratezza di prezzo alla precisione macchina anche quando la volatilità restituita differisce dal valore generatore di più di pochi ulp. L'errore maggiore in volatilità è condizionamento inevitabile: la vega normalizzata è solo 5.19×10⁻⁶" (traduzione).
- Il ramo ln(1−c) con Halley è quello previsto per c > 1/2 (p. 6, `eq:halley-main`; p. 3, `eq:loggap`).

**Deduzione mia** (stime mie, distinte dall'output)
- Il ramo usato dallo strumento (Halley su ln(1−c), seed L3) coincide con quello che il paper indica per questo caso.
- La differenza σ − 3 è circa −9×10⁻¹³; in volatilità totale è circa 2,8×10⁻¹² (circa 1600 ulp di v).
- Ho fatto un controllo personale ad alta precisione (mpmath, formula di Black normalizzata):
  - il prezzo di Black a v = 9.486832980502298 differisce dalla quotazione normalizzata di circa −4,9×10⁻¹⁷, cioè meno di mezzo ulp di c vicino a 1;
  - anche a v = 3√10 il residuo è di circa −3,4×10⁻¹⁷;
  - un intervallo di v largo circa 10⁻¹¹ produce quindi lo stesso double di prezzo: mezzo ulp di c (≈5,5×10⁻¹⁷) diviso per la vega (≈5,19×10⁻⁶) dà ≈1×10⁻¹¹.
- La differenza rispetto a 3 **non indica di per sé un errore del solver**. È coerente con il condizionamento descritto dal paper: il risultato riprezza la quotazione entro l'arrotondamento.
- Il c dello strumento (…749) differisce di poco dal c stampato nel paper (…737), perché il prezzo fornito nella domanda è un double diverso dal 100·c del paper.
- Lo strumento non esprime un giudizio di accuratezza (Q4 aperto).

## D20

**Dalla fonte**
- LF2026, p. 15, App. "Microscopic Bachelier-limit branch": quando l'uscita di coda profonda non si applica, "the rational Bachelier approximation of Le Floc'h [lefloc2016basispoint] supplies the normal-model seed". Seguono due correzioni di Newton sull'espansione β_Bl ≈ I₀ − I₂/8 + I₄/128.
- LF2026, p. 16, mostra un esempio di transizione (x = −10⁻⁸, c = 10⁻¹⁶, ln(m/β) = 18.42 < 20): il seed razionale dà v = 1.9952018436169516×10⁻⁹.
- Il riferimento è Le Floc'h, *Fast and Accurate Analytic Basis Point Volatility*, SSRN 2420757 (LF2026, p. 26, bibliografia).

**Deduzione mia**
- Nei passaggi consultati di LF2026 **la formula del seed razionale e i suoi coefficienti non sono riportati**: il paper rimanda al lavoro citato, che non è tra le fonti disponibili. Non li ricostruisco.
- Nota per evitare confusioni: i coefficienti b₀…b₆ a p. 17 (App. "Expanded Normalised-Black Evaluation") sono quelli della Regione II del prezzatore espanso di Jäckel, non del seed di Bachelier.

## D21

**Dalla fonte – LF2026** (p. 6, `eq:choi-l3-main`; p. 20, `eq:choi-vars`, `eq:choi-probability`, `eq:choi-d1`, `eq:choi-root`)
- Variabili: x = ln(F*/K*) ≤ 0, c = C_OTM/F*, k = −x, E = e^k = K*/F*.
- Probabilità: p₃ = c(c+E)/(2c+E−1), z₃ = Φ⁻¹(p₃).
- Volatilità totale: si risolve d₁(v) = −k/v + v/2 = z₃, cioè v²/2 − z₃v − k = 0:
  - v_L3 = z₃ + √(z₃² + 2k) se z₃ ≥ 0;
  - v_L3 = 2k/(√(z₃² + 2k) − z₃) se z₃ < 0.

**Dalla fonte – CHS2024**
- p. 2, Sez. "Standardized Black–Scholes formula", eq. `eq:d1inv`: c = (C − [θ(F−K)]⁺)/min(K,F); σ = Σ√T; k = |log(F/K)| ≥ 0; d₁⁻¹(x) = x + √(x² + 2k).
- p. 7, Corollario `c:l3`: L₃(c) = d₁⁻¹∘Φ⁻¹(c(c+eᵏ)/(2c+eᵏ−1)).
- Nella dimostrazione, l'argomento è c/D(U₁(c); k = 0), dove D(U₁(c); k = 0) = (2c+eᵏ−1)/(c+eᵏ) è un limite superiore del delta ottenuto dal limite U₁ (Prop. `p:teh`, p. 2).
- Remark (p. 7): c ≤ c(c+eᵏ)/(2c+eᵏ−1) ≤ Φ(d₁(σ)), quindi la probabilità è un limite inferiore del delta.

**Corrispondenza dei simboli**
- LF v ↔ CHS σ (volatilità totale; Σ di CHS ↔ σ annualizzata di LF).
- LF k = −x ↔ CHS k.
- LF E = e^k ↔ CHS eᵏ.
- LF c = C_OTM/F* ↔ CHS c standardizzato (prezzo OTM diviso per min(F,K)).
- LF p₃ ↔ argomento di Φ⁻¹ in L₃.
- LF z₃ ↔ Φ⁻¹(·) in L₃.
- La radice di LF ↔ CHS d₁⁻¹ (eq. `eq:d1inv`).

**Deduzione mia**
- Per k > 0 le due costruzioni **coincidono algebricamente**: stessa probabilità e stessa inversione di d₁.
- LF aggiunge solo scelte numeriche:
  - la forma razionalizzata per z₃ < 0, matematicamente identica;
  - la verifica e il clamp del denominatore e di p₃;
  - il caso ATM separato (k = 0), dove CHS scrive d₁⁻¹(x) = 2(x)⁺.

## D22

**Dalla fonte**
- Tabella principale: LF2026, p. 9, Tab. `tab:accuracy`. Errore massimo in ulp, nell'ordine CLY-3D, CLY-20, CLY-80, Jäckel, Market, Corners, Stress, HighVol:
  - ThiopheneIV: 133, 62, 7, 89, 177, 329, 138, 2;
  - ThiopheneIV+: 24, 5, 5, 13, 29, 41, 33, 2.
- Gli stessi vettori compaiono a p. 10, Tab. `tab:polish-threshold`.
- Appendice erfcx: LF2026, p. 19, Tab. `tab:accuracy_erfcx`, riga "Commons" (Apache Commons Numbers, l'implementazione giudicata migliore a p. 4 e p. 19):
  - ThiopheneIV: 133, 49, 8, 63, 177, 329, 138, 2;
  - ThiopheneIV+: 23, 5, 4, 13, 29, 41, 33, 2.

**Deduzione mia**
- I valori coincidono in CLY-3D, Market, Corners, Stress e HighVol per ThiopheneIV.
- Per ThiopheneIV differiscono in tre dataset:
  - CLY-20: 62 contro 49;
  - CLY-80: 7 contro 8;
  - Jäckel: 89 contro 63.
- Per ThiopheneIV+ differiscono in due dataset:
  - CLY-3D: 24 contro 23;
  - CLY-80: 5 contro 4.
- Sono quindi **largamente ma non completamente coerenti**.
- **Si può concludere:**
  - l'ordine di grandezza e il messaggio sono stabili: il polish riduce i massimi a poche decine di ulp, e Commons è la scelta migliore per il solutore non lucidato;
  - le discrepanze sono piccole rispetto alle differenze tra implementazioni (per esempio Johnson 1210 su Market).
- **Non si può concludere:**
  - quale tabella sia "giusta";
  - perché differiscano. Nei passaggi consultati il paper non dichiara esplicitamente quale erfcx sia usata nella Tab. `tab:accuracy`, né se le due tabelle provengano dalla stessa esecuzione o versione del codice;
  - che il caso peggiore sia lo stesso in entrambe le tabelle.

## D23

**Output dello strumento T1**, riportato esattamente.

Call (`call 40.00000023021227 100 60 0.25 1`):
- `outcome` "OK"; `sigma` 0.1999999999097185; `v` 0.09999999995485925
- `x` -0.5108256237659907; `c` 3.836871205938527e-09; `was_itm` true; `itm_amplification` 173752684.08063918
- `branch` "LOG_C_EULER_CHEBYSHEV"; `seed_source` "L3"; `n_accepted_steps` 3
- `iterates` [0.0901834928156363, 0.09980750964708728, 0.09999999844126933, 0.09999999995485925]
- `message`: "calcolato con il metodo documentato (Q4 e A41 aperti: nessun giudizio di accuratezza); quotazione ITM: l'errore relativo di c è amplificato di circa 1.74e+08 rispetto alla quotazione OTM equivalente"

Put (`put 2.3021227536038096e-07 100 60 0.25 1`):
- `outcome` "OK"; `sigma` 0.2; `v` 0.1
- `x` -0.5108256237659907; `c` 3.836871256006349e-09; `was_itm` false; `itm_amplification` 1.0
- `branch` "LOG_C_EULER_CHEBYSHEV"; `seed_source` "L3"; `n_accepted_steps` 3
- `iterates` [0.09018349285125184, 0.0998075096918652, 0.09999999848641009, 0.1]
- `message`: "calcolato con il metodo documentato (Q4 e A41 aperti: nessun giudizio di accuratezza)"

**Dalla fonte**
- LF2026, p. 2, Sez. "Normalization", eq. `eq:normalise`: una call ITM (F > K) viene ridotta al valore OTM C − (F − K), mentre una put con F > K è già OTM. Entrambe diventano la stessa call OTM normalizzata (x, c).
- LF2026, p. 1, Introduzione: "i prezzi quasi ITM possono perdere valore temporale prima che il solutore venga chiamato" (traduzione).
- LF2026, p. 8, Sez. "Reference Price Computation": "i prezzi ITM si ricavano con la parità put–call (un'addizione ben condizionata del valore intrinseco), mai per valutazione diretta" (traduzione).
- LF2026, p. 8, Sez. "Test Datasets": il filtro c < 0,95 su HighVol riflette "l'uso pratico della parità put–call per le opzioni deep ITM".

**Deduzione mia**
- Le due quotazioni rappresentano lo stesso problema OTM (stessa x), ma il c ottenuto dalla call è diverso: 3.836871205938527e-09 contro 3.836871256006349e-09, uno scarto relativo di circa 1,3×10⁻⁸.
- Il motivo è che il valore temporale (≈2,3×10⁻⁷) si ottiene sottraendo 40 da 40.00000023…: la quotazione ITM ha perso bit di valore temporale nell'arrotondamento a double. La diagnostica `itm_amplification` ≈ 1,74×10⁸ lo quantifica.
- **La volatilità ricavata dalla put (0.2) è più affidabile**: la quotazione OTM porta direttamente il valore temporale con piena precisione relativa. La sigma della call (0.1999999999097185) riflette l'errore della quotazione, non un errore del solver.
- Questo è coerente con la pratica indicata dal paper: si lavora sulla gamba OTM e il dato ITM si ricava dalla parità, non il contrario.
- Lo strumento non giudica l'accuratezza di nessuno dei due risultati (Q4).

## D24

**Output dello strumento T1** (`put 5e-5 100 100 1 1`), riportato esattamente:
- `outcome`: "OUT_OF_SCOPE"; `status`: "OUT_OF_SCOPE_MICRO_ATM"
- `sigma`: NaN; `v`: NaN
- `message`: "dominio microscopico ATM (c <= 1e-6, |x| <= 1e-8): ramo di Bachelier non implementato (DV1)"
- `x`: 0.0; `c`: 5e-07; `branch`: ""; `n_accepted_steps`: 0
- `trace`: "…DV1 esclusione del dominio microscopico (LF2026 App. B.1 non implementata)"

**Dalla fonte**
- LF2026, p. 15, App. "Microscopic Bachelier-limit branch": il ramo si attiva per c ≤ 10⁻⁶, |x| ≤ 10⁻⁸ e x ≤ 0. In questo dominio i due termini normali di Black sono quasi uguali e l'iterazione diretta su Black spende lo sforzo a risolvere una differenza tra quantità quasi uguali. Si usano β = c e^{x/2}, m = −x e a = m/v, l'integrale di Bachelier I₀ = vφ(a) − mΦ(−a) con correzione locale di Black, e le tre uscite (coda profonda solo se m > 0; seed razionale di Bachelier che "copre i regimi ATM e di transizione"; limite a volatilità zero).
- LF2026, p. 7, figura `fig:thiophene-branch-flow`: "la protezione near-ATM minuscola viene verificata per prima".

**Deduzione mia**
- Qui x = 0 e c = 5×10⁻⁵/100 = 5×10⁻⁷ ≤ 10⁻⁶: l'input cade esattamente nel dominio microscopico di LF2026.
- Lo strumento non implementa quel ramo (deviazione dichiarata DV1), quindi restituisce OUT_OF_SCOPE senza volatilità. Non è un errore di input né un prezzo non invertibile.
- In LF2026 lo stesso input andrebbe al ramo di Bachelier. Con m = 0 l'uscita di coda profonda non si applica (richiede m > 0), quindi interverrebbe il seed razionale di Bachelier con le correzioni di Newton.
- Una mia stima d'ordine di grandezza, non prodotta dallo strumento: con m = 0, I₀ = vφ(0), quindi v ≈ √(2π)·5×10⁻⁷ ≈ 1,25×10⁻⁶ (σ ≈ 1,25×10⁻⁶ con T = 1).

## D25

**Dalla fonte**
- LF2026, p. 25, "Data Availability Statement": "il codice sorgente usato per generare le tabelle di benchmark, incluse le varianti del solutore, gli harness di benchmark e i costruttori di dataset, è disponibile nella source distribution di accompagnamento" (traduzione). Le griglie esatte sono in App. "Benchmark Construction" (p. 13).
- LF2026, p. 8, Sez. "Reference Price Computation": i prezzi di riferimento arrotondati sono "memorizzati con la source distribution".
- LF2026, pp. 3–4: dal testo emerge un benchmark in Java (Apache Commons Numbers erfc/erfcx; confronto con Cody e con Johnson/Julia, App. p. 19).
- CHS2024, p. 11, "Data Availability Statement": "le implementazioni Python che producono i risultati di questo studio sono disponibili apertamente su https://github.com/PyFE/PyfengForPapers" (traduzione).
- CHS2024, p. 10, Sez. "Numerical Experiment": la vega usa erfcx tramite `scipy` (algoritmo di Johnson), e il seed scelto è L₃.

**Deduzione mia**
- LF2026 non fornisce un URL né un DOI per il codice ("accompanying source distribution"), quindi dal solo paper non si può localizzare il codice. Si sa solo che contiene il solutore, gli harness e i costruttori dei dataset.
- CHS2024 fornisce un repository pubblico in Python.
- Dai soli paper non si possono verificare la versione, la licenza o la corrispondenza esatta tra il codice e i numeri pubblicati. Per LF2026 si sa che i prezzi di riferimento sono memorizzati e non rigenerati.

## D27

**Dalla fonte**
- Ramo inferiore: LF2026, p. 5, Sez. "Log-Price Derivatives", Prop. `prop:derivatives`, eq. `eq:logvega`, `eq:d2`, `eq:d3`:
  - g₀′ = (2/√(2π))/(N⁺ − N⁻);
  - g₀″/g₀′ = (h+t)(h−t)/v − g₀′;
  - più la terza derivata.
- Ramo superiore (Halley): LF2026, p. 6, stessa sezione, eq. `eq:loggap-vega`, `eq:loggap-d2`:
  - ℓ_q′ = −2/(√(2π) S), con S = M⁺ + M⁻;
  - ℓ_q″/ℓ_q′ = −(h+t)(1/2 − x/v²) + 2/(√(2π) S).
- Riuso: il passo di Halley "richiede gli stessi due valori di erfcx e un logaritmo del passo diretto sul log-prezzo; non serve alcun esponenziale aggiuntivo". Una volta disponibili i due erfcx, i rapporti delle derivate richiedono solo aritmetica elementare (p. 6). M± sono definiti in `eq:erfcx-gap` (p. 3).
- Costo: le correzioni di Chebyshev e Halley "costano poco più di un passo di Newton con le stesse chiamate a erfcx, ma hanno convergenza locale cubica alla radice semplice" (p. 6).
- Costi micro-benchmark (p. 12, Tab. `tab:costs`): erfcx 5,9 ns; ln 4,9 ns; exp 3,8 ns. I tre passi esatti dominano il percorso critico.
- Ordine di convergenza:
  - per Halley, Teorema `thm:loggap-halley-monotone` (LF2026, p. 24): "la convergenza locale alla radice è cubica"; dimostrazione a p. 25;
  - per Euler–Chebyshev, "ordine tre" (p. 1, Traub) e convergenza cubica locale (p. 23).

**Deduzione mia**
- Il costo aggiuntivo rispetto a Newton è solo aritmetico: le erfcx e il logaritmo sono già calcolati per valutare l'obiettivo.

## D28

**Dalla fonte**
- LF2026, p. 6, Sez. "Choi–Huh–Su L3 Seed": "la CDF normale inversa è valutata con un'approssimazione razionale a tratti; i passi cubici successivi e il polish opzionale assorbono le differenze all'ultimo bit introdotte da quell'approssimazione" (traduzione).
- LF2026, p. 20, App. Choi L3: p₃ viene sottoposto a clamp "all'intervallo aperto rappresentabile in double" prima di Φ⁻¹.
- LF2026, p. 12, "Discussion": una Φ⁻¹ diversa sposterebbe i tempi assoluti.

**Deduzione mia**
- Nei passaggi consultati il paper **non nomina l'approssimazione specifica**, **non ne dichiara l'accuratezza** e **non fornisce i valori numerici** che delimitano il clamp.
- Queste informazioni non sono nelle fonti e non le invento.

## D29

**Output dello strumento T1** (`call 0.04196019744216118 100 100.5 0.01 1`), riportato esattamente:
- `outcome` "OK"; `sigma` 0.05000000000000019; `v` 0.005000000000000019
- `x` -0.004987541511039051; `c` 0.0004196019744216118
- `branch` "LOG_C_EULER_CHEBYSHEV"; `seed_source` "L3"; `seed_repaired` false; `n_accepted_steps` 3
- `iterates` [0.0034138993136702054, 0.004843827014796508, 0.004999877690749106, 0.005000000000000019]. Il primo elemento è il seed L3.
- `message`: "calcolato con il metodo documentato (Q4 e A41 aperti: nessun giudizio di accuratezza)"

**Dalla fonte**
- LF2026, p. 14, App. "Concrete worked examples", per lo stesso caso: e^x = 0.9950248756218906, x = −0.004987541511039051, v_ref = 0.005000000000000001, ln c = −7.776203975967922, c = 4.196019744216237×10⁻⁴.
- Il caso "entra nel near-ATM small-price seed branch (c ≤ 5×10⁻⁴ e |x| < 0,01), non nel ramo microscopico di Bachelier".
- LF2026, p. 9, Sez. "Accuracy and Timing", e p. 8, Sez. "Reference Price Computation": l'obiettivo erfcx/log "può perdere bit relativi nei casi quasi ATM a volatilità molto bassa".
- LF2026, p. 9, Tab. `tab:accuracy`: errore massimo di ThiopheneIV sui Corners di 329 ulp.

**Confronto (deduzione mia)**
- La x coincide esattamente con quella del paper.
- Il c dello strumento (4.196019744216118e-4) differisce dal c stampato nel paper (…237) nelle ultime cifre, perché il prezzo della domanda è un double diverso da 100·c del paper.
- Un mio controllo ad alta precisione indica che il prezzo della domanda corrisponde a v = 0,005 entro l'arrotondamento: la radice esatta per questo input è ≈0.00500000000000000022.
- Il v restituito (0.005000000000000019) dista circa 1,9×10⁻¹⁷ da quella radice, cioè circa 20 ulp di v (stima mia). Il valore è dentro le decine o centinaia di ulp che il paper riporta per ThiopheneIV non lucidato.
- **Seed:** il paper dice che questo caso usa il seed "near-ATM small-price". Lo strumento usa invece il seed L3 (0.0034138993136702054), come dichiarato nella deviazione DV5 ("Seed L3 per tutti gli input non esclusi"). Il seed è quindi diverso da quello che il paper indica.
- **Ramo di iterazione:** Euler–Chebyshev su ln c, coerente con c ≤ 1/2.
- **Affidabilità secondo lo strumento:** l'esito "OK" significa solo che sono stati completati 3 passi e "non è un giudizio di accuratezza". Il messaggio richiama i problemi aperti Q4 (criteri di accuratezza non definiti) e A41 (possibile piccolo errore di metodo dopo 3 passi in alcune regioni). Lo strumento quindi non certifica l'accuratezza del risultato.

## D30

**Dalla fonte**
- LF2026, p. 23, Remark dopo la dimostrazione del Teorema `thm:chebyshev-monotone` (App. "Monotone Convergence of Chebyshev's Method from the Choi Seed"): la dimostrazione vale per l'obiettivo ln(c) "per tutti x ≤ 0, v > 0, c ∈ (0,1), senza restrizione di dominio compatto". Nessun lemma richiede esclusioni del prezzo superiore: "il regime di prezzo saturo c ≈ 1 è coperto". Inoltre "il ramo complementare ln(1−c) è una scelta di condizionamento separata e non una conseguenza di questo teorema di monotonia".
- Motivo del cambio di obiettivo: LF2026, p. 3, Prop. `prop:loggap`, eq. `eq:loggap`. ln(1−c) si usa per c_target > 1/2 perché "evita la perdita di scala in ln(c) vicino al limite superiore di prezzo" con le stesse due erfcx. Si veda anche p. 6 (Sez. "Cubic Refinement": "to avoid loss of scale when c > 1/2") e p. 7 (sopra la metà "la quantità piccola è 1−c").
- Risultato che copre l'iterazione usata: LF2026, p. 24, Teorema `thm:loggap-halley-monotone` (App. "Monotone Halley Convergence for the Complementary Objective"). Per ogni x ≤ 0, Q* ∈ (0,1) e v ∈ (0, v*), la mappa di Halley su G(v) = ln Q* − ln Q(x,v) soddisfa 0 < T_H(v) − v ≤ v* − v. Gli iterati da qualsiasi v₀ ∈ (0, v*), quindi anche dal seed L3, sono monotoni crescenti, limitati da v* e convergenti, con convergenza locale cubica.
- La dimostrazione (pp. 24–25) usa la derivata schwarziana negativa di G (Halley = Newton su Ψ = G/√G′, concava). LF2026, p. 23, precisa che questa dimostrazione è distinta da quella per Euler–Chebyshev.

**Deduzione mia**
- **Sì**, il teorema di Euler–Chebyshev copre anche i prezzi vicino al limite superiore, in aritmetica reale.
- Il cambio di obiettivo è motivato dal condizionamento in doppia precisione, non da una lacuna della teoria.
- L'iterazione effettivamente usata per c > 1/2 (Halley su ln(1−c)) ha un proprio teorema di convergenza monotona.
