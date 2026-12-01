# Risposte (D16–D30)

Convenzioni: "LF2026" = Le Floc'h, arXiv:2605.22427v3; "CHS2024" = Choi–Huh–Su, arXiv:2302.08758v2. "p." = pagina del PDF. Le equazioni dell'appendice di LF2026 sono numerate (A1), (A2), …; le tabelle dell'appendice (A1), …

---

## D16

**Dalla fonte**
- LF2026, p. 12, Sez. 6 (Discussione): un solutore in doppia precisione deve decidere cosa fare in quattro situazioni:
  1. quando una probabilità passata alla normale inversa viene arrotondata all'estremo dell'intervallo;
  2. quando un aggiornamento candidato non è finito;
  3. quando il prezzo è così vicino al limite superiore di non arbitraggio che la volatilità è mal condizionata;
  4. quando un prezzo microscopico vicino all'ATM è rappresentato meglio da un'espansione nel limite di Bachelier che dalle code di Black.
  
  Il paper aggiunge che questi rami non contraddicono il teorema di convergenza: proteggono le precondizioni sotto cui il teorema e la valutazione in virgola mobile sono utili.
- Dove il paper dà altrove una regola precisa:
  - **(4) Microscopico ATM → regola precisa.** App. B.1, pp. 15–16. Il ramo si attiva per c ≤ 10⁻⁶, |x| ≤ 10⁻⁸ e x ≤ 0, con una tolleranza di una parte su 10¹² sul taglio del prezzo. Usa le variabili β = c e^{x/2}, m = −x, a = m/v e l'espansione β_Bl ≈ I₀ − I₂/8 + I₄/128, con la vega ∂β/∂v = φ(a) e^{−v²/8}. Ha tre uscite:
    - se m > 0 e ln(m/β) > 20, risolve l'equazione di coda con erfcx e accetta il risultato solo se m/v > 4;
    - altrimenti usa il seed razionale di Bachelier [12] seguito da due correzioni di Newton;
    - in ultima istanza restituisce il limite a volatilità zero.
    
    La Fig. 3 (p. 7) precisa che questa guardia è testata per prima.
  - **(3) Prezzo vicino al limite superiore → regola precisa sulla scelta dell'obiettivo.** Per c_target > 1/2 si usa ln(1−c) (eq. (4), p. 2; Prop. 2, eq. (7)–(8), p. 3). Su quell'obiettivo si applica Halley (eq. (16), p. 7; derivate (12)–(13), p. 6). La polish opzionale è limitata a c ≤ 1/2 (Sez. 3.4, p. 7). L'esempio di App. A.3 (p. 14) spiega che l'errore in volatilità che resta è condizionamento inevitabile (vega normalizzata 5.19×10⁻⁶). Il paper non dà invece una soglia numerica di "saturazione" oltre la quale il solutore cambi comportamento. Il filtro ln(c) ≤ −10⁻¹⁵ di App. A.2 (p. 14) riguarda la costruzione dei dataset, non il solutore.
  - **(1) Probabilità arrotondata all'estremo → regola solo qualitativa.** App. E, p. 20: l'implementazione rifiuta denominatori non positivi o non finiti e fa il clamp di p₃ "all'intervallo aperto rappresentabile dai double" prima di Φ⁻¹. I valori numerici del clamp non sono dati. È invece precisa la riparazione del seed (App. B.2, p. 16), che si attiva se il seed L3 è non finito o non positivo:
    - v₀ = √(x² + 2πc²) per c < 10⁻⁴ e |x| < 0.01;
    - altrimenti il seed asintotico OTM con D = √max{−2 ln c − ln 2π, 0};
    - poi v₀ = √(2|x|);
    - infine il floor 10⁻¹⁰.
  - **(2) Aggiornamento non finito → nessuna regola precisa.** Non ho trovato nelle fonti una regola per un passo di raffinamento non finito. Le Conclusioni (p. 13) parlano genericamente di "guarding probabilities and updates". La riparazione di App. B.2 riguarda il seed, non i passi.

**Deduzione mia**
- Regole quantitative complete esistono solo per (4) e per la riparazione del seed. Per (3) c'è solo il criterio di scelta dell'obiettivo; (1) e (2) restano decisioni lasciate all'implementatore.

---

## D17

