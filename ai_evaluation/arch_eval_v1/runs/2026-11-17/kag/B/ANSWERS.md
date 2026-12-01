# Risposte

Convenzioni: "LF2026" = Le Floc'h, *Faster Monotone Implied Volatility Solver* (v3); "CHS2024" = Choi, Huh, Su (arXiv v2). Le pagine sono pagine del PDF. Dove un numero di equazione non compare esplicitamente nel testo citato ma è ricavato dalla sequenza delle equazioni numerate, lo segnalo come "(numerazione dedotta)".

## D16

**Dalla fonte**
- LF2026, p. 12, §6 (Discussion): in doppia precisione il solver "has to decide what to do" in quattro situazioni:
  1. quando una probabilità della normale inversa è arrotondata all'estremo ("rounded to the endpoint");
  2. quando un aggiornamento candidato non è finito;
  3. quando il prezzo è così vicino al limite superiore di non arbitraggio che la volatilità è mal condizionata;
  4. quando un prezzo microscopico vicino all'ATM è rappresentato meglio da un'espansione al limite di Bachelier che dalle code di Black.
  Il paper aggiunge che questi rami non contraddicono il teorema di convergenza, ma ne proteggono le precondizioni.
- Dove il paper descrive altrove una regola:
  - **(1) probabilità all'estremo.** LF2026, p. 20, App. E (dopo l'eq. (A2)): l'implementazione rifiuta denominatori non positivi o non finiti e fa il clamp di p₃ "to the open interval representable by doubles" prima di valutare Φ⁻¹. LF2026, p. 16, App. B.2 ("Choi seed repair"): se il seed è non finito o non positivo dopo il calcolo della probabilità c'è una gerarchia esplicita. Se c < 10⁻⁴ e |x| < 0.01, v₀ = √(x² + 2πc²). Altrimenti si usa il seed asintotico OTM D = √max{−2 ln c − ln 2π, 0}, v₀ = −2x/(D + √(D² − 2x)), accettato solo con discriminante e denominatore finiti e positivi. In ultima istanza v₀ = √(2|x|), con il pavimento 10⁻¹⁰. L'esempio avverso indicato è x ≃ −720, c = nextUp(0). Il paper dice anche che questa via non viene mai raggiunta nel benchmark.
  - **(3) prezzi vicini al limite superiore.** LF2026, p. 2, §2.2, eq. (4): per c_target > 1/2 l'obiettivo diventa ln(1−c), con passi di Halley (p. 7, §3.3, eq. (16)). P. 3, Prop. 2: questo "avoids the loss of scale in ln(c) near the upper price bound". La soglia 1/2 è quindi una regola precisa.
  - **(4) prezzi microscopici vicino all'ATM.** LF2026, p. 15, App. B.1: il ramo si attiva per c ≤ 10⁻⁶, |x| ≤ 10⁻⁸ e x ≤ 0, con una tolleranza di una parte su 10¹² sul taglio del prezzo. Ha tre uscite:
    - coda profonda se m > 0 e ln(m/β) > 20, accettata solo se m/v > 4;
    - altrimenti il seed di Bachelier razionale più due correzioni di Newton;
    - un limite di volatilità zero puramente difensivo.
    Secondo p. 7, §3.5 e la didascalia della Fig. 3, questo controllo è il primo a essere eseguito.
  - **(2) aggiornamento non finito.** P. 7, §3.5 rinvia a un'appendice sulle protezioni ("Appendix sec:guards_and_branches"). Nei passaggi che ho consultato non ho trovato una regola precisa per l'aggiornamento non finito durante i passi; la regola esplicita sulla non finitezza riguarda il **seed** (App. B.2 e App. E, p. 20: "If any of these steps produces a non-finite or non-positive seed, ThiopheneIV falls back to the same asymptotic safeguard").

**Deduzione mia**
- Il paper dà regole precise per (3) e (4), e per (1) in forma qualitativa: dice che c'è un clamp all'intervallo aperto rappresentabile, ma non riporta i valori numerici. Per (2), sul passo di raffinamento, la regola non risulta dalle parti che ho consultato.

**Scelta di implementazione**: non pertinente.

## D17

