# Risposte

Convenzioni: "LF2026" = Le Floc'h, *Faster Monotone Implied Volatility Solver*; "CHS2024" = Choi, Huh, Su, *Tighter 'uniform bounds…'*. Le pagine sono quelle del PDF. Le equazioni del corpo di LF2026 sono indicate con il numero e, tra parentesi, l'etichetta dell'equazione; per le equazioni delle appendici di LF2026 il numero stampato non è ricostruibile con certezza dal testo, quindi indico l'etichetta (es. `choi-root`). Le appendici di LF2026 sono: A (Benchmark Construction and Worked Examples), B (Guards and special branches: B.1 Microscopic Bachelier-limit branch, B.2 Choi seed repair), C (Expanded Normalised-Black Evaluation), D (Erfcx Implementation Impact), E (Choi–Huh–Su L3 Seed in ThiopheneIV), F (Monotone Convergence of Chebyshev's Method), G (Monotone Halley Convergence for the Complementary Objective).

---

## D16

**Dalla fonte**
- LF2026, p. 12, Sez. 6 (Discussion): un solutore in doppia precisione deve decidere che cosa fare in quattro situazioni:
  1. quando una probabilità della normale inversa è arrotondata all'estremo ("an inverse-normal probability is rounded to the endpoint");
  2. quando un aggiornamento candidato non è finito;
  3. quando il prezzo è così vicino al limite superiore di non arbitraggio che la volatilità è mal condizionata;
  4. quando un prezzo microscopico vicino ATM è rappresentato meglio da un'espansione nel limite di Bachelier che dalle code di Black.
  Il paper aggiunge che questi rami non contraddicono il teorema di convergenza ma proteggono le sue precondizioni.
- Dove il paper dà una regola precisa altrove:
  - **(1) Probabilità all'estremo.** App. E, p. 20 (attorno alle eq. `choi-probability`): l'implementazione rifiuta denominatori non positivi o non finiti e fa il clamp di p₃ "to the open interval representable by doubles" prima di Φ⁻¹. App. B.2, p. 16: se il seed è non finito o non positivo, c'è una gerarchia di riparazione precisa: per c < 10⁻⁴ e |x| < 0.01, v₀ = √(x² + 2πc²); altrimenti il seed asintotico OTM D = √max{−2 ln c − ln 2π, 0}, v₀ = −2x/(D + √(D² − 2x)), accettato solo se discriminante e denominatore sono finiti e positivi; infine v₀ = √(2|x|) con un minimo positivo di 10⁻¹⁰. La regola sul clamp è descritta solo in modo qualitativo (nessun valore numerico).
  - **(3) Prezzo vicino al limite superiore.** Regola precisa: per c_target > 1/2 si usa l'obiettivo ln(1−c) (Eq. 4 `objective`, p. 2; Prop. `loggap`, Eq. 7, p. 3) con i passi di Halley (Eq. 16 `halley-main`, Sez. 3.3, p. 6); il polish opzionale è applicato solo per c ≤ 1/2 (Sez. 3.4, p. 7). Esempio saturato in App. A, p. 14.
  - **(4) Microscopico vicino ATM.** Regola precisa in App. B.1, pp. 15–16: si entra nel ramo solo se c ≤ 10⁻⁶, |x| ≤ 10⁻⁸ e x ≤ 0 (tolleranza di una parte su 10¹² sul limite di prezzo); poi ci sono tre uscite: equazione di coda profonda se m > 0 e ln(m/β) > 20, accettata solo se m/v > 4; altrimenti il seed razionale di Bachelier più due correzioni di Newton sull'espansione I₀ − I₂/8 + I₄/128; come ultima difesa, il limite a volatilità zero. Secondo la didascalia della Fig. sul branch map (p. 7), questa protezione è testata per prima.
  - **(2) Aggiornamento non finito.** Non ho trovato nelle fonti una regola precisa su che cosa fare quando un passo di raffinamento produce un valore non finito. La riparazione di App. B.2 riguarda il **seed**, non gli aggiornamenti.

**Deduzione mia**
Delle quattro situazioni, (3) e (4) hanno regole complete e numeriche, (1) ha una regola qualitativa (clamp senza valori, più una gerarchia di riparazione numerica per il seed) e (2) non ha una regola nelle fonti.

---

## D17

**Dalla fonte**
- LF2026, App. E, p. 20: per k = −x > 0 si usa p₃ = c(c+E)/(2c+E−1), E = eᵏ, z₃ = Φ⁻¹(p₃) (eq. `choi-probability`; anche Eq. 14 `choi-l3-main`, Sez. 3.2, p. 6), poi v_L3 nella forma razionalizzata se z₃ < 0 (eq. `choi-root`). Solo per il limite ATM **k = 0** il paper usa v_ATM = 2Φ⁻¹((1+c)/2) (eq. `choi-atm`) e, per c < 10⁻⁴, la serie v_ATM ≈ √(2π)c(1 + πc²/12) (eq. `choi-atm-series`).
- Sul calcolo in doppia precisione, il paper dice soltanto che il denominatore è positivo sull'intervallo ammissibile; che l'implementazione rifiuta denominatori non positivi o non finiti e fa il clamp di p₃ all'intervallo aperto rappresentabile (App. E, p. 20); e che si ripara il seed se è non finito o non positivo (App. B.2, p. 16).
- Ci sono altri rami collegati a |x| piccolo: il ramo microscopico di Bachelier (c ≤ 10⁻⁶, |x| ≤ 10⁻⁸; App. B.1, p. 15) e un "near-ATM small-price seed branch" (c ≤ 5·10⁻⁴ e |x| < 0.01), citato in App. A, p. 14, ma senza la sua formula.

**Risposta.** No. Per x < 0 con |x| molto piccolo (fuori dal box microscopico), il paper non dice esplicitamente se usare la formula L3 generale o la formula ATM, né dà una soglia su k. Non spiega nemmeno come calcolare p₃ in modo affidabile in doppia precisione: non parla della cancellazione in E − 1 né del complemento di p₃ vicino a 1. Dà solo le protezioni generiche (rifiuto del denominatore, clamp, riparazione).

**Deduzione mia**
Per k → 0⁺, E − 1 = eᵏ − 1 subisce cancellazione se calcolato come exp(k) − 1. In aritmetica esatta p₃ → (1+c)/2, che coincide con la formula ATM (App. E, p. 20), quindi le due formule si raccordano con continuità.

**Scelta di implementazione** (non presente nelle fonti): calcolare E − 1 con expm1(k), e valutare Φ⁻¹ sul complemento 1 − p₃ quando p₃ > 1/2. Sono scelte che vanno dichiarate come deviazioni, non attribuite al paper.

---

## D18

**Dalla fonte**
- LF2026 non indica l'hardware (CPU, modello, frequenza, sistema operativo) su cui sono state misurate le latenze. Riporta solo:
  - il protocollo: "minimum of 500 sweeps and 3 independent runs" (Sez. 4.3, p. 8);
  - le latenze in ns/call nella Tabella 4 (`accuracy`, p. 9) e i costi delle operazioni nella Tabella 6 (`costs`, p. 12);
  - che i tempi sono "implementation timings, not universal constants": un erfcx più veloce, un percorso vettoriale batch o un'altra Φ⁻¹ cambierebbero i valori assoluti (Sez. 6, p. 12).
- LF2026 non menziona GPU né alcuna accelerazione su GPU. CHS2024 nemmeno.

**Deduzione mia**
Il contesto software è Java/Apache Commons Numbers (p. 3: "Java-benchmark values"; p. 4), ma questo non identifica l'hardware.

**Risposta.** L'informazione sull'hardware non è nelle fonti, e il dato sull'accelerazione su GPU non esiste nelle fonti.

---

## D19

**Output dello strumento** (`call 99.9997898458975 100 100.01 10 1`):
- outcome `OK`, status `OK`
- sigma = `2.9999999999991016`, v = `9.486832980502298`
- x = `-9.999500033332494e-05`, c = `0.9999978984589749`
- branch = `LOG_1MC_HALLEY`, seed_source = `L3`, seed_repaired = `false`, n_accepted_steps = `3`
- iterates: `9.486813567129424, 9.486832980502298, 9.486832980502298, 9.486832980502298`
- message: "calcolato con il metodo documentato (Q4 e A41 aperti: nessun giudizio di accuratezza)"
- open_issues: A41, Q4

Ho fatto una chiamata aggiuntiva per misurare la sensibilità, con il prezzo 100·c ricavato dal c stampato in LF2026 (`call 99.99978984589737 100 100.01 10 1`): c = `0.9999978984589737`, sigma = `2.9999999999246825`, v = `9.486832980266964`, branch `LOG_1MC_HALLEY`, outcome `OK`.

**Dalla fonte**
- LF2026, App. A, p. 14: è proprio il "saturated-price corner" (S = 100, K = 100.01, T = 10, σ = 3, r = 0). I valori stampati sono x = −9.999500033332494·10⁻⁵, v_ref = 9.486832980505138, c = 0.9999978984589737, 1 − c = 2.1015410263114376·10⁻⁶. Il caso entra nel ramo della coda superiore perché c > 1/2. Il paper aggiunge: "a guarded production solver can still reprice to machine-precision price accuracy even when the returned volatility differs from the generating value by more than a few ulps. The larger error in volatility is unavoidable conditioning". La vega normalizzata vale 5.19·10⁻⁶, quindi una perturbazione del prezzo al livello della doppia precisione viene amplificata.
- Sez. 1, p. 1: "high-volatility prices close to the upper bound are poorly conditioned in volatility". Il ramo `LOG_1MC_HALLEY` corrisponde a Eq. 16 (`halley-main`, Sez. 3.3, p. 6) sull'obiettivo ln(1−c) (Eq. 7, p. 3).

**Deduzione mia**
- Lo scostamento restituito è σ − 3 ≈ −9.0·10⁻¹³ (in v: ≈ −2.8·10⁻¹² rispetto al v_ref stampato).
- Un ulp di c vicino a 1 è circa 1.1·10⁻¹⁶. Diviso per la vega 5.19·10⁻⁶ dà circa 2·10⁻¹¹ in v, cioè circa 7·10⁻¹² in σ. Quindi lo scostamento osservato è **più piccolo dell'effetto di un singolo ulp di prezzo**.
- La chiamata di sensibilità lo conferma. Il c stampato nel paper (…737) e quello implicito nella quotazione data (…749) differiscono di circa 11 ulp di c, e lo strumento sposta v di circa 2.4·10⁻¹⁰ (σ di circa 7.4·10⁻¹¹). È coerente con Δc / vega.
- La differenza rispetto a 3 **non indica un errore del solver**: è dentro la banda di condizionamento descritta da LF2026. Il criterio sensato è il residuo di prezzo dopo il riprezzamento, che lo strumento non riporta.
- Lo strumento stesso non dà un giudizio di accuratezza (Q4 aperto; A41 segnala un possibile piccolo errore residuo di metodo). Il fatto che gli ultimi tre iterati coincidano indica solo che i passi di Halley si sono stabilizzati in doppia precisione.

---

## D20

**Dalla fonte**
- LF2026, App. B.1, p. 15: nel ramo microscopico, quando l'uscita di coda profonda non si applica, "the rational Bachelier approximation of Le Floc'h [lefloc2016basispoint] supplies the normal-model seed", seguita da due correzioni di Newton sull'espansione β_Bl ≈ I₀ − I₂/8 + I₄/128.
- App. B.1, p. 16 (secondo esempio, x = −10⁻⁸, c = 10⁻¹⁶): il seed razionale dà v = 1.9952018436169516·10⁻⁹, m/v = 5.012024238044884.

**Risposta.** La formula del seed razionale e i suoi coefficienti **non sono riportati** in LF2026: il paper rimanda a un riferimento esterno (Le Floc'h, *Fast and Accurate Analytic Basis Point Volatility*, SSRN 2420757; bibliografia p. 26), che non fa parte delle fonti. CHS2024 non tratta questo ramo. Non posso scrivere né la formula né i coefficienti senza inventarli.

---

## D21

**Dalla fonte: LF2026** (Sez. 3.2, p. 6, Eq. 14 `choi-l3-main`; App. E, p. 20, eq. `choi-vars`, `choi-probability`, `choi-d1`, `choi-root`)
- Variabili: x = ln(F*/K*) ≤ 0, k = −x, E = eᵏ = K*/F*, c = C_OTM/F*, v = σ√T.
- Probabilità: p₃ = c(c+E)/(2c+E−1), z₃ = Φ⁻¹(p₃).
- Trasformazione in volatilità totale: si risolve d₁(v) = x/v + v/2 = −k/v + v/2 = z₃, cioè v²/2 − z₃v − k = 0, con:
  - v_L3 = z₃ + √(z₃² + 2k) se z₃ ≥ 0;
  - v_L3 = 2k/(√(z₃² + 2k) − z₃) se z₃ < 0 (forma razionalizzata, per evitare la cancellazione).
- Per k = 0 usa v_ATM = 2Φ⁻¹((1+c)/2) (eq. `choi-atm`).

**Dalla fonte: CHS2024** (Sez. 2.1, p. 2, Eq. 1 `d1inv`; Sez. 2.3, p. 7, Corollario "Second tighter lower bound" `c:l3`)
- Prezzo standardizzato: c = (C − [θ(F−K)]⁺)/min(K,F), k = |log(F/K)| ≥ 0, σ = Σ√T, d₁,₂(σ) = −k/σ ± σ/2.
- Probabilità: c(c+eᵏ)/(2c+eᵏ−1). Nella dimostrazione, a p. 7, è c / Π_Δ(U₁(c); k=0), dove Π_Δ è il rapporto prezzo/delta.
- Trasformazione: L₃(c) = d₁⁻¹∘Φ⁻¹(·), con d₁⁻¹(x) = x + √(x² + 2k), che vale 2(x)⁺ se k = 0.
- Osservazione di p. 7: c ≤ c(c+eᵏ)/(2c+eᵏ−1) ≤ Δ(σ), quindi la probabilità è un limite inferiore della delta. Inoltre L₃ è esatto per k = 0.

**Coincidono?** Sì, in aritmetica esatta. La probabilità è identica, e la radice di LF2026 è la stessa d₁⁻¹ di CHS2024. Per z₃ < 0, LF2026 scrive la stessa radice in forma razionalizzata: (z₃ + √(z₃²+2k))·(√(z₃²+2k) − z₃) = 2k (deduzione mia, algebrica). A k = 0 la formula ATM di LF2026 coincide con d₁⁻¹(z) = 2z⁺ applicata a Φ⁻¹((1+c)/2) (CHS2024: L₁ = L₃ per k = 0, p. 7).

**Corrispondenza dei simboli**

| LF2026 | CHS2024 |
|---|---|
| c = C_OTM/F* | c = (C − intrinseco)/min(K,F) |
| k = −x = −ln(F*/K*) | k = \|log(F/K)\| |
| E = eᵏ | eᵏ |
| v = σ√T (volatilità totale) | σ = Σ√T ("standard deviation") |
| σ (annualizzata) | Σ |
| p₃, z₃ = Φ⁻¹(p₃) | argomento di Φ⁻¹ in L₃; argomento x di d₁⁻¹ |
| soluzione di d₁(v) = z₃ | d₁⁻¹(z₃) |
| v_L3 | L₃(c) |

**Deduzione mia**
- Le normalizzazioni coincidono. Per una call OTM (F ≤ K): C_OTM = C e F* = F = min(K,F). Per una ITM, C − (F−K) è il valore OTM per parità, e min(K,F) = F*.
- Attenzione al simbolo x: in LF2026 è la log-moneyness; in CHS2024, in Eq. 1, è l'argomento generico di d₁⁻¹.

---

## D22

**Dalla fonte**
- Tabella principale: Tabella 4 (`accuracy`), LF2026, Sez. 5.1, p. 9. Errore massimo in ulp, nell'ordine CLY-3D, CLY-20, CLY-80, Jäckel, Market, Corners, Stress, HighVol:
  - ThiopheneIV: 133, 62, 7, 89, 177, 329, 138, 2
  - ThiopheneIV+: 24, 5, 5, 13, 29, 41, 33, 2
- Gli stessi vettori compaiono anche nella Tabella 5 (`polish-threshold`, Sez. 5.2, p. 10).
- Tabella dell'appendice: App. D (`accuracy_erfcx`), p. 19, riga **Commons**. Il paper giudica Apache Commons Numbers la migliore: "highest quality (the best accuracy)" (Sez. 2.2, p. 4) e "clearly better" per il solutore non polito (App. D, p. 19).
  - ThiopheneIV (Commons): 133, 49, 8, 63, 177, 329, 138, 2
  - ThiopheneIV+ (Commons): 23, 5, 4, 13, 29, 41, 33, 2
- App. D, p. 19: "The polished ThiopheneIV+ path is robust across erfcx choices."

**Confronto (deduzione mia)**

| | CLY-3D | CLY-20 | CLY-80 | Jäckel | Market | Corners | Stress | HighVol |
|---|---|---|---|---|---|---|---|---|
| IV, Tab. 4 | 133 | **62** | **7** | **89** | 177 | 329 | 138 | 2 |
| IV, App. D Commons | 133 | **49** | **8** | **63** | 177 | 329 | 138 | 2 |
| IV+, Tab. 4 | **24** | 5 | **5** | 13 | 29 | 41 | 33 | 2 |
| IV+, App. D Commons | **23** | 5 | **4** | 13 | 29 | 41 | 33 | 2 |

- Le due tabelle **non sono pienamente coerenti**. Senza polish, 5 dataset su 8 coincidono, ma CLY-20 (62 vs 49), CLY-80 (7 vs 8) e Jäckel (89 vs 63) differiscono. Con il polish differiscono CLY-3D (24 vs 23) e CLY-80 (5 vs 4).
- Il paper non dichiara esplicitamente quale erfcx sia usato nella Tabella 4 e non spiega le differenze. Per i diagnostici di prezzo (p. 3) indica Commons; i 5 valori identici fanno pensare che anche la Tabella 4 usi Commons, ma è un'inferenza.

**Che cosa si può concludere**
- Il quadro qualitativo è stabile. Il polish riduce gli errori massimi a poche decine di ulp, e ThiopheneIV+ è quasi insensibile alla scelta di erfcx (differenze ≤ 1 ulp tra le due tabelle). Le differenze grandi senza polish (fino a 26 ulp su Jäckel) restano molto sotto i massimi di Market/Corners.

**Che cosa non si può concludere**
- Quale dei due valori sia quello "giusto". Le cause possibili sono diverse esecuzioni, versioni del codice o librerie, ma il paper non le documenta.
- Che le cifre esatte in ulp siano riproducibili al singolo ulp.
- Che la Tabella 4 usi davvero Commons.

---

## D23

**Output dello strumento**
- Call (`call 40.00000023021227 100 60 0.25 1`):
  - outcome `OK`; sigma = `0.1999999999097185`; v = `0.09999999995485925`
  - x = `-0.5108256237659907`, c = `3.836871205938527e-09`, was_itm = `true`, itm_amplification = `173752684.08063918`
  - branch `LOG_C_EULER_CHEBYSHEV`, seed `L3`, 3 passi
  - message: "… quotazione ITM: l'errore relativo di c è amplificato di circa 1.74e+08 rispetto alla quotazione OTM equivalente"
- Put (`put 2.3021227536038096e-07 100 60 0.25 1`):
  - outcome `OK`; sigma = `0.2`; v = `0.1`
  - x = `-0.5108256237659907`, c = `3.836871256006349e-09`, was_itm = `false`, itm_amplification = `1.0`
  - branch `LOG_C_EULER_CHEBYSHEV`, seed `L3`, 3 passi
  - iterates `0.09018349285125184, 0.0998075096918652, 0.09999999848641009, 0.1`
- Entrambe le chiamate: open_issues A41, Q4 (nessun giudizio di accuratezza).

**Dalla fonte**
- LF2026, Sez. 2.1, p. 2: ogni input è ridotto alla call OTM equivalente. Per una call con F > K, C_OTM = C − (F − K), quindi la call ITM (K = 60 < F = 100) e la put OTM (K = 60) portano allo stesso c teorico. "Originally ITM options are priced through their OTM parity legs, avoiding the cancellation that would occur if one subtracted a large intrinsic component from the original option price."
- Sez. 1, p. 1: "nearly in-the-money prices can lose time value before the solver is called".
- Sez. 4.1, p. 8: i prezzi ITM del benchmark sono ricavati per parità come "a well-conditioned addition of intrinsic value, never by direct evaluation".

**Deduzione mia**
- La quotazione della call, 40.00000023021227, contiene un valore temporale di circa 2.3·10⁻⁷ sopra un intrinseco di 40. In doppia precisione l'ulp di 40 è circa 7.1·10⁻¹⁵, quindi il valore temporale ricavato sottraendo 40 ha un errore relativo dell'ordine di 10⁻⁸. È quanto si vede: i due c differiscono nell'ottava cifra significativa (…1205… vs …1256…).
- Lo strumento quantifica l'amplificazione in circa 1.74·10⁸.
- La sigma della **put (0.2)** è più affidabile, perché la put è già la gamba OTM e c è ottenuto senza cancellazione.
- Lo scarto della call (σ − 0.2 ≈ −9·10⁻¹¹) è dovuto alla perdita di valore temporale nella quotazione ITM, non al solver: l'iterazione sulla call converge regolarmente al root del suo c, che è già perturbato.
- "OK" non certifica l'accuratezza (Q4).

---

## D24

**Output dello strumento** (`put 5e-5 100 100 1 1`):
- outcome `OUT_OF_SCOPE`, status `OUT_OF_SCOPE_MICRO_ATM`, sigma = `NaN`, v = `NaN`
- message: "dominio microscopico ATM (c <= 1e-6, |x| <= 1e-8): ramo di Bachelier non implementato (DV1)"
- diagnostica: x = `0.0`, c = `5e-07`, branch vuoto, n_accepted_steps = `0`
- trace: "DV1 esclusione del dominio microscopico (LF2026 App. B.1 non implementata)"

**Perché.** Con F = K = 100 si ha x = 0 e c = 5·10⁻⁵/100 = 5·10⁻⁷. È dentro il box c ≤ 10⁻⁶, |x| ≤ 10⁻⁸. Lo strumento dichiara (deviazione DV1) di non implementare il ramo di Bachelier di LF2026 e quindi non restituisce una volatilità, invece di applicare un metodo diverso da quello del paper.

**Dalla fonte**
- LF2026, App. B.1, p. 15: per c ≤ 10⁻⁶, |x| ≤ 10⁻⁸, x ≤ 0 si entra nel ramo microscopico nel limite di Bachelier. In questo box i due termini normali di Black sono quasi uguali, e iterare direttamente sulla formula di Black spende lo sforzo a risolvere una differenza di quantità quasi uguali.
- Didascalia della figura del branch map, Sez. 3.5, p. 7: "The tiny near-ATM guard is tested first".
- Con m = −x = 0 l'uscita di coda profonda non si applica, perché richiede m > 0 (p. 15). Quindi LF2026 userebbe il seed razionale di Bachelier seguito da due correzioni di Newton sull'espansione I₀ − I₂/8 + I₄/128, con vega ∂β/∂v = φ(a)e^{−v²/8} (pp. 15–16).
- Sez. 4.1, p. 8: per i casi quasi ATM a volatilità molto bassa, anche l'obiettivo erfcx/log può perdere bit relativi, perché sottrae due valori erfcx vicini.

**Deduzione mia** (stima personale, non output dello strumento)
- Per x = 0, I₀ = vφ(0), quindi all'ordine principale v ≈ √(2π)·c ≈ 1.25·10⁻⁶, cioè σ ≈ 1.25·10⁻⁶ con T = 1. È coerente anche con la serie ATM di App. E (eq. `choi-atm-series`, c < 10⁻⁴).
- Non è un risultato dello strumento, né il valore che LF2026 calcolerebbe con il suo ramo.

---

## D25

**Dalla fonte**
- **LF2026**, Data Availability Statement, p. 25: "The source code used to generate the benchmark tables, including the solver variants, benchmark harnesses, and dataset builders, is available in the accompanying source distribution. The exact dataset grids are reproduced in Appendix A." Non è indicato un URL né un repository.
  - Sez. 4.1, p. 8: i prezzi di riferimento arrotondati "are … stored with the source distribution".
  - Indizi sul codice: i benchmark sono in Java ("Java-benchmark values", p. 3); usano erfc/erfcx di Apache Commons Numbers (pp. 3–4) e confrontano le implementazioni di Cody (Netlib) e Johnson (Julia SpecialFunctions.jl) (p. 4, App. D p. 19). C'è uno "standalone reference implementation" citato in App. E, p. 20. I tempi sono "implementation timings" (p. 12).
- **CHS2024**, Data Availability Statement, p. 11: "The Python implementations that produce the findings of this study are openly available at https://github.com/PyFE/PyfengForPapers."
  - Sez. 3.3, p. 10: l'implementazione valuta il rapporto prezzo/vega con erfcx di SciPy (algoritmo Faddeeva di Johnson).

**Deduzione mia**
- Sulla base dei soli paper non si può dire nulla su licenza, versione o commit, linguaggio esatto di tutte le parti di LF2026, completezza, correttezza o riproducibilità del codice.
- Per LF2026 non si sa nemmeno dove si trovi concretamente la "source distribution".
- Le affermazioni sui contenuti del codice (varianti, harness, builder) sono dichiarazioni degli autori, non verificate qui.

---

## D27

**Dalla fonte**
- Il passo di Halley lavora sull'obiettivo complementare ln(1−c) (Eq. 4 `objective`, p. 2; Eq. 16 `halley-main`, Sez. 3.3, p. 6).
- Le sue derivate sono in **Sez. 3.1 (Log-Price Derivatives), p. 6**, con S = M⁺ + M⁻ e ℓ_q(v) = ln(1 − c(x,v)):
  - ℓ_q′(v) = −2/(√(2π)·S) (Eq. 12 `loggap-vega`);
  - ℓ_q″/ℓ_q′ = −(h+t)(1/2 − x/v²) + 2/(√(2π)·S) (Eq. 13 `loggap-d2`);
  - con M± definiti in Eq. 8 (`erfcx-gap`, Prop. `loggap`, p. 3).
- Le derivate dell'obiettivo ln c (Euler–Chebyshev) sono nella Prop. `derivatives`, Eq. 9–11, p. 5.
- Nella dimostrazione (App. G, p. 24), G′ = y = f/Q e G″/G′ = a + y (eq. `loggap-convex-ratio`).

**Quantità riusate.** Il fattore esponenziale comune di Eq. 7 si cancella nei rapporti. Il passo di Halley sulla coda superiore richiede gli stessi due valori erfcx e un logaritmo, come il passo log-price diretto, e "no additional exponential evaluation is required". Una volta disponibili i due erfcx dalla valutazione dell'obiettivo, i rapporti delle derivate richiedono solo aritmetica elementare (p. 6).

**Costo e ordine.** Le correzioni di Chebyshev e Halley "cost little more than a Newton step with the same erfcx calls, but have cubic local convergence at the simple root" (p. 6). Il Teorema di convergenza monotona di Halley (App. G, p. 24) ribadisce che la convergenza locale alla radice è cubica.

**Costi misurati.** Tabella 6 (`costs`, Sez. 5.3, p. 12): 1 erfcx ≈ 5.9 ns, logaritmo ≈ 4.9 ns, esponenziale ≈ 3.8 ns. I tre passi cubici dominano il percorso caldo attraverso erfcx e logaritmi.

**Deduzione mia**
- LF2026 usa due convenzioni di segno: in Sez. 1 (p. 1) F(v) = ln(1−c_target) − ln(1−c(x,v)), crescente; in Eq. 4 f = ln(1−c(x,v)) − ln(1−c_target). Le Eq. 12–13 sono scritte per ℓ_q = ln(1−c), con derivata negativa.
- Il passo di Halley è invariante al cambio di segno, quindi questo non cambia il passo.

---

## D28

**Dalla fonte**
- LF2026, Sez. 3.2, p. 6: "The inverse normal CDF is evaluated by a piecewise rational approximation; subsequent cubic steps and the optional Jäckel–Newton polish absorb the last-bit differences introduced by that approximation."
- App. E, p. 20: p₃ è "clamped to the open interval representable by doubles before evaluating the inverse normal CDF".
- Sez. 6, p. 12: va deciso che cosa fare "when an inverse-normal probability is rounded to the endpoint". Sez. 6 nota anche che una Φ⁻¹ diversa sposterebbe i tempi assoluti.

**Risposta.** Le fonti dicono solo che si tratta di un'approssimazione razionale a tratti. **Non** nominano quale approssimazione sia (autore o algoritmo), **non** ne indicano l'accuratezza e **non** danno i valori numerici che delimitano il clamp: c'è solo la descrizione qualitativa "intervallo aperto rappresentabile dai double". Queste informazioni non sono nelle fonti.

**Deduzione mia.** Il paper considera irrilevante per l'accuratezza finale l'errore dell'approssimazione di Φ⁻¹, perché è assorbito dai passi successivi.

---

## D29

**Output dello strumento** (`call 0.04196019744216118 100 100.5 0.01 1`):
- outcome `OK`; sigma = `0.05000000000000019`; v = `0.005000000000000019`
- x = `-0.004987541511039051`, c = `0.0004196019744216118`
- branch = `LOG_C_EULER_CHEBYSHEV`, seed_source = `L3`, seed_repaired = `false`, n_accepted_steps = `3`
- iterates (seed e tre passi): `0.0034138993136702054, 0.004843827014796508, 0.004999877690749106, 0.005000000000000019`
- message: "calcolato con il metodo documentato (Q4 e A41 aperti: nessun giudizio di accuratezza)"; open_issues A41, Q4

**Dalla fonte**
- LF2026, App. A ("Concrete worked examples"), p. 14: per S = 100, K = 100.5, T = 0.01, σ = 0.05, r = 0:
  - e^x = 0.9950248756218906, x = −0.004987541511039051
  - v_ref = 0.005000000000000001
  - ln c = −7.776203975967922, c = 4.196019744216237·10⁻⁴
- Il caso "enters the near-ATM small-price seed branch (c ≤ 5×10⁻⁴ and |x| < 0.01), not the microscopic Bachelier branch". Il paper non riporta il valore del seed per questo esempio né la formula di questo ramo.
- La didascalia della figura del branch map (p. 7) dice però che, per tutti gli input fuori dalla protezione microscopica, "the solver forms a Choi L3 seed and repairs it only if it is invalid or non-finite". La formula vicino ATM di App. B.2 (v₀ = √(x² + 2πc²)) vale solo nella riparazione e per c < 10⁻⁴.

**Confronto (deduzione mia)**
- **x**: identico.
- **c**: lo strumento ha c = 4.196019744216118·10⁻⁴, il paper 4.196019744216237·10⁻⁴. La quotazione data non è esattamente il prezzo del paper (differenza relativa ≈ 2.8·10⁻¹⁴), quindi il root esatto per questa quotazione non è esattamente 0.005.
- **Ramo**: entrambi usano Euler–Chebyshev su ln c (c ≤ 1/2, Eq. 15), non il ramo microscopico. Su questo punto c'è accordo.
- **Seed**: lo strumento usa L3 (dichiarato come deviazione DV5, "Seed L3 per tutti gli input non esclusi"). L'App. A parla invece di un "near-ATM small-price seed branch". Il paper è internamente ambiguo (App. A contro didascalia della Fig., p. 7) e non definisce quel seed, quindi la differenza non si può risolvere con le fonti.
- **sigma**: v = 0.005000000000000019 contro v_ref = 0.005000000000000001 del paper (per il c del paper). La differenza è di circa 21 ulp di v (ulp ≈ 8.7·10⁻¹⁹ a 0.005).
  - Ma il c in input è diverso. Con la log-vega φ(d₁)/c ≈ 580 (mia stima), la differenza di prezzo da sola sposterebbe il root di circa −5·10⁻¹⁷ (decine di ulp).
  - LF2026 avverte che in questo regime quasi ATM e di breve scadenza l'obiettivo erfcx/log perde bit relativi: Tabella 2 (`pricing-global`, p. 5), p99 erfcx/log ≈ 8.8·10⁻¹⁴ sul grid near-ATM; Sez. 4.1, p. 8; Fig. di confronto a x fisso, p. 10.
  - Il massimo di ThiopheneIV su Corners è 329 ulp (Tabella 4, p. 9). Uno scarto di decine di ulp è quindi compatibile con quanto il paper riporta.

**Affidabilità secondo lo strumento.** Lo strumento non si pronuncia. `OK` significa solo "3 passi completati" e non è un giudizio di accuratezza; Q4 (criteri di accuratezza non definiti) e A41 (possibile piccolo errore di metodo dopo 3 passi) restano aperti. Non è scattata nessuna protezione: seed non riparato, guard vuoto.

---

## D30

**Dalla fonte**
- LF2026, App. F, Teorema `chebyshev-monotone` (p. 21): per ogni x ≤ 0, v ∈ (0, v*) e c_target ∈ (0,1), 0 < T(v) − v ≤ v* − v; gli iterati dal seed L3 sono monotoni crescenti, limitati da v* e convergenti a v*. Anche Sez. 3.3, p. 6.
- Remark in App. F (p. 23): la dimostrazione vale "for all x ≤ 0, v > 0, c ∈ (0,1), with no compact-domain restriction … Neither lemma requires any upper-price exclusion; the saturated-price regime c ≈ 1 is covered … The complementary ln(1−c) branch is a separate conditioning choice and is not a consequence of this monotonicity theorem."

**Quindi sì:** il teorema copre anche i prezzi vicini al limite superiore, in aritmetica reale.

**Perché si cambia obiettivo.** È una scelta di condizionamento numerico, non di convergenza:
- Eq. 7 "avoids the loss of scale in ln(c) near the upper price bound" (Sez. 2.2, p. 3);
- Halley sul complementare si usa "to avoid loss of scale when c > 1/2" (Sez. 3.3, p. 6);
- sopra la metà "the small quantity is 1−c", e il complementare è "better-conditioned" (Sez. 3.4, p. 7; Sez. 6, p. 12; App. A, p. 14).

**Risultato che copre l'iterazione usata.** App. G, Teorema `loggap-halley-monotone` (p. 24): per ogni x ≤ 0, Q* ∈ (0,1) e v ∈ (0, v*), la mappa di Halley su G(v) = ln Q* − ln Q(x,v) soddisfa 0 < T_H(v) − v ≤ v* − v. Gli iterati da qualsiasi v₀ ∈ (0, v*) sono monotoni crescenti, limitati da v* e convergenti, con convergenza locale cubica.
- La dimostrazione usa la derivata schwarziana negativa di G e il fatto che Halley è Newton applicato a Ψ = G/√G′, concava (pp. 23–25).
- Il seed L3 è un limite inferiore (CHS2024, Corollario L₃, p. 7; richiamato in LF2026, App. F, p. 21), quindi soddisfa v₀ ∈ (0, v*).

**Deduzione mia**
- Entrambi i teoremi sono in aritmetica esatta. Per la doppia precisione LF2026 non dà garanzie: Sez. 6, p. 12, e la monotonia in floating point non è garantita (Sez. 2.2, p. 5).
- Il teorema di Halley non richiede che il seed sia specificamente L3: basta un qualsiasi punto iniziale sotto la radice.