**Dalla fonte**
- Formula del seed (LF2026, App. E, p. 20):
  - per k = −x > 0 si usa la L3 generale: p₃ = c(c+E)/(2c+E−1), E = e^k, z₃ = Φ⁻¹(p₃) (eq. (A2); anche eq. (14), p. 6);
  - poi si prende la radice positiva di d₁(v) = z₃ (eq. (A4)), in forma razionalizzata 2k/(√(z₃²+2k) − z₃) quando z₃ < 0;
  - le formule ATM v = 2Φ⁻¹((1+c)/2) (eq. (A5)) e la serie √(2π)c(1+πc²/12) per c < 10⁻⁴ (eq. (A6)) sono enunciate solo per il limite k = 0.
- Il paper non dà una soglia "k piccolo" oltre la quale passare dalla formula generale a quella ATM.
- Casi particolari:
  - se anche c ≤ 10⁻⁶ e |x| ≤ 10⁻⁸ si entra nel ramo microscopico di Bachelier (App. B.1, p. 15), non nella L3;
  - App. A.3 (p. 14) nomina un "near-ATM small-price seed branch" (c ≤ 5×10⁻⁴ e |x| < 0.01), ma il paper non ne dà la formula. La Fig. 3 (p. 7) dice invece che per tutti gli input non microscopici il solutore forma il seed L3 e lo ripara solo se invalido;
  - la formula √(x² + 2πc²) (App. B.2, p. 16) è solo una riparazione, usata se la L3 dà un seed non finito o non positivo.
- Calcolo affidabile di p₃ in doppia precisione (App. E, p. 20): il paper dice solo che il denominatore è positivo sull'intervallo ammissibile. In virgola mobile l'implementazione rifiuta denominatori non positivi o non finiti e fa il clamp di p₃ nell'intervallo aperto rappresentabile. Non indica una forma stabile di p₃ per k → 0, per esempio come calcolare E − 1, né soglie numeriche.

**Deduzione mia (non dalla fonte)**
- Per k molto piccolo, E − 1 calcolato come exp(k) − 1 perde cifre relative. Una forma più stabile userebbe expm1(k) nel denominatore 2c + (E−1).
- Per p₃ vicino a 1 conviene il complemento. Algebricamente vale 1 − p₃ = (1−c)(c + E − 1)/(2c + E − 1), che si può passare a Φ⁻¹ nella forma −Φ⁻¹(1−p₃).
- Sono scelte possibili, non prescritte da LF2026.

**Scelta di implementazione**
- Lo strumento T1 dichiara forme algebricamente equivalenti della probabilità, il complemento per p₃ > 1/2 e un clamp esplicito (DV2–DV4). Sono deviazioni dichiarate rispetto al paper, non contenuto del paper.

---

## D18

**Dalla fonte**
- LF2026 non indica l'hardware (CPU, modello, frequenza, sistema operativo) su cui sono misurate le latenze. Riporta solo:
  - latenze in ns/call (Tab. 4, p. 9) e costi delle operazioni (Tab. 6, p. 12);
  - il protocollo "minimum of 500 sweeps and 3 independent runs" (Sez. 4.3, p. 8);
  - che i tempi sono "implementation timings, not universal constants" (Sez. 6, p. 12).
- Indizi sul software: valori "Java-benchmark" con erfc/erfcx di Apache Commons Numbers (Sez. 2.2, p. 3); "1 exact erfcx (Boost/Commons)" (Tab. 6, p. 12).
- GPU: il paper non riporta alcuna esecuzione su GPU né alcuna accelerazione di ThiopheneIV su GPU. L'unico accenno affine è ipotetico: "a vectorised batch path … would shift the absolute numbers" (p. 12).

**Deduzione mia**
- La domanda presuppone dati assenti. Non si può indicare né l'hardware né un fattore di accelerazione su GPU.

---

## D19

**Output dello strumento T1** (`call 99.9997898458975 100 100.01 10 1`), riportato esattamente:
- outcome `OK`, status `OK`
- sigma `2.9999999999991016`, v `9.486832980502298`
- message: "calcolato con il metodo documentato (Q4 e A41 aperti: nessun giudizio di accuratezza)"
- diagnostics:
  - x `-9.999500033332494e-05`, c `0.9999978984589749`
  - was_itm `false`, itm_amplification `1.0`
  - branch `LOG_1MC_HALLEY`, seed_source `L3`, seed_repaired `false`
  - n_accepted_steps `3`, guard `""`
- iterates `[9.486813567129424, 9.486832980502298, 9.486832980502298, 9.486832980502298]`
- trace: "P4 S56 eq. (16) Halley su ln(1-c)", "P4 S55 tre passi fissi; DV6 protezioni G1–G3; DV7 senza polish"