**Dalla fonte**
- Formula del seed: per x ≤ 0, k = −x, E = e^k. Per k > 0 si usa p₃ = c(c+E)/(2c+E−1), z₃ = Φ⁻¹(p₃) (LF2026 p. 20, App. E, eq. (A2); p. 6, §3.2, eq. (14)). Poi si risolve d₁(v) = z₃ con la radice razionalizzata 2k/(√(z₃²+2k) − z₃) quando z₃ < 0 (p. 20, App. E).
- Per k = 0 (ATM): v_ATM = 2Φ⁻¹((1+c)/2) (eq. (A5)). Per c < 10⁻⁴ si usa la serie v_ATM ≈ √(2π) c (1 + πc²/12) (eq. (A6), p. 20).
- Affidabilità in doppia precisione: il paper dice soltanto che il denominatore è positivo sull'intervallo OTM ammissibile, che l'implementazione rifiuta denominatori non positivi o non finiti e che fa il clamp di p₃ all'intervallo aperto rappresentabile prima di Φ⁻¹ (p. 20, App. E).
- Casi limite: se il seed è non finito o non positivo, interviene la riparazione (p. 16, App. B.2). Il primo ramo di riparazione è proprio per c < 10⁻⁴ e |x| < 0.01. Se c ≤ 10⁻⁶ e |x| ≤ 10⁻⁸, si entra invece nel ramo di Bachelier (p. 15, App. B.1).

**Deduzione mia**
- Il paper **non** indica una formula specifica del seed per "x negativo ma piccolo in modulo" diversa dalla (A2). Si passa alla (A5)/(A6) solo al limite k = 0.
- Il paper **non** descrive come calcolare in modo stabile E − 1 = e^k − 1 per k molto piccolo, né soglie su |x| per una forma alternativa di p₃ (per esempio con expm1). Questa informazione non è nelle fonti.
- Per k → 0 il denominatore 2c + E − 1 contiene E − 1, che soffre di cancellazione se E viene calcolato prima come e^k. Questa è una mia osservazione, non un'affermazione del paper.

**Scelta di implementazione**
- Una forma algebricamente equivalente, per esempio con expm1(k) al posto di E − 1, sarebbe una scelta di implementazione non documentata in LF2026. La documentazione dello strumento T1 dichiara come deviazioni proprie (DV2–DV4) "forme algebricamente equivalenti della probabilità del seed", l'uso del complemento per p₃ > 1/2 e un clamp esplicito. Si tratta però di documentazione dello strumento, non del paper.

## D18

**Dalla fonte**
- Le latenze (ns/call) sono nella tabella principale di accuratezza e latenza (`tab:accuracy`), LF2026 p. 9, sottosezione "Accuracy and Timing". ThiopheneIV impiega 164–177 ns/call, ThiopheneIV+ 201–226 e Jäckel 204–263.
- LF2026 p. 3, §2.2: i valori del benchmark sono "Java-benchmark values". Le implementazioni di erfc/erfcx citate sono quelle di Apache Commons Numbers.
- LF2026 p. 12, §6: "The benchmark timings are implementation timings, not universal constants". Un erfcx più veloce, un percorso batch vettorizzato o un'altra Φ⁻¹ sposterebbero i numeri assoluti.

**Non nelle fonti**
- Non ho trovato nelle fonti l'hardware (CPU, modello, frequenza, sistema) su cui sono state misurate le latenze.
- Non ho trovato alcun risultato su GPU né alcuna accelerazione di ThiopheneIV su GPU. Nelle parti che ho consultato il paper non riporta un'accelerazione GPU. Il passaggio sui tempi (p. 12) parla solo, in modo ipotetico, di un "vectorised batch path", non di GPU.