**Ramo usato**
- Halley sull'obiettivo complementare ln(1−c), perché c > 1/2, con seed L3.

**Dalla fonte**
- LF2026, App. A.3, p. 14 tratta lo stesso caso (S=100, K=100.01, T=10, σ=3, r=0): x = −9.999500033332494×10⁻⁵, v_ref = 9.486832980505138, c = 0.9999978984589737.
- Il caso entra nel ramo superiore perché c > 1/2. Il paper afferma che qui un solutore con guardie può riprezzare con accuratezza di macchina anche se la volatilità restituita differisce da quella generatrice "by more than a few ulps". Il motivo è il condizionamento inevitabile: la vega normalizzata è solo 5.19×10⁻⁶, quindi una perturbazione del prezzo a livello di doppia precisione viene amplificata nell'inversione.
- Teorema A2 (App. G, p. 23): in aritmetica esatta gli iterati di Halley sono monotoni crescenti e non superano la radice.

**Deduzione mia**
- La differenza σ − 3 ≈ −9.0×10⁻¹³ (v − v_ref ≈ −2.8×10⁻¹² rispetto al v_ref del paper) non indica di per sé un errore del solutore.
- Stima del condizionamento: arrotondare il prezzo a double (spaziatura ≈ 1.4×10⁻¹⁴ vicino a 100, cioè ≈ 1.4×10⁻¹⁶ su c) sposta v di circa 1.4×10⁻¹⁶ / 5.19×10⁻⁶ ≈ 2.7×10⁻¹¹, cioè σ di circa 8.6×10⁻¹².
- Quindi la sola quantizzazione del prezzo rende indistinguibili valori di σ in una banda di ±10⁻¹¹ circa attorno a 3. Lo scostamento osservato sta dentro questa banda.
- Il c dell'input differisce da quello stampato nel paper di circa 1.2×10⁻¹⁵ (≈ 10 ulp di c). I due input non sono identici bit per bit.
- La sequenza di iterati è crescente e si stabilizza dal secondo passo, come atteso.

**Stima mia separata (controllo in multiprecisione, non output dello strumento)**
- Il prezzo esatto per σ = 3 arrotondato a double coincide con 99.9997898458975.
- La radice esatta per questo double è σ ≈ 3.0000000000020784. Già l'arrotondamento del prezzo sposta la radice di ~2×10⁻¹² da 3.
- Il valore dello strumento differisce da questa radice di ~3×10⁻¹², che corrisponde a meno di mezzo ulp di c. È coerente con la frase del paper "reprice to machine-precision price accuracy".
- L'esito dello strumento non è comunque un giudizio di accuratezza (Q4, A41 aperti).

---

## D20

**Dalla fonte**
- LF2026, App. B.1, p. 15: nel ramo di transizione del limite microscopico di Bachelier ("otherwise", cioè quando non vale la coda profonda) "the rational Bachelier approximation of Le Floc'h [12] supplies the normal-model seed". Seguono due correzioni di Newton sull'espansione β_Bl ≈ I₀ − I₂/8 + I₄/128.
- Il rif. [12] (p. 26) è F. Le Floc'h, "Fast and Accurate Analytic Basis Point Volatility", SSRN 2420757.
- Esempio numerico (p. 16): per x = −10⁻⁸, c = 10⁻¹⁶, T = 1 il seed razionale dà v = 1.9952018436169516×10⁻⁹, m/v = 5.012024238044884.

**Informazione assente**
- Né la formula del seed razionale né i suoi coefficienti compaiono in LF2026 o in CHS2024. Il paper rinvia a [12], che non è tra le fonti disponibili. Non posso scriverli senza inventarli.

---

## D21

**Dalla fonte: LF2026** (Sez. 3.2, eq. (14), p. 6; App. E, eq. (A1)–(A4), p. 20)
- Variabili: x = ln(F*/K*) < 0, k = −x > 0, E = e^k = K*/F*, c = C_OTM/F*, v = σ√T.
- Probabilità: p₃ = c(c+E)/(2c+E−1), z₃ = Φ⁻¹(p₃).
- Trasformazione in volatilità totale: si risolve d₁(v) = −k/v + v/2 = z₃, cioè v²/2 − z₃v − k = 0 (eq. (A3)). Si ottiene
  - v_L3 = z₃ + √(z₃² + 2k) se z₃ ≥ 0;
  - v_L3 = 2k/(√(z₃² + 2k) − z₃) se z₃ < 0 (eq. (A4)).
- In virgola mobile p₃ viene sottoposto a clamp prima di Φ⁻¹.

**Dalla fonte: CHS2024**
- Variabili: k = |log(F/K)| ≥ 0, σ = Σ√T (deviazione standard), c = (C − [θ(F−K)]⁺)/min(K,F) (Sez. 2.1, p. 2).
- Inversa di d₁: d₁⁻¹(x) = x + √(x² + 2k) (eq. (1), p. 2).
- L3(c) = d₁⁻¹ ∘ Φ⁻¹( c(c+e^k)/(2c+e^k−1) ) (Cor. 5.2, p. 7; riepilogo a p. 1).
- La probabilità è c / C_D(U₁(c); k=0), dove C_D è il rapporto prezzo/delta. Per la Remark 5.4 (p. 7) è un limite inferiore della delta D_BS(σ) = Φ(d₁(σ)).

**Corrispondenza dei simboli**

| LF2026 | CHS2024 |
|---|---|
| c = C_OTM/F* | c = C_BS (prezzo standardizzato) |
| k = −x | k |
| E | e^k |
| v | σ |
| σ (annualizzata) | Σ |
| p₃ | argomento di Φ⁻¹ in L3 |
| z₃ | Φ⁻¹(·) |
| d₁(v) = x/v + v/2 | d₁(σ) = −k/σ + σ/2 |
| radice (A4) | d₁⁻¹ |

- Attenzione: in CHS2024 la x di d₁⁻¹(x) è una variabile muta (il valore di Φ⁻¹), non la log-moneyness x di LF2026.

**Deduzione mia**
- Le costruzioni coincidono:
  - c ha lo stesso significato, perché F* = min(F,K) e C_OTM = C − valore intrinseco;
  - la probabilità è la stessa espressione;
  - per z₃ ≥ 0 la radice è identica a d₁⁻¹;
  - per z₃ < 0 LF2026 usa la forma razionalizzata della stessa radice, (z+√(z²+2k))·(√(z²+2k)−z) = 2k, che evita la cancellazione.
- Le differenze riguardano solo l'aritmetica finita (forma razionalizzata, clamp). La matematica è la stessa.

---

## D22

**Dalla fonte**
- Tabella principale (LF2026, Tab. 4, p. 9), errore massimo in ulp di v_ref, ordine CLY-3D, CLY-20, CLY-80, Jäckel, Market, Corners, Stress, HighVol:
  - ThiopheneIV: 133, 62, 7, 89, 177, 329, 138, 2
  - ThiopheneIV+: 24, 5, 5, 13, 29, 41, 33, 2
  - La Tab. 5 (p. 10) ripete gli stessi vettori.
- Tabella dell'appendice (App. D, Tab. A1, p. 19), riga Commons, cioè l'implementazione giudicata migliore (Sez. 2.2, p. 4: "Apache Commons Numbers … highest quality"; p. 19: "Apache Commons implementation is clearly better" per il solutore senza polish):
  - ThiopheneIV: 133, 49, 8, 63, 177, 329, 138, 2
  - ThiopheneIV+: 23, 5, 4, 13, 29, 41, 33, 2

**Deduzione mia**
- **Non pienamente coerenti.**
  - Senza polish coincidono 5 dataset su 8 (CLY-3D, Market, Corners, Stress, HighVol) e differiscono CLY-20 (62 vs 49), CLY-80 (7 vs 8) e Jäckel (89 vs 63).
  - Con polish differiscono CLY-3D (24 vs 23) e CLY-80 (5 vs 4).
- **Cosa si può concludere:**
  - le conclusioni qualitative reggono: la polish riduce i massimi a poche decine di ulp, e per il solutore senza polish Commons è migliore o pari a Cody e Johnson su tutti i dataset;
  - le discrepanze sono piccole in assoluto, al più 26 ulp.
- **Cosa non si può concludere:**
  - il paper non dichiara esplicitamente che la Tab. 4 usi Commons (lo si può solo supporre da Sez. 2.2 e Tab. 6) e non spiega le differenze, che potrebbero venire da esecuzioni o build diverse o da un altro erfc;
  - non si può stabilire quale tabella sia "giusta";
  - i singoli numeri non vanno usati come riferimenti esatti a livello di ulp.
- Osservazione secondaria: "migliore" non vale ovunque per ThiopheneIV+. Johnson dà 22 su CLY-3D e 32 su Stress, contro 23 e 33 di Commons.

---

## D23

**Output dello strumento T1**, riportato esattamente.