**Deduzione mia**: la domanda presuppone un dato (l'accelerazione su GPU) che nelle fonti consultate non compare; non lo invento.

## D19

**Output dello strumento** (`call 99.9997898458975 100 100.01 10 1`), riportato esattamente:
- outcome `OK`, status `OK`, sigma `2.9999999999991016`, v `9.486832980502298`
- message: "calcolato con il metodo documentato (Q4 e A41 aperti: nessun giudizio di accuratezza)"
- diagnostics:
  - x `-9.999500033332494e-05`, c `0.9999978984589749`
  - was_itm `false`, itm_amplification `1.0`
  - branch `LOG_1MC_HALLEY`, seed_source `L3`, seed_repaired `false`
  - n_accepted_steps `3`, guard `""`, v_last_accepted `9.486832980502298`
- iterates: `[9.486813567129424, 9.486832980502298, 9.486832980502298, 9.486832980502298]`
- open_issues: `A41`, `Q4`

**Ramo usato**: `LOG_1MC_HALLEY`, cioè passi di Halley sull'obiettivo ln(1−c), perché c > 1/2. Il seed è L3.

**Dalla fonte**
- Per c_target > 1/2 l'obiettivo è ln(1−c) (LF2026 p. 2, §2.2, eq. (4)). Il passo è quello di Halley (p. 7, §3.3, eq. (16)). La convergenza monotona è data dal Theorem A2 (p. 24, App. G).
- I prezzi ad alta volatilità vicini al limite superiore "are poorly conditioned in volatility" (p. 1, §1). Tra le decisioni ingegneristiche c'è il caso del prezzo "so close to the no-arbitrage upper bound that volatility is poorly conditioned" (p. 12, §6).
- L'accuratezza del paper è misurata in ulp della volatilità totale di riferimento, a partire da prezzi multiprecisione arrotondati a double (p. 9). Il dataset HighVol è filtrato a c < 0.95 (p. 8).

**Deduzione mia**
- c ≈ 1 − 2.1·10⁻⁶ è vicinissimo al limite superiore c = 1, fuori dal campo coperto dal benchmark HighVol (c < 0.95).
- La sensibilità di v rispetto a c è 1/vega. La mia stima è φ(d₁) con d₁ = x/v + v/2 ≈ 4.74, quindi dell'ordine di 5·10⁻⁶. Un errore di arrotondamento di circa un ulp di c vicino a 1 (≈1.1·10⁻¹⁶) può allora spostare v di circa 2·10⁻¹¹, cioè σ di circa 7·10⁻¹².
- La differenza osservata, |σ − 3| ≈ 9·10⁻¹³, è sotto questa soglia. Gli iterati sono stabili dal primo passo e salgono dal seed (sotto la radice, come previsto).
- La differenza rispetto a 3 è quindi compatibile con il malcondizionamento del problema e con l'arrotondamento del prezzo in ingresso. Non indica di per sé un errore del solver.
- Lo strumento non dà però un giudizio di accuratezza (Q4 aperto), e A41 segnala un possibile piccolo errore di metodo residuo. La conclusione si basa sulla mia stima di condizionamento, non su un'affermazione dello strumento.

## D20

**Dalla fonte**
- LF2026 p. 15, App. B.1: nel ramo microscopico, quando la coda profonda non è accettata, "the rational Bachelier approximation of Le Floc'h [lefloc2016basispoint] supplies the normal-model seed", seguita da due correzioni di Newton sull'espansione β_Bl ≈ I₀ − I₂/8 + I₄/128.
- P. 15: il seed razionale copre i regimi ATM e di transizione.
- P. 16: per x = −10⁻⁸, c = 10⁻¹⁶ (transizione, ln(m/β) = 18.42 < 20) il seed razionale dà v = 1.9952018436169516·10⁻⁹ e m/v = 5.012024238044884.

**Non nelle fonti**
- LF2026 non scrive la formula del seed razionale né i suoi coefficienti: rimanda soltanto al riferimento [lefloc2016basispoint]. Non posso quindi riportarli, e non li ricostruisco dalla memoria.

## D21

**Dalla fonte, LF2026**
- p. 20, App. E, eq. (A1)–(A2); p. 6, §3.2, eq. (14).
- Variabili: x = ln(F*/K*) ≤ 0, k = −x, E = e^k = K*/F*, c = C_OTM/F*.
- Probabilità: p₃ = c(c+E)/(2c+E−1), z₃ = Φ⁻¹(p₃).
- Trasformazione: si risolve d₁(v) = x/v + v/2 = −k/v + v/2 = z₃. Il risultato è v_L3 = z₃ + √(z₃²+2k) se z₃ ≥ 0, oppure 2k/(√(z₃²+2k) − z₃) se z₃ < 0. Questa è la forma razionalizzata della stessa radice (eq. (A3)–(A4), numerazione dedotta).
- Il caso ATM è trattato con le eq. (A5)–(A6).

**Dalla fonte, CHS2024**
- p. 7, §2.3, Corollario "Second tighter lower bound" (Corollary 5.2 secondo la numerazione dell'indice): L₃(c) = d₁⁻¹ ∘ Φ⁻¹( c(c+e^k)/(2c+e^k−1) ).
- Nella dimostrazione l'argomento è c/Δ̄(U₁(c); k=0), dove Δ̄(U₁(c);k=0) = (2c+e^k−1)/(c+e^k).
- d₁⁻¹(x) = x + √(x²+2k) (p. 2, §2.1, eq. `d1inv`), con d₁(σ) = −k/σ + σ/2, k = |log(F/K)|, σ = Σ√T.
- Il prezzo standardizzato è c = (C − [θ(F−K)]⁺)/min(K,F).
- p. 7, Remark 5.4: c ≤ c(c+e^k)/(2c+e^k−1) ≤ Δ(σ), cioè la probabilità è un limite inferiore del delta.

**Corrispondenza dei simboli**

| LF2026 | CHS2024 |
|---|---|
| c = C_OTM/F* | c = (C − intrinseco)/min(K,F) (prezzo OTM normalizzato; stessa grandezza) |
| k = −x | k = \|log(F/K)\| |
| E = e^k | e^k |
| p₃ | c(c+e^k)/(2c+e^k−1) = c/Δ̄(U₁(c);k=0) |
| z₃ = Φ⁻¹(p₃) | argomento di d₁⁻¹ |
| v (volatilità totale) | σ (deviazione standard Σ√T) |
| v_L3 | L₃(c) |

**Deduzione mia**
- Le due costruzioni coincidono algebricamente: stessa probabilità, stessa inversione di d₁, stessa radice positiva.
- Le differenze sono solo numeriche e di implementazione in LF2026: forma razionalizzata per z₃ < 0, controllo del denominatore, clamp di p₃ e ramo ATM con la serie per c < 10⁻⁴ (p. 20).
- Per k = 0 CHS dà d₁⁻¹(x) = 2(x)⁺ e L₃ esatto (Remark, p. 7). Questo è coerente con v_ATM = 2Φ⁻¹((1+c)/2) di LF2026, eq. (A5).

## D22

**Dalla fonte**
- Tabella principale `tab:accuracy`, LF2026 p. 9 (sottosezione "Accuracy and Timing"). Valori in ulp della volatilità totale di riferimento, ordine CLY-3D, CLY-20, CLY-80, Jäckel, Market, Corners, Stress, HighVol:
  - ThiopheneIV: 133, 62, 7, 89, 177, 329, 138, 2
  - ThiopheneIV+: 24, 5, 5, 13, 29, 41, 33, 2
- Tabella `tab:accuracy_erfcx`, LF2026 p. 19, App. D ("Erfcx Implementation Impact"). Il paper giudica migliore Apache Commons per il solver non lucidato ("The unpolished fast solver is where Apache Commons implementation is clearly better"). Riga Commons:
  - ThiopheneIV: 133, 49, 8, 63, 177, 329, 138, 2
  - ThiopheneIV+: 23, 5, 4, 13, 29, 41, 33, 2
- P. 19: il percorso lucidato "is robust across erfcx choices".
- P. 9: ThiopheneIV è più veloce di Jäckel "in this run". I casi lucidati possono spostarsi di qualche ulp in un verso o nell'altro.

**Deduzione mia**

Confronto fra le due tabelle:

| Dataset | ThiopheneIV (principale / App. D) | ThiopheneIV+ (principale / App. D) |
|---|---|---|
| CLY-3D | 133 / 133 (uguale) | 24 / 23 (diverso) |
| CLY-20 | 62 / 49 (diverso) | 5 / 5 (uguale) |
| CLY-80 | 7 / 8 (diverso) | 5 / 4 (diverso) |
| Jäckel | 89 / 63 (diverso) | 13 / 13 (uguale) |
| Market | 177 / 177 (uguale) | 29 / 29 (uguale) |
| Corners | 329 / 329 (uguale) | 41 / 41 (uguale) |
| Stress | 138 / 138 (uguale) | 33 / 33 (uguale) |
| HighVol | 2 / 2 (uguale) | 2 / 2 (uguale) |

- **Senza polish**: coincidono in 5 dataset su 8. Differiscono in CLY-20, CLY-80 e Jäckel.
- **Con polish**: coincidono in 6 su 8. Differenze di 1 ulp in CLY-3D e CLY-80.

**Che cosa si può concludere**
- Gli ordini di grandezza sono coerenti.
- Il polish riduce il massimo errore in entrambe le tabelle.
- La riga Commons è la più vicina alla tabella principale, con diverse coincidenze esatte.

**Che cosa non si può concludere**
- I valori **non sono identici**, quindi le due tabelle non sono riproduzioni esatte l'una dell'altra.
- Il paper non dice quale implementazione di erfcx usi la tabella principale per il solver, né se le due tabelle provengano dalla stessa esecuzione o dalla stessa configurazione.
- Non si può quindi attribuire con certezza la causa delle differenze: esecuzioni diverse, versioni del codice o erfcx diverse.
- I massimi su un dataset sono statistiche di coda sensibili a singoli casi. Non bastano a stabilire quale implementazione sia "migliore" al di là di quanto il paper afferma.

## D23

**Output dello strumento**, riportati esattamente.

Call (`call 40.00000023021227 100 60 0.25 1`):
- outcome `OK`, status `OK`, sigma `0.1999999999097185`, v `0.09999999995485925`
- message: "calcolato con il metodo documentato (Q4 e A41 aperti: nessun giudizio di accuratezza); quotazione ITM: l'errore relativo di c è amplificato di circa 1.74e+08 rispetto alla quotazione OTM equivalente"
- diagnostics:
  - x `-0.5108256237659907`, c `3.836871205938527e-09`
  - was_itm `true`, itm_amplification `173752684.08063918`
  - branch `LOG_C_EULER_CHEBYSHEV`, seed_source `L3`, seed_repaired `false`, n_accepted_steps `3`
- iterates: `[0.0901834928156363, 0.09980750964708728, 0.09999999844126933, 0.09999999995485925]`

Put (`put 2.3021227536038096e-07 100 60 0.25 1`):
- outcome `OK`, status `OK`, sigma `0.2`, v `0.1`
- message: "calcolato con il metodo documentato (Q4 e A41 aperti: nessun giudizio di accuratezza)"
- diagnostics:
  - x `-0.5108256237659907`, c `3.836871256006349e-09`
  - was_itm `false`, itm_amplification `1.0`
  - branch `LOG_C_EULER_CHEBYSHEV`, seed_source `L3`, seed_repaired `false`, n_accepted_steps `3`
- iterates: `[0.09018349285125184, 0.0998075096918652, 0.09999999848641009, 0.1]`

**Dalla fonte**
- LF2026 p. 2, §2.1: ogni input viene ridotto a una call OTM. Per una call con F > K, C_OTM = C − (F − K). La normalizzazione "removes intrinsic value before inversion": le opzioni ITM sono valutate tramite la gamba OTM di parità, "avoiding the cancellation that would occur if one subtracted a large intrinsic component from the original option price".
- LF2026 p. 1, §1: "nearly in-the-money prices can lose time value before the solver is called".
- LF2026 p. 8, §"Reference Price Computation": i prezzi ITM sono ricavati per parità come "well-conditioned addition of intrinsic value", mai per valutazione diretta. P. 8: il dataset HighVol è filtrato a c < 0.95 per riflettere l'uso pratico della parità per le ITM profonde.

**Deduzione mia**
- Entrambe le quotazioni corrispondono allo stesso c OTM in aritmetica esatta. Il valore temporale della call (≈2.3·10⁻⁷) però si ottiene sottraendo 40 da 40.00000023…
- In double, un ulp vicino a 40 vale circa 7·10⁻¹⁵, quindi l'errore relativo sul valore temporale è dell'ordine di 3·10⁻⁸. Lo strumento quantifica questa amplificazione con itm_amplification ≈ 1.74·10⁸.
- Infatti i due c differiscono di circa 1.3·10⁻⁸ in termini relativi, e la sigma della call differisce da 0.2 di circa 9·10⁻¹¹.
- **Il valore più affidabile è quello ricavato dalla put OTM** (sigma = 0.2 secondo lo strumento). La put porta direttamente il valore temporale senza cancellazione. Il "difetto" della call non è del solver: è l'informazione persa nella quotazione ITM prima dell'inversione, come avverte LF2026 p. 1.
- Lo strumento non dà giudizi di accuratezza (Q4).

## D24

**Output dello strumento** (`put 5e-5 100 100 1 1`), riportato esattamente:
- outcome `OUT_OF_SCOPE`, status `OUT_OF_SCOPE_MICRO_ATM`, sigma `NaN`, v `NaN`
- message: "dominio microscopico ATM (c <= 1e-6, |x| <= 1e-8): ramo di Bachelier non implementato (DV1)"
- diagnostics:
  - x `0.0`, c `5e-07`
  - branch `""`, seed_source `""`, n_accepted_steps `0`
- trace: "P1 S01–S06 normalizzazione OTM", "P1 C01 sconto", "DV1 esclusione del dominio microscopico (LF2026 App. B.1 non implementata)"

**Perché**
- Dopo la normalizzazione (F* = K* = 100) si ha x = 0 e c = 5·10⁻⁵/100 = 5·10⁻⁷. Questo cade nel dominio c ≤ 10⁻⁶, |x| ≤ 10⁻⁸.
- Lo strumento dichiara (deviazione DV1) di non implementare il ramo di Bachelier di LF2026 e quindi rifiuta l'input invece di calcolare.

**Dalla fonte**
- LF2026 p. 15, App. B.1: il ramo microscopico di Bachelier si attiva per c ≤ 10⁻⁶, |x| ≤ 10⁻⁸ e x ≤ 0. In questa zona i due termini normali di Black sono quasi uguali e la volatilità è dello stesso ordine della moneyness. Iterare su Black spreca precisione, e un'approssimazione ATM centrale può essere sbagliata di ordini di grandezza appena |x|/v non è piccolo.
- Il ramo lavora con β = c e^{x/2}, m = −x e la correzione locale di Black β_Bl ≈ I₀ − I₂/8 + I₄/128.
- Uscite: la coda profonda richiede m > 0, quindi non vale qui con m = 0. Altrimenti si usa il seed di Bachelier razionale più due Newton (p. 15). Il seed razionale "covers the ATM and transition regimes".
- p. 7, §3.5 e Fig. 3: il "tiny near-ATM guard is tested first".

**Deduzione mia**
- Il paper prevede per questo input il ramo di Bachelier, non il seed L3. La serie ATM per c < 10⁻⁴ dell'App. E (eq. (A6), p. 20) riguarda il caso non microscopico.
- Lo strumento si ferma esattamente dove inizierebbe quel ramo. Il NaN è un rifiuto dichiarato, non un fallimento numerico.
- Come mia stima, non come output dello strumento: con la relazione di primo ordine v ≈ √(2π)c la volatilità totale sarebbe dell'ordine di 1.25·10⁻⁶. Lo strumento non la restituisce.

## D25

**Dalla fonte**
- LF2026 p. 25, "Data Availability": "The source code used to generate the benchmark tables, including the solver variants, benchmark harnesses, and dataset builders, is available in the accompanying source distribution." Le griglie esatte sono nell'App. A (p. 13).
- LF2026 p. 8, §"Reference Price Computation": i prezzi di riferimento, arrotondati a double, "are stored with the source distribution".
- Altri elementi sul codice:
  - è un benchmark Java ("Java-benchmark values") con erfc/erfcx di Apache Commons Numbers (p. 3); l'App. D (p. 19) confronta le implementazioni Cody, Commons e Johnson;
  - Φ⁻¹ è valutata con un'approssimazione razionale a tratti (p. 6, §3.2);
  - il paper cita una "standalone reference implementation" (p. 20, App. E);
  - il ramo di riparazione del seed "is not reached in the extensive benchmark" (p. 16).
- CHS2024 p. 10, §3.3 (Numerical Experiment): l'implementazione valuta il rapporto prezzo/vega con erfcx tramite l'algoritmo di Johnson "available in Python scipy package".

**Non nelle fonti**
- Nei passaggi che ho consultato CHS2024 non contiene una dichiarazione di disponibilità del codice (nessun repository o URL).
- Nemmeno LF2026 fornisce un URL, una licenza o una versione: parla solo di una "accompanying source distribution".

**Deduzione mia**
- Sulla base dei soli paper si può dire che il codice di LF2026 esiste, include solver, harness e generatori dei dataset ed è in Java con Apache Commons Numbers. Non si può verificarne la localizzazione né la versione.
- Di CHS2024 si sa solo che gli esperimenti sono stati fatti in Python con scipy.

## D27

**Dalla fonte**
- **Obiettivo ln c (Euler–Chebyshev).** LF2026 p. 5–6, §3.1 "Log-Price Derivatives", Prop. 3, eq. (9)–(11) (numerazione dedotta; etichette `logvega`, `d2`, `d3`). Con h = x/v e t = v/2:
  - g₀′ = (2/√(2π))/(N⁺ − N⁻)
  - g₀″/g₀′ = (h+t)(h−t)/v − g₀′
  - g₀‴/g₀′ = [−3h² − t² + (h²−t²)²]/v² − 3g₀′(g₀″/g₀′) − (g₀′)²
  - Le derivate "follow from the same erfcx decomposition used to evaluate the objective", cioè N^± = erfcx(−(h±t)/√2) (p. 2–3, Prop. 1).
- **Obiettivo ln(1−c), usato dal passo di Halley.** LF2026 p. 6, §3.1, eq. (12)–(13). Con S = M⁺ + M⁻:
  - ℓ_q′ = −2/(√(2π) S)
  - ℓ_q″/ℓ_q′ = −(h+t)(1/2 − x/v²) + 2/(√(2π) S)
  - M^± sono gli erfcx della Prop. 2 (p. 3).
- **Riuso**: il fattore esponenziale comune si cancella nei rapporti. Il passo di Halley "needs the same two erfcx values and one logarithm as the direct log-price step; no additional exponential evaluation is required". Una volta disponibili i due erfcx, "the derivative ratios involve only elementary arithmetic" (p. 6).
- **Costo e ordine**: "The Chebyshev and Halley corrections therefore cost little more than a Newton step with the same erfcx calls, but have cubic local convergence at the simple root" (p. 6). Il passo di Halley è l'eq. (16) (p. 7, §3.3). Il Theorem A2 (p. 24, App. G) dà convergenza monotona e "local convergence at the root is cubic". Il percorso di produzione usa tre passi a piena precisione (p. 7).

**Deduzione mia**: per passo servono due erfcx e un logaritmo, più aritmetica elementare. È questo che rende il costo vicino a quello di Newton.

## D28

**Dalla fonte**
- LF2026 p. 6, §3.2: "The inverse normal CDF is evaluated by a piecewise rational approximation; subsequent cubic steps and the optional Jäckel–Newton polish absorb the last-bit differences introduced by that approximation."
- LF2026 p. 20, App. E: p₃ viene sottoposto a clamp "to the open interval representable by doubles before evaluating the inverse normal CDF".
- p. 12, §6: un'altra Φ⁻¹ sposterebbe i tempi assoluti.

**Non nelle fonti**
- Il nome dell'approssimazione (per esempio di quale autore) non è indicato.
- La sua accuratezza numerica non è indicata.
- I valori numerici degli estremi del clamp non sono indicati: c'è solo la formula qualitativa "open interval representable by doubles".

**Deduzione mia**: il paper dice solo che le differenze dell'ultimo bit introdotte dall'approssimazione sono assorbite dai passi cubici. Implicitamente quindi l'accuratezza non deve essere a piena precisione, ma il paper non la quantifica.

**Scelta di implementazione**: lo strumento T1 dichiara di usare Φ⁻¹ di SciPy (DV8) e un clamp esplicito (DV4). Sono scelte dello strumento, non di LF2026.

## D29

**Output dello strumento** (`call 0.04196019744216118 100 100.5 0.01 1`), riportato esattamente:
- outcome `OK`, status `OK`, sigma `0.05000000000000019`, v `0.005000000000000019`
- message: "calcolato con il metodo documentato (Q4 e A41 aperti: nessun giudizio di accuratezza)"
- diagnostics:
  - x `-0.004987541511039051`, c `0.0004196019744216118`
  - was_itm `false`, itm_amplification `1.0`
  - branch `LOG_C_EULER_CHEBYSHEV`, seed_source `L3`, seed_repaired `false`
  - n_accepted_steps `3`, v_last_accepted `0.005000000000000019`
- iterates: `[0.0034138993136702054, 0.004843827014796508, 0.004999877690749106, 0.005000000000000019]`
- open_issues: `A41`, `Q4`

**Seed e ramo**
- Il seed (primo iterato) è v₀ = `0.0034138993136702054`, cioè volatilità totale. Il ramo è Euler–Chebyshev su ln c, con seed L3 senza riparazione.

**Dalla fonte**
- LF2026 p. 13, App. A, griglia "Corners": contiene la griglia near-ATM a prezzo piccolo K ∈ {100.5, …}, T ∈ {…, 0.01}, σ ∈ {…, 0.05}. Il caso F = 100, K = 100.5, T = 0.01, σ = 0.05 è quindi del tipo considerato nel benchmark.
- Per c ≤ 1/2 si usano tre passi di Euler–Chebyshev su ln c (p. 7, Fig. 3; eq. (15), p. 6).
- Partendo dal seed L3 la successione è monotona crescente e limitata dalla radice (p. 6–7, §3.3; Theorem A1, App. F).
- La riparazione per c < 10⁻⁴ e |x| < 0.01 si applica solo se il seed è non finito (p. 16). Qui c ≈ 4.2·10⁻⁴, quindi non rilevante.

**Non nelle fonti**
- Nei passaggi che ho consultato non ho trovato l'esempio specifico dell'appendice di esempi di LF2026 ("worked examples") per questo caso. Non posso quindi confrontare numericamente seed, iterati e ramo con valori del paper.

**Deduzione mia**
- Gli iterati salgono in modo monotono dal seed sotto la radice, coerentemente con il Theorem A1.
- Il seed L3 è notevolmente sotto la radice (circa 68% di v). Questo è coerente con quanto dice il paper: il seed è scelto per la proprietà di limite inferiore, non per l'accuratezza (p. 6).

**Affidabilità secondo lo strumento**: `OK` significa solo che i 3 passi sono stati completati. Lo strumento dichiara esplicitamente "nessun giudizio di accuratezza" (Q4: criteri di accuratezza non definiti) e il problema aperto A41 (possibile piccolo errore di metodo residuo dopo 3 passi in alcune regioni).

## D30

**Dalla fonte**
- **Sì, il teorema copre i prezzi vicini al limite superiore.** LF2026 p. 23, App. F, Remark dopo il Theorem A1: la dimostrazione "holds for the lower-tail log-price objective for all x ≤ 0, v > 0, c ∈ (0,1), with no compact-domain restriction". Né il Lemma A1 (log-concavità, p. 21) né il lemma della curvatura scalare richiedono esclusioni del prezzo superiore: "the saturated-price regime c≈1 is covered".
- **Perché ThiopheneIV cambia obiettivo.** Stesso Remark: "The complementary ln(1−c) branch is a separate conditioning choice and is not a consequence of this monotonicity theorem." Il cambio è dunque una scelta di condizionamento numerico, non di convergenza.
  - p. 3, Prop. 2: ln(1−c) "avoids the loss of scale in ln(c) near the upper price bound while requiring the same two erfcx evaluations".
  - p. 7, §3.4: sopra la metà "the small quantity is 1−c, so the complementary log objective remains better conditioned".
  - La soglia è c_target > 1/2 (eq. (4), p. 2).
- **Iterazione usata in quel caso e risultato che la copre.** Si usa il metodo di Halley su ln(1−c) (eq. (16), p. 7, §3.3). Lo copre il Theorem A2 (LF2026 p. 23–24, App. G): per ogni x ≤ 0, Q* ∈ (0,1) e v ∈ (0,v*), la mappa di Halley soddisfa 0 < T_H(v) − v ≤ v* − v. Ne segue che gli iterati partiti da v₀ ∈ (0,v*) sono monotoni crescenti, limitati da v* e convergenti, con convergenza locale cubica. La dimostrazione usa la derivata schwarziana negativa dell'obiettivo complementare, non la log-concavità (p. 23).

**Deduzione mia**: il seed L3 è sotto la radice (p. 21), quindi soddisfa l'ipotesi v₀ ∈ (0,v*) del Theorem A2 anche nel ramo superiore. Sono quindi coperte entrambe le combinazioni seed/mappa, in aritmetica reale.