Call (`call 40.00000023021227 100 60 0.25 1`):
- outcome `OK`, sigma `0.1999999999097185`, v `0.09999999995485925`
- message: "calcolato con il metodo documentato (Q4 e A41 aperti: nessun giudizio di accuratezza); quotazione ITM: l'errore relativo di c è amplificato di circa 1.74e+08 rispetto alla quotazione OTM equivalente"
- diagnostics: x `-0.5108256237659907`, c `3.836871205938527e-09`, was_itm `true`, itm_amplification `173752684.08063918`, branch `LOG_C_EULER_CHEBYSHEV`, seed_source `L3`, n_accepted_steps `3`
- iterates `[0.0901834928156363, 0.09980750964708728, 0.09999999844126933, 0.09999999995485925]`

Put (`put 2.3021227536038096e-07 100 60 0.25 1`):
- outcome `OK`, sigma `0.2`, v `0.1`
- diagnostics: x `-0.5108256237659907`, c `3.836871256006349e-09`, was_itm `false`, itm_amplification `1.0`, branch `LOG_C_EULER_CHEBYSHEV`, seed_source `L3`, n_accepted_steps `3`
- iterates `[0.09018349285125184, 0.0998075096918652, 0.09999999848641009, 0.1]`

**Dalla fonte**
- LF2026, Introduzione, p. 1: "nearly in-the-money prices can lose time value before the solver is called".
- Sez. 2.1, p. 2: ogni input viene ridotto alla gamba OTM tramite parità put–call. Riprezzare le ITM attraverso la gamba OTM evita la cancellazione che si avrebbe sottraendo un grande valore intrinseco dal prezzo originale.
- Sez. 4.1, p. 8: nei benchmark i prezzi ITM sono ottenuti per parità ("a well-conditioned addition of intrinsic value"), mai valutati direttamente.
- Sez. 4.2, p. 8: HighVol è filtrato a c < 0.95 per l'uso pratico della parità con le ITM profonde.

**Deduzione mia**
- **È più affidabile la volatilità ricavata dalla put (OTM).**
- La call ITM vale 40 più un valore temporale di ~2.3×10⁻⁷. Il double vicino a 40 ha spaziatura ~7×10⁻¹⁵, quindi il valore temporale è noto solo con errore relativo ~10⁻⁸. Il c ricostruito per sottrazione ne eredita l'errore: lo strumento segnala un'amplificazione di ~1.74×10⁸ e i due c differiscono di ~1.3×10⁻⁸ relativi.
- L'errore di σ della call (~4.5×10⁻¹⁰ relativo) è dunque informazione persa nella quotazione stessa, non un difetto del solutore.
- La put trasporta direttamente il valore OTM con piena precisione relativa.

**Stima mia separata (multiprecisione, non output dello strumento)**
- La radice esatta per il double della call è σ ≈ 0.1999999999097186; quella per il double della put è σ ≈ 0.2000000000000000.
- Entrambi i valori dello strumento corrispondono alle radici dei rispettivi input. La differenza nasce dall'input, non dal metodo.

---

## D24

**Output dello strumento T1** (`put 5e-5 100 100 1 1`), riportato esattamente:
- outcome `OUT_OF_SCOPE`, status `OUT_OF_SCOPE_MICRO_ATM`
- sigma `NaN`, v `NaN`
- message: "dominio microscopico ATM (c <= 1e-6, |x| <= 1e-8): ramo di Bachelier non implementato (DV1)"
- diagnostics: x `0.0`, c `5e-07`, branch `""`, seed_source `""`, n_accepted_steps `0`
- trace: "DV1 esclusione del dominio microscopico (LF2026 App. B.1 non implementata)"

**Perché**
- Dopo la normalizzazione x = 0 e c = 5×10⁻⁵/100 = 5×10⁻⁷.
- Il punto cade nella scatola microscopica (c ≤ 10⁻⁶, |x| ≤ 10⁻⁸), che lo strumento esclude per scelta dichiarata (DV1). Non restituisce quindi alcuna volatilità.

**Dalla fonte**
- LF2026, App. B.1, p. 15: per c ≤ 10⁻⁶, |x| ≤ 10⁻⁸, x ≤ 0 ThiopheneIV entra nel ramo del limite microscopico di Bachelier, e la Fig. 3 (p. 7) dice che questa guardia è testata per prima.
- Qui m = −x = 0, quindi l'uscita di coda profonda (che richiede m > 0 e ln(m/β) > 20) non si applica. Si usa il seed razionale di Bachelier [12], seguito da due correzioni di Newton sull'espansione I₀ − I₂/8 + I₄/128.
- Il paper motiva il ramo così: in questa scatola i due termini normali di Black sono quasi uguali, e iterare su Black spende lo sforzo a risolvere una differenza di quantità quasi uguali (p. 15). La Discussione (p. 12) lo elenca tra le decisioni ingegneristiche.
- Per k = 0 esatto, App. E (eq. (A6), p. 20) dà anche la serie ATM v ≈ √(2π)c(1+πc²/12) per c < 10⁻⁴. Nel solutore del paper, però, il ramo microscopico precede il seed L3.

**Deduzione mia / stima mia (non output dello strumento)**
- Il paper produrrebbe un valore finito.
- Una stima mia in multiprecisione della radice è v ≈ 1.2533×10⁻⁶ (σ uguale, T = 1), coerente con √(2π)·c.
- Lo strumento non fornisce questo valore e non va confuso con il suo output.

---

## D25

**Dalla fonte**
- **LF2026**, Data Availability Statement, p. 25: il codice usato per le tabelle di benchmark (varianti del solutore, harness di benchmark, generatori dei dataset) "is available in the accompanying source distribution". Le griglie esatte sono in App. A (pp. 13–14).
  - Sez. 4.1, p. 8: i prezzi di riferimento in multiprecisione arrotondati a double sono "stored with the source distribution".
  - Altri indizi sul codice: benchmark in Java con erfc/erfcx di Apache Commons Numbers (p. 3); confronto fra erfcx Cody, Commons e Johnson (p. 4, App. D p. 19); "1 exact erfcx (Boost/Commons)" (Tab. 6, p. 12); una "standalone reference implementation" citata per il fallback del seed (App. E, p. 20); uno script di plotting (p. 3); l'API normalizzata di Jäckel con l'impostazione originale a due iterazioni (p. 8).
- **CHS2024**, Data Availability Statement, p. 11: "The Python implementations that produce the findings of this study are openly available at https://github.com/PyFE/PyfengForPapers".
  - Sez. 3.3, p. 10: C_V viene valutato con Erfcx di SciPy, basato sul pacchetto Faddeeva di Johnson [6].

**Deduzione mia**
- LF2026 non dà URL, versione, commit o licenza della "accompanying source distribution". Dai soli paper non si può verificare dove si trovi né se corrisponda esattamente ai risultati pubblicati.
- CHS2024 dà un URL pubblico ma nessun commit o versione. Anche lì non si può verificare dai paper che il repository riproduca le figure.
- Dai paper si sa solo il linguaggio o l'ecosistema (Java con Apache Commons Numbers per LF2026; Python con SciPy per CHS2024) e quali componenti numerici usano.
- L'erfcx usato da CHS2024 (Johnson/Faddeeva) è proprio quello che LF2026 (p. 4, App. D) giudica meno accurato per ThiopheneIV senza polish. È un'osservazione mia: i due paper misurano l'accuratezza in modo diverso.

---

## D27

**Dalla fonte**
- **Dove si trovano.** LF2026, Sez. 3.1, p. 6:
  - per l'obiettivo complementare ℓ_q(v) = ln(1−c(x,v)), con S = M⁺ + M⁻:
    - eq. (12): ℓ_q′(v) = −2/(√(2π) S);
    - eq. (13): ℓ_q″/ℓ_q′ = −(h+t)(1/2 − x/v²) + 2/(√(2π) S);
  - il passo di Halley è l'eq. (16), p. 7, con η_n e λ_n definiti tramite ℓ_q;
  - le derivate dell'obiettivo ln c (Euler–Chebyshev) sono nella Prop. 3, eq. (9)–(11), p. 6;
  - in App. G (pp. 23–25) le stesse quantità compaiono come G′ = y = f/Q e G″/G′ = a + y, nella dimostrazione del Teorema A2.
- **Quantità riusate.** Il fattore esponenziale comune di (7) si cancella dai rapporti di Newton e della derivata seconda. Il passo di Halley usa quindi gli stessi due valori erfcx, M⁺ = erfcx((h+t)/√2) e M⁻ = erfcx(−(h−t)/√2) (eq. (8), p. 3), e un logaritmo, come il passo log-prezzo diretto. Non serve alcun esponenziale aggiuntivo (p. 6). Una volta disponibili i due erfcx dalla valutazione dell'obiettivo, i rapporti richiedono solo aritmetica elementare.
- **Costo e ordine.** Le correzioni di Chebyshev e Halley costano poco più di un passo di Newton con le stesse chiamate a erfcx, ma hanno convergenza locale cubica alla radice semplice (p. 6).
  - Il Teorema A2 (p. 23) ribadisce "The local convergence at the root is cubic".
  - Il percorso di produzione usa tre passi a piena precisione (Sez. 3.3, p. 7).
  - Costi misurati (Tab. 6, p. 12): erfcx 5.9 ns, logaritmo 4.9 ns, esponenziale 3.8 ns, radice 0.7 ns, seed L3 19.6 ns.
  - I tre passi cubici dominano il percorso critico attraverso erfcx e logaritmi (Sez. 5.3, p. 11).

**Deduzione mia**
- C'è un'incoerenza di segno nel paper. L'eq. (4) definisce f = ln(1−c) − ln(1−c_target), mentre l'Introduzione (p. 1) e App. G usano ln(1−c_target) − ln(1−c).
- È innocua per Halley: η e λ sono invarianti per cambio di segno dell'obiettivo.

---

## D28

**Dalla fonte**
- LF2026, Sez. 3.2, p. 6: "The inverse normal CDF is evaluated by a piecewise rational approximation". I passi cubici successivi e la polish opzionale assorbono le differenze nell'ultimo bit introdotte da questa approssimazione.
- Il paper non nomina l'algoritmo specifico e non ne indica l'accuratezza.
- La Discussione (p. 12) nota solo che "a different inverse normal CDF would shift the absolute numbers" dei tempi.
- Clamp della probabilità (App. E, p. 20): l'implementazione "clamps p₃ to the open interval representable by doubles before evaluating the inverse normal CDF" e rifiuta denominatori non positivi o non finiti. Il paper non dà i valori numerici che delimitano il clamp.

**Informazione assente**
- Nome e accuratezza dell'approssimazione di Φ⁻¹ e valori numerici del clamp non sono nelle fonti.

**Deduzione mia**
- "Intervallo aperto rappresentabile dai double" suggerisce estremi come il più piccolo double positivo e il più grande double < 1. È una mia interpretazione, non un dato del paper.
- Lo strumento T1 usa Φ⁻¹ di SciPy (DV8) e un clamp esplicito (DV4), quindi differisce dichiaratamente dal paper su questo punto.

---

## D29

**Output dello strumento T1** (`call 0.04196019744216118 100 100.5 0.01 1`), riportato esattamente:
- outcome `OK`, status `OK`
- sigma `0.05000000000000019`, v `0.005000000000000019`
- message: "calcolato con il metodo documentato (Q4 e A41 aperti: nessun giudizio di accuratezza)"
- diagnostics:
  - x `-0.004987541511039051`, c `0.0004196019744216118`
  - was_itm `false`, branch `LOG_C_EULER_CHEBYSHEV`
  - seed_source `L3`, seed_repaired `false`, n_accepted_steps `3`
- iterates (il primo è il seed) `[0.0034138993136702054, 0.004843827014796508, 0.004999877690749106, 0.005000000000000019]`
- open_issues `["A41", "Q4"]`

**Dalla fonte**
- LF2026, App. A.3, p. 14: stesso caso Corners (S=100, K=100.5, T=0.01, σ=0.05, r=0), con x = −0.004987541511039051, v_ref = 0.005000000000000001, ln c = −7.776203975967922, c = 4.196019744216237×10⁻⁴.
- Il paper dice che il caso entra nel "near-ATM small-price seed branch" (c ≤ 5×10⁻⁴ e |x| < 0.01), non nel ramo microscopico di Bachelier (c ≤ 10⁻⁶ e |x| ≤ 10⁻⁸).
- Il paper non riporta per questo caso né il seed né la σ restituita da ThiopheneIV.
- Sez. 4.1 (p. 8) e Sez. 5.1 (p. 9): l'obiettivo erfcx/log può perdere bit relativi nei casi quasi ATM a bassissima volatilità, perché sottrae due erfcx vicini.
- Tab. 4 (p. 9): l'errore massimo di ThiopheneIV sul dataset Corners è 329 ulp.

**Confronto (deduzione mia)**
- Ramo: lo strumento usa Euler–Chebyshev su ln c (c ≤ 1/2), coerente con il paper.
- Seed: lo strumento usa la L3 (DV5: seed L3 per tutti gli input non esclusi). Il paper parla di un ramo di seed "near-ATM small-price" diverso, senza però darne la formula altrove. Su questo punto non c'è corrispondenza verificabile. La Fig. 3 (p. 7), del resto, descrive la L3 per tutti gli input non microscopici.
- Il c dell'input differisce dal c stampato nel paper di ~2.8×10⁻¹⁴ relativo, quindi il confronto a livello di ulp non è esatto.
- σ: 0.05000000000000019 contro 0.05. In v lo scarto è ~1.8×10⁻¹⁷ rispetto a v_ref, cioè circa 21 ulp, ben dentro il massimo di 329 ulp della Tab. 4 per Corners.
- L'ultimo iterato supera leggermente la radice. In aritmetica esatta il Teorema A1 lo esclude, quindi è un effetto di virgola mobile o di valutazione dell'obiettivo, compatibile con la perdita di bit descritta dal paper.
- Il penultimo iterato ha errore relativo ~2.4×10⁻⁵. Con convergenza cubica l'errore di metodo residuo dopo il terzo passo è dell'ordine di 10⁻¹⁴ o meno, compatibile con il problema aperto A41.

**Cosa dice lo strumento sull'affidabilità**
- Nulla di positivo. `OK` significa solo che i 3 passi sono stati completati: il messaggio dichiara esplicitamente "nessun giudizio di accuratezza".
- Restano aperti Q4 (criteri di accuratezza non definiti) e A41 (possibile piccolo errore di metodo dopo 3 passi).

**Stima mia separata (multiprecisione)**
- La radice esatta per il prezzo dato è σ ≈ 0.0500000000000000022. Lo scarto dello strumento è quindi ~3.7×10⁻¹⁵ relativo.

---

## D30

**Dalla fonte**
- **Sì, il teorema copre anche i prezzi alti.** Il Teorema A1 (LF2026, App. F, p. 21) vale per ogni x ≤ 0, v ∈ (0, v*) e c_target ∈ (0,1): il passo di Euler–Chebyshev su g(v) = ln b(x,v) − ln c_target soddisfa 0 < T(v) − v ≤ v* − v.
- La Remark A1 (p. 23) lo dice esplicitamente:
  - nessuno dei due lemmi (log-concavità, Lemma A1; disuguaglianza di curvatura (A13), Lemma A2) richiede di escludere i prezzi alti;
  - "the saturated-price regime c ≈ 1 is covered" per la trasformazione ln(c).
- **Perché si cambia obiettivo.** È una scelta di condizionamento, non una necessità del teorema.
  - Remark A1, p. 23: "The complementary ln(1 − c) branch is a separate conditioning choice and is not a consequence of this monotonicity theorem".
  - p. 3, dopo l'eq. (7): ln(1−c) "avoids the loss of scale in ln(c) near the upper price bound" con le stesse due valutazioni erfcx.
  - Sez. 3.3, p. 7: ln(1−c) serve "to avoid loss of scale when c > 1/2".
  - Esempi in App. A.3 (p. 14): con x = −10⁻⁶ e c = 0.9999 ThiopheneIV è a ~1.9 ulp dal riferimento, mentre una correzione di Newton sul prezzo diretto finisce a ~609 ulp.
- **Risultato che copre l'iterazione usata per i prezzi alti.** Per c > 1/2 ThiopheneIV usa Halley (eq. (16), p. 7) sull'obiettivo G(v) = ln Q* − ln Q(x,v), Q = 1 − b. Lo copre il Teorema A2 (App. G, p. 23): per ogni x ≤ 0, Q* ∈ (0,1) e v ∈ (0, v*) vale 0 < T_H(v) − v ≤ v* − v, gli iterati da qualunque v₀ ∈ (0, v*) sono monotoni crescenti, limitati da v* e convergenti, e la convergenza locale è cubica.
- La dimostrazione usa la convessità di G e la sua derivata di Schwarz negativa (eq. (A41)–(A42), p. 25): Halley su G è Newton sulla funzione concava Ψ = G/√G′ (eq. (A43)–(A48), p. 25). È un argomento diverso da quello di App. F (p. 23).

**Deduzione mia**
- Il seed L3 è un limite inferiore (CHS2024, Cor. 5.2, p. 7) e quindi soddisfa v₀ ∈ (0, v*) come richiede il Teorema A2.
- Entrambi i teoremi valgono in aritmetica esatta. Il cambio di obiettivo riguarda l'aritmetica finita: vicino a c = 1 la quantità piccola è 1 − c, e ln c ≈ −(1−c) perderebbe informazione relativa (p. 3, p. 7).
