# Risposte — T1 (LF2026, CHS2024)

Convenzioni: "LF2026" = Le Floc'h, *Faster Monotone Implied Volatility Solver*, arXiv v3; "CHS2024" = Choi, Huh, Su, arXiv v2. "p." = pagina del PDF. Dove due indicazioni di pagina per lo stesso risultato non coincidono lo segnalo esplicitamente.

---

## D01

**Dalla fonte**
- LF2026, p. 5, §2.2 (testo che accompagna la Figura 2, "pricing-formula monotonicity diagnostic"): il prezzo di Black **reale** è monotono nella volatilità totale, ma una particolare valutazione in doppia precisione **non è necessariamente monotona** quando l'input avanza di un ulp (definito lì come la distanza tra due double adiacenti al valore considerato). Il paper dice che questa distinzione "is highlighted in" un lavoro citato con chiave `lefloc2024monotonicity` (un lavoro di Le Floc'h del 2024 sulla monotonia). Il paper aggiunge che l'espansione (ramo "expanded Jäckel") serve a ridurre la cancellazione, ma la Figura 2 mostra che non va letta come garanzia di monotonia in virgola mobile.
- LF2026, p. 4, §2.2 (testo della Figura 1 e della Figura 2): anche quando le tre formule (CDF da manuale, eq. (3); formula erfcx/log normalizzata in beta, eq. (5); ramo espanso alla Jäckel, App. C) sono accurate in termini assoluti, la sequenza dei prezzi in doppia precisione non è necessariamente monotona sotto incrementi successivi di un ulp della volatilità totale. "This happens for the CDF, beta-normalised erfcx/log, and expanded Jäckel-style evaluations"; una precisione più alta riduce la cancellazione ma non trasforma una valutazione arrotondata nella funzione reale monotona.
- LF2026, p. 4, Tabella 1 (diagnostica di prezzo): le formule con meno cancellazione riducono l'errore relativo massimo su 512 double successivi di v (per esempio, caso "Monotonicity diagnostic, v = 5%": CDF 2.7e-14, erfcx/log 1.7e-14, expanded Jäckel 7.1e-16). Quindi l'**accuratezza** migliora, ma la **monotonia** in floating point non è garantita.
- La monotonia del prezzo reale è usata anche altrove: LF2026, p. 24, App. G (dimostrazione del Theorem A2), dove Q = 1 − c è strettamente decrescente perché la vega φ(d₁) è positiva.

**Deduzione mia**
- Risposta sintetica: no, la valutazione in double non è garantita monotona; formule con meno cancellazione (erfcx/log, ramo espanso) migliorano l'accuratezza ma non cambiano la conclusione: la non-monotonia a livello di ulp resta per tutte e tre.
- Il riferimento bibliografico completo dietro la chiave `lefloc2024monotonicity` (titolo, sede) non compare nelle fonti a mia disposizione: so solo che è citato come la fonte che mette in evidenza la distinzione.

---

## D02

**Dalla fonte**
- CHS2024, §2.2 "Bounds from Tehranchi (2016)", **Proposition 1** (attribuita a Tehranchi 2016, Prop. 4.3). Pagina: il passaggio verbatim è indicato a p. 2 del PDF; un'altra indicazione per lo stesso enunciato dice p. 3. Segnalo la discrepanza; il passaggio con il testo LaTeX è a p. 2. CHS dicono anche di voler evidenziare la ridondanza tra i limiti inferiori di Tehranchi.
- Formule (prezzo normalizzato c, k = |log(F/K)| ≥ 0, σ = volatilità totale):
  - L₁(c) = −2 Φ⁻¹((1 − c)/2) = 2 Φ⁻¹((1 + c)/2);
  - U₁(c) = −2 Φ⁻¹((1 − c)/(1 + eᵏ)) = 2 Φ⁻¹((c + eᵏ)/(1 + eᵏ)),
  con L₁(c) ≤ σ ≤ U₁(c).
- Argomento finanziario (dimostrazione della Prop. 1):
  - **Limite inferiore L₁**: un'opzione at-the-money (k = 0) vale più di un'opzione out-of-the-money con la stessa volatilità: c = c(σ) ≤ c(σ; k=0) = Φ(σ/2) − Φ(−σ/2) = 1 − 2Φ(−σ/2); invertendo si ottiene L₁.
  - **Limite superiore U₁**: si immagina un detentore che esercita "in modo sbagliato" quando S_T ≥ K* (con K* diverso dallo strike K); il payoff (S_T − K)·1{S_T ≥ K*} ≤ (S_T − K)⁺, con uguaglianza solo per K* = K. Con K* = F si ottiene E[(S_T − K)1{S_T≥F}] = 1 − (1 + eᵏ)Φ(−σ/2) ≤ c, da cui U₁.
- CHS2024, p. 7, Corollary 5.2 (L₃): la dimostrazione di L₃ usa proprio U₁ della Prop. 1 e la monotonia in k del rapporto prezzo/delta (Lemma 1, p. 5).

**Deduzione mia**
- I limiti "più semplici" sono quindi L₁ e U₁ di Tehranchi; il primo è un argomento di monotonia del prezzo nella moneyness (ATM ≥ OTM), il secondo un argomento di esercizio subottimale (payoff dominato).

---

## D03

**Dalla fonte**
- **LF2026**: App. F, **Lemma A1** ("log-concavity of b in v"), p. 21, eq. (A10)–(A12): il prezzo nero normalizzato b(x,v) è log-concavo in v, cioè g''(v) ≤ 0 per ogni x ≤ 0, v > 0. Dimostrazione: con a(v) = f'(v)/f(v) = k²/v³ − v/4 (f = φ(d₁) = vega), si ha q = g''/g' = a − y (y = g' = f/b). Si pone H(v) = f(v) − a(v) b(x,v); allora H'(v) = β(v) b(x,v) con β = −a' = 3k²/v⁴ + 1/4 > 0. Per v ↓ 0, H ha limite non negativo (0 per k > 0 tramite espansione di Mills; φ(0) per k = 0). Poiché H' > 0, H ≥ 0, cioè y ≥ a, quindi q ≤ 0 e g'' ≤ 0.
  - Uso: serve a dimostrare il **Theorem A1** (App. F, p. 20–21, eq. (A7)–(A9); dimostrazione p. 22–23, eq. (A19)–(A24)), cioè la convergenza monotona dal basso del **metodo di Euler–Chebyshev** sull'obiettivo ln c a partire dal seed L3. In particolare la disuguaglianza sinistra T(v) > v segue da q ≤ 0 e η > 0 (p. 23); la Remark successiva (p. 23) ripete che l'unico prerequisito oltre al seed di Choi è la log-concavità (Lemma A1) più la disuguaglianza scalare (Lemma "scalar").
- **CHS2024**: §3.2, **Lemma 2** (rapporto prezzo/vega crescente in σ) e **Proposition 6** (NR sull'obiettivo logaritmico). Pagina: il passaggio verbatim è indicato a p. 10 del PDF; un'altra indicazione per la Proposition 6 dice p. 9 (discrepanza segnalata). Il Lemma 2 afferma che c(σ)/vega(σ) = R(−d₁) − R(−d₂) è monotona crescente in σ > 0; dimostrazione: derivata positiva perché R (rapporto di Mills) è decrescente e convessa e d₂ < 0. Nella dimostrazione della Proposition 6: "From Lemma 2, g(y) is strictly increasing and concave (i.e., c(σ) is log-concave)"; quindi l'iterazione **Newton–Raphson** sull'obiettivo logaritmico partendo da un limite inferiore converge a σ dal basso.

**Deduzione mia**
- Equivalenza: sì, nel contenuto. In CHS σ è la deviazione standard Σ√T (cioè la volatilità totale) e c(σ) = Φ(d₁) − eᵏΦ(d₂) con d₁,₂ = −k/σ ± σ/2 (CHS p. 2, §2.1); in LF c(x,v) = Φ(x/v + v/2) − e⁻ˣΦ(x/v − v/2) (LF eq. (3), p. 2). Con x = −k le due funzioni coincidono, quindi "log c concava in σ" (CHS) e "log b concava in v" (LF) sono la stessa proprietà sullo stesso dominio (prezzo OTM, k ≥ 0).
- Differenze: (i) argomento di dimostrazione — CHS passano dalla monotonia del rapporto prezzo/vega (g' = 1/(prezzo/vega) decrescente), usando proprietà del rapporto di Mills R; LF usano la funzione ausiliaria H = f − a·b, con H' = β b > 0 e un'analisi del limite per v ↓ 0. (ii) metodo servito — CHS: Newton–Raphson sul log-prezzo; LF: Euler–Chebyshev del terzo ordine sul log-prezzo, dove la log-concavità basta solo per T(v) > v, mentre la non-overshoot richiede in più il Lemma scalare (3g''² − g'g''' ≥ 0). (iii) CHS scrivono "strictly increasing and concave", LF scrivono g'' ≤ 0 (forma non stretta nell'enunciato).

---

## D04

**Dalla fonte**
- LF2026, p. 1, §1 (Introduction): "Choi, Huh, and Su derive implied-volatility bounds from option-delta inequalities and prove monotone convergence of Newton's method from their lower bounds."
- CHS2024, §3.2, **Proposition 6** (p. 10 secondo il passaggio verbatim; p. 9 secondo un'altra indicazione):
  - **Metodo**: Newton–Raphson, σₙ₊₁ = G(σₙ), con G(y) = y + [d₁(y)²/2 − log P_V(y) + log(c√(2π))]·P_V(y), dove P_V è il rapporto prezzo/vega.
  - **Funzione obiettivo**: obiettivo logaritmico (eq. "root_log"), g(y) = log φ(d₁(y)) + log P_V(y) − log c, cioè log del prezzo meno log c; g'(y) = vega/prezzo = 1/P_V(y).
  - **Condizione sul valore iniziale**: "if a lower bound is used as the initial guess, σ₀ ≤ σ" (qualsiasi limite inferiore, non solo L₃).
  - **Argomento**: dal Lemma 2, g è strettamente crescente e concava (prezzo log-concavo); quindi NR da un limite inferiore converge sempre a σ dal basso.
  - Nella §3.3 (p. 10) CHS scelgono L₃ (Corollary 5.2) come σ₀ per compromesso tra precisione e costo, e osservano che L₃ migliorato con due iterazioni (σ₂ = G∘G∘L₃) è nel complesso migliore di L_U23.
- ThiopheneIV: LF2026, p. 6, §3.3, eq. (15): Euler–Chebyshev su ln c (c ≤ 1/2); eq. (16): Halley su ln(1 − c) (c > 1/2); tre passi (p. 7). Il seed è L3 (§3.2, p. 6, eq. (14)). Il polish opzionale ThiopheneIV+ è **un** passo di Newton sul residuo del prezzo β = c e^{x/2} (non sul log-prezzo), solo per c ≤ 1/2 (§3.4, p. 7; App. C, p. 18).

**Deduzione mia**
- La sintesi di LF2026 è sostanzialmente corretta ma imprecisa su due punti: (1) non dice che il Newton è applicato all'**obiettivo logaritmico** (su cui poggia tutta la dimostrazione via log-concavità); (2) "from their lower bounds" restringe ai limiti di CHS, mentre la Proposition 6 vale per qualsiasi σ₀ ≤ σ. "Monotone" è coerente con "converges to σ from below", anche se CHS non usano la parola "monotone" nel passaggio riportato. Noto anche che la dimostrazione di CHS è molto sintetica (due righe), mentre LF scrivono dimostrazioni dettagliate per i propri metodi.
- ThiopheneIV **non** usa il metodo di CHS: prende da CHS solo il seed L3 e la proprietà di limite inferiore; il raffinamento è Euler–Chebyshev/Halley (terzo ordine). L'unico passo di Newton (polish di ThiopheneIV+) è su un obiettivo diverso (residuo in β) e, per LF stesso (p. 11, §5.2), il risultato con polish non è più garantito come limite inferiore.

---

## D05

**Dalla fonte**
- LF2026, p. 14, App. A.3 ("Concrete worked examples"): per il caso Corners near-ATM S = 100, K = 100.5, T = 0.01, σ = 0.05, r = 0 il paper riporta F = 100, eˣ = 0.9950248756218906, x = −0.004987541511039051, v_ref = 0.005000000000000001, ln c = −7.776203975967922, c = 4.196019744216237×10⁻⁴, e afferma che il caso "enters the **near-ATM small-price seed branch** (c ≤ 5×10⁻⁴ and |x| < 0.01), not the microscopic Bachelier branch (c ≤ 10⁻⁶ and |x| ≤ 10⁻⁸)".
- Altre parti del paper:
  - §3.5, p. 7, didascalia della Figura 3: "The tiny near-ATM guard is tested first. For all remaining inputs the solver forms a Choi L3 seed and repairs it only if it is invalid or non-finite."
  - §3.2, p. 6, e App. E, p. 20: il seed L3 è il punto d'ingresso; per k = 0 si usa (A5) e, per c < 10⁻⁴, la serie (A6).
  - App. B.2, p. 16 ("Choi seed repair"): "The Choi L3 formula is the intended non-Bachelier entry point"; la riparazione si usa **solo** se il seed L3 è non finito o non positivo; il suo ramo near-ATM usa v₀ = √(x² + 2πc²) per c < **10⁻⁴** e |x| < 0.01. Non viene mai raggiunta nel benchmark.
  - App. B.1, p. 15: il ramo microscopico (c ≤ 10⁻⁶, |x| ≤ 10⁻⁸) è "deliberately narrower than the ordinary near-ATM small-price seed".
  - Abstract, p. 1: il solver "starts from the simple Choi–Huh–Su L3 lower-bound seed".

**Deduzione mia**
- Secondo l'App. A.3 il caso usa un "near-ATM small-price seed branch" con soglia c ≤ 5×10⁻⁴, |x| < 0.01; non il ramo Bachelier microscopico (c = 4.2×10⁻⁴ ≫ 10⁻⁶ e |x| ≈ 5×10⁻³ ≫ 10⁻⁸).
- Le parti del paper **non sono coerenti**: (i) la Figura 3, l'abstract, la §3.2 e l'App. B.2 dicono che, a parte il ramo microscopico, tutti gli input ricevono il seed L3, riparato solo se non valido; per questo caso L3 è finito e positivo, quindi in base a quelle sezioni il seed dovrebbe essere L3. (ii) La soglia 5×10⁻⁴ dell'App. A.3 non compare in nessun'altra sezione disponibile; le soglie "small-price" descritte altrove sono 10⁻⁴ (serie ATM (A6), valida solo per k = 0; ramo near-ATM della riparazione, attivo solo se L3 fallisce). Con c = 4.2×10⁻⁴ nessuna di queste due regole si applicherebbe comunque. (iii) L'App. B.1 parla di un "ordinary near-ATM small-price seed" come se fosse un ramo stabile, senza definirlo.
- Quindi il paper non permette di stabilire in modo univoco quale seed usa ThiopheneIV per questo caso: L3 secondo il corpo del testo e le App. B/E, un seed "near-ATM small-price" non specificato secondo l'App. A.3.

**Scelta di implementazione**
- Lo strumento T1 documenta la deviazione DV5 "Seed L3 per tutti gli input non esclusi", cioè segue la lettura del corpo del testo e della Figura 3. È una scelta da confermare, non un fatto della fonte.

---

## D06

**Output dello strumento T1** (`put 97.0 100 200 0.01 0.97`), riportato esattamente:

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
- LF2026, p. 2, §2.1: una put è ITM quando F < K; per una put ITM il valore OTM è C_OTM = P − (K − F); x = ln(F*/K*) ≤ 0, c = C_OTM/F* (eq. (1)); P e C sono prezzi **non scontati**.
- CHS2024, p. 2, §2.1: il prezzo standardizzato è una biiezione tra σ ∈ (0, ∞) e c ∈ (0, 1); la volatilità implicita esiste per 0 < c < 1.
- LF2026, p. 1, §1: "nearly in-the-money prices can lose time value before the solver is called".

**Deduzione mia**
- Prezzo non scontato P = 97.0/0.97 = 100 = K − F = valore intrinseco. Quindi C_OTM = 0 e c = 0: il prezzo coincide con il limite inferiore di non arbitraggio, senza valore temporale. Nessuna volatilità implicita positiva può riprodurlo (al limite corrisponderebbe a σ → 0). Lo strumento lo classifica correttamente come NOT_INVERTIBLE / BELOW_INTRINSIC (la condizione c ≤ 0 include il caso di uguaglianza); x = ln(100/200) = −0.693… coincide con l'output.
- Non c'è nessun seed, ramo o passo (branch e seed_source vuoti, 0 passi). `itm_amplification` = 1.0 è il valore restituito dallo strumento; con c = 0 non lo interpreto come un'informazione sull'amplificazione dell'errore.
- Interpretazione pratica: la quotazione non contiene informazione sulla volatilità. Potrebbe essere un prezzo arrotondato o "piatto" sull'intrinseco; in quel caso conviene usare la quotazione OTM equivalente (call con stesso strike) se disponibile.

---

## D07

**Dalla fonte**
- L'informazione non è nelle fonti a mia disposizione. Non ho trovato né la figura di LF2026 sulla convergenza a log-moneyness fissata né i valori numerici degli errori per i singoli passi di raffinamento (x = −0.1, v = 0.1). Le fonti disponibili descrivono solo qualitativamente la convergenza: monotona dal basso (Theorem A1, p. 21; Theorem A2, p. 24) e cubica locale (p. 6, §3.1; p. 23).

**Deduzione mia**
- Non riporto nessun numero: un "errore relativo esatto dopo il secondo passo" andrebbe letto dalla figura o da dati tabulati, che non ho. Non lo ricavo con calcoli miei, per non sostituire un valore della fonte con una stima.

---

## D08

**Dalla fonte**
- **CHS2024**, p. 7, **Remark 5.2** (dopo il Corollary 5.2): "unlike L₂(c), L₃(c) becomes exact when k = 0 (ATM)"; anzi tutti i limiti tranne L₂ e U₂ sono esatti per k = 0: L₁ = L₃ = L_U23 = σ = U₂₃ = U₃ = U₁. CHS2024, p. 2, eq. (1): d₁⁻¹(x) = x + √(x² + 2k), che per k = 0 vale 2(x)⁺.
- **LF2026**, App. E, p. 20:
  - eq. (A5): per k = 0 la probabilità (A2) si riduce a p₃ = (1 + c)/2 e il prezzo di Black è c = 2Φ(v/2) − 1; quindi v_ATM = 2Φ⁻¹((1 + c)/2);
  - eq. (A6): per prezzi piccoli, v_ATM ≈ √(2π)·c·(1 + πc²/12), per c < 10⁻⁴, "to avoid spending an inverse-normal evaluation on an almost linear case";
  - se un passo produce un seed non finito o non positivo si ricade sul safeguard asintotico (App. B.2).
- Altri rami rilevanti per l'ATM esatto:
  - LF2026, App. B.1, p. 15: il ramo Bachelier microscopico si attiva per c ≤ 10⁻⁶, |x| ≤ 10⁻⁸, x ≤ 0. Il guard near-ATM è testato per primo (Figura 3, p. 7). Il ramo usa l'approssimazione razionale di Bachelier di Le Floc'h più due correzioni di Newton, oppure un'uscita deep-tail che richiede m > 0.
  - App. B.2, p. 16: il ramo di riparazione near-ATM usa v₀ = √(x² + 2πc²) (c < 10⁻⁴, |x| < 0.01); come tutti i rami di riparazione è "outside the real-arithmetic convergence proof".

**Dimostrato / non dimostrato**
- Dimostrato (CHS): L₃ è un limite inferiore (Corollary 5.2, p. 7). L'esattezza per k = 0 è enunciata in una Remark, senza dimostrazione separata.
- Dimostrato (LF): convergenza monotona dal seed in aritmetica reale (Theorem A1, A2). La riduzione (A5) è una derivazione algebrica esplicita.
- Non dimostrato nelle fonti: l'accuratezza e il segno della serie (A6) (solo "≈", nessuna stima d'errore né prova che resti ≤ v*); il ramo Bachelier microscopico; i rami di riparazione (dichiarati fuori dalla prova).

**Deduzione mia**
- L'esattezza di L₃ all'ATM si verifica in una riga: p₃ = c(c+1)/(2c) = (1+c)/2 e d₁⁻¹(z) = 2z (per z > 0), quindi L₃ = 2Φ⁻¹((1+c)/2) = L₁, che inverte esattamente c = 2Φ(σ/2) − 1. Coincide con la (A5) di LF.
- Per x = 0 esatto, il percorso di LF dipende da c: c ≤ 10⁻⁶ → ramo Bachelier microscopico (non L3); 10⁻⁶ < c < 10⁻⁴ → serie (A6); c ≥ 10⁻⁴ → (A5).
- (Ragionamento mio, non dalle fonti) La (A6) coincide con i primi due termini dello sviluppo in serie di 2Φ⁻¹((1+c)/2) = 2√2·erf⁻¹(c). Poiché i termini omessi sono positivi, la troncatura dovrebbe restare sotto il valore esatto in aritmetica reale. Le fonti non lo affermano né lo dimostrano.

**Scelta di implementazione**
- Lo strumento T1 esclude il dominio microscopico (DV1, OUT_OF_SCOPE) e usa "L3_ATM" / "L3_ATM_SERIES" come `seed_source`, in linea con (A5)/(A6).

---

## D09

**Dalla fonte**
- LF2026, p. 2, §2.2 ("Tail-Log Objective and erfcx Decomposition"): "Following Jäckel [jaeckel2017] and Choi et al. [choi2023], the iteration is performed in logarithmic price space rather than on the raw price residual." Il lavoro di Jäckel è *Let's Be Rational* (LF2026, p. 1, §1, chiave `jaeckel2017`). LF lo descrive come "the natural reference implementation", che combina prezzi normalizzati, asintotiche per regione, **obiettivi complementari** e iterazioni scelte con cura.
- LF2026, eq. (4), p. 2: ThiopheneIV usa "the smaller tail": f(v) = ln c(x,v) − ln c_target se c_target ≤ 1/2; f(v) = ln(1 − c(x,v)) − ln(1 − c_target) se c_target > 1/2. Euler–Chebyshev su ln c, Halley su ln(1 − c) (p. 3, §2.2; eq. (15)–(16), p. 6–7).
- CHS2024, §3.2, Proposition 6 (p. 10/p. 9, vedi D04): obiettivo logaritmico g(y) = log φ(d₁(y)) + log P_V(y) − log c, cioè log del prezzo meno log c, risolto con Newton–Raphson, per tutti i prezzi.
- **Che cosa CHS2024 attribuiscono a Jäckel**: il passaggio in cui CHS citano Jäckel a proposito del log-prezzo non è nelle fonti a mia disposizione, quindi non posso riportare né quale lavoro di Jäckel citino né che cosa gli attribuiscano.

**Deduzione mia**
- Differenza tra gli obiettivi: CHS usano un solo obiettivo, log c, su tutto (0,1), con Newton (secondo ordine). ThiopheneIV usa due obiettivi: log c per c ≤ 1/2 e log(1 − c) per c > 1/2 (scelta "della coda più piccola", che LF attribuisce in parte a Jäckel tramite gli "obiettivi complementari") con metodi del terzo ordine. LF dice che ln(1 − c) evita la perdita di scala di ln c vicino al limite superiore (p. 3). LF osserva anche che la monotonia dimostrata per ln c vale per ogni c ∈ (0,1), e che il ramo ln(1 − c) è una scelta di condizionamento, non una conseguenza di quel teorema (Remark, p. 23).
- Inoltre LF calcola ln c tramite la decomposizione erfcx (Proposition 1, eq. (5)–(6)), mentre CHS valutano P_V tramite erfcx (via R(x) = √(π/2)·erfcx(x/√2), p. 10).

---

## D10

**Dalla fonte**
- LF2026, App. G ("Monotone Halley Convergence for the Complementary Objective"), p. 23–24:
  - Q(x,v) = 1 − b(x,v); per Q* ∈ (0,1) l'obiettivo complementare **crescente** è G(v) = ln Q* − ln Q(x,v) (p. 23); per v < v* si ha G(v) < 0.
  - η(v) = −G(v)/G'(v), R(v) = G''(v)/G'(v); λ(v) = G G''/[G']² = −R(v)η(v) (p. 24).
  - **Mappa di Halley** (label `eq:halley-loggap-map`, p. 24), nelle tre forme equivalenti:
    T_H(v) = v − (G/G') / (1 − ½·G G''/[G']²) = v + η(v)/(1 − ½λ(v)) = v + η(v)/(1 + ½R(v)η(v)).
  - Theorem A2 (p. 24): per ogni x ≤ 0, Q* ∈ (0,1), v ∈ (0, v*): 0 < T_H(v) − v ≤ v* − v; convergenza monotona crescente e cubica locale. Le equazioni dell'App. G che contengono il Theorem A2 sono numerate (A25)–(A29).
- Corpo del testo, LF2026, §3.3, **eq. (16)**, p. 7: v_{n+1} = v_n + η_n/(1 − ½λ_n), con η_n = −(ℓ_q(v_n) − ℓ_q(v*))/ℓ_q'(v_n) > 0 e λ_n = (ℓ_q(v_n) − ℓ_q(v*))·ℓ_q''(v_n)/[ℓ_q'(v_n)]², dove ℓ_q(v) = ln(1 − c(x,v)) (§3.1, p. 6, eq. (12)–(13)).

**Deduzione mia**
- Numero di equazione: le fonti indicano solo l'intervallo (A25)–(A29) per l'App. G. Contando le equazioni numerate nell'ordine in cui compaiono (Q → (A25), G → (A26), η e R → (A27), mappa T_H → (A28), disuguaglianza del teorema → (A29)), la mappa di Halley dovrebbe essere la **(A28)**, p. 24. È una mia ricostruzione dal conteggio, non un numero letto direttamente.
- Perché il passo coincide: sia φ(v) = ℓ_q(v) − ℓ_q(v*) l'obiettivo del corpo del testo; allora G = −φ. η e λ sono invarianti se si moltiplica l'obiettivo per una costante non nulla (qui −1):
  - η_G = −G/G' = −(−φ)/(−φ') = −φ/φ' = η_φ;
  - λ_G = G·G''/(G')² = (−φ)(−φ'')/(φ')² = φ φ''/(φ')² = λ_φ.
  Il passo di Halley dipende solo da η e λ, quindi è lo stesso. In generale i metodi di Newton/Halley sono invarianti per riscalamento costante della funzione di cui si cerca lo zero; cambiare segno cambia solo la monotonia dell'obiettivo (crescente G, decrescente ℓ_q), non lo zero né il passo. Nel corpo il segno di η_n > 0 è coerente: ℓ_q è decrescente, quindi per v_n < v* il numeratore è positivo e ℓ_q' < 0.

---

## D11

**Dalla fonte**
- LF2026, p. 3, §2.2, **Remark 1**: "The scaled complementary error function erfcx(z) = e^{z²} erfc(z) is bounded and positive for all real z. Consequently, the difference N⁺ − N⁻ remains computable even when the price itself would underflow to zero in double precision." È la ragione principale della forma log-prezzo: l'obiettivo resta ben definito e liscio per opzioni arbitrariamente OTM.
- Proposition 1 (p. 3, eq. (5)–(6)): N⁺ = erfcx(−(h+t)/√2), N⁻ = erfcx(−(h−t)/√2), con h = x/v, t = v/2, x ≤ 0, v > 0. Proposition 2 (p. 3): M⁺ = erfcx((h+t)/√2), M⁻ = erfcx(−(h−t)/√2).
- LF2026, p. 4, §2.2: erfcx deve essere un'implementazione di qualità, "not the literal product e^{z²}erfc(z) in the positive tail".

**Deduzione mia** (non dalle fonti)
- "Positiva per ogni z reale": corretto.
- "Limitata per ogni z reale": **non corretto**. erfcx è limitata solo su semirette [a, ∞) (per esempio 0 < erfcx(z) ≤ 1 per z ≥ 0). Per z → −∞, erfcx(z) = 2e^{z²} − erfcx(−z) cresce come 2e^{z²}, senza limite.
- Dominio degli argomenti della Proposition 1:
  - N⁻: argomento −(h−t)/√2 = (v/2 − x/v)/√2 > 0 sempre (x ≤ 0). Quindi N⁻ ∈ (0,1]: qui l'affermazione è vera.
  - N⁺: argomento −(h+t)/√2 = −d₁/√2. È negativo quando d₁ > 0, cioè v > √(2k) = √(−2x). In quella regione N⁺ ≈ 2e^{d₁²/2}, non limitata; in double va in overflow per d₁²/2 ≳ 709 (d₁ ≳ 37.7, cioè volatilità totali molto grandi; per k = 0, v ≳ 75). Il prodotto con e^{−(h²+t²)/2} resta finito in aritmetica reale, ma il calcolo separato dei fattori può saturare.
  - Analogamente M⁺ (Proposition 2) ha argomento d₁/√2, negativo per v < √(2k).
- Nel regime che motiva la Remark (OTM profondo, d₁ < 0) entrambi gli argomenti di N^± sono positivi, quindi N^± ∈ (0,1] e la conseguenza pratica (differenza calcolabile senza underflow) è sostanzialmente valida. Resta però possibile la cancellazione relativa quando N⁺ ≈ N⁻.
- Formulazione corretta: "positiva su ℝ e limitata su [0,∞) (o su ogni semiretta [a,∞))".

---

## D12

**Dalla fonte**
- La tabella principale di accuratezza di LF2026 (`tab:accuracy`, citata a p. 11, §5.2, e dall'App. C, p. 17) non è nelle fonti a mia disposizione. Non posso quindi riportare gli errori massimi sul dataset "Market" per i tre solver confrontati.
- Informazioni collegate disponibili:
  - LF2026, App. D ("Erfcx Implementation Impact"), p. 19, Tabella `tab:accuracy_erfcx`, didascalia "Accuracy against **rounded multiprecision Black reference prices** by dataset, using different implementations of erfc and erfcx". Unità: "**max error (ulp of reference total volatility)**". Colonna Market:
    - ThiopheneIV: Cody 520, Commons 177, Johnson 1210;
    - ThiopheneIV+: Cody 30, Commons 29, Johnson 29.
    Questa tabella confronta implementazioni di erfcx per ThiopheneIV/ThiopheneIV+. Non è la tabella principale e non contiene il terzo solver.
  - Definizione di ulp: LF2026, p. 5, §2.2: "unit in the last place, the spacing between adjacent double-precision numbers at the value under discussion"; qui il valore è la volatilità totale di riferimento.
  - LF2026, p. 11, §5.2: il polish riduce il residuo rispetto al prezzo di riferimento "expanded Jäckel", con un costo incrementale visibile nel blocco di latenza della Tabella `tab:accuracy`.

**Deduzione mia**
- L'unità e la base dei prezzi di input della tabella principale sono probabilmente le stesse dell'App. D (ulp della volatilità totale di riferimento; prezzi multiprecisione arrotondati a double), ma non posso verificarlo. Non indico il terzo solver né valori per la tabella principale.

---

## D13

**Dalla fonte**
- Condizioni della garanzia:
  - CHS2024, p. 7, Corollary 5.2: per un prezzo standardizzato c (OTM, k ≥ 0, c ∈ (0,1)), L₃(c) = d₁⁻¹∘Φ⁻¹(c(c+eᵏ)/(2c+eᵏ−1)) ≤ σ. La dimostrazione usa U₁ (Prop. 1) e la monotonia del rapporto prezzo/delta (Lemma 1, p. 5), con Φ⁻¹ e d₁⁻¹ esatti.
  - LF2026, App. F, p. 21: "Choi et al. prove the lower-bound property: 0 < v₀ ≤ v* for all admissible (x, c)". Abstract, p. 1, e §6, p. 12: "in exact/real arithmetic".
- Elementi del calcolo di LF2026 fuori da queste condizioni:
  - Φ⁻¹ calcolata con un'approssimazione razionale a tratti (§3.2, p. 6);
  - p₃ forzato (clamp) nell'intervallo aperto rappresentabile in double, con rifiuto dei denominatori non positivi o non finiti (App. E, p. 20);
  - serie ATM approssimata (A6) per c < 10⁻⁴ (App. E, p. 20);
  - rami di riparazione del seed (App. B.2, p. 16): v₀ = √(x² + 2πc²), seed asintotico OTM, fallback √(2|x|), floor 10⁻¹⁰;
  - ramo Bachelier microscopico (App. B.1, p. 15), che non usa L3;
  - "near-ATM small-price seed branch" menzionato in App. A.3 (p. 14; vedi D05);
  - valutazione in double dell'obiettivo, non monotona a livello di ulp (§2.2, p. 4–5);
  - polish ThiopheneIV+ (§3.4, p. 7).
- Che cosa afferma LF2026 sulle conseguenze:
  - §3.2, p. 6: "subsequent cubic steps and the optional Jäckel–Newton polish absorb the last-bit differences introduced by that approximation" (della Φ⁻¹).
  - App. B.2, p. 16: i rami di riparazione "are outside the real-arithmetic convergence proof; their role is only to ensure that rounded or adversarial inputs still reach a finite positive starting point"; la riparazione non viene raggiunta nel benchmark.
  - §6, p. 12: i rami di guardia "do not contradict the convergence theorem; they protect the preconditions under which the theorem and the floating-point evaluation are useful".
  - §5.2, p. 11: la piccola media non nulla di ThiopheneIV+ è "a floating-point effect, not evidence that the polished method remains a lower bound".

**Deduzione mia**
- Le fonti non dicono che cosa succede se, per effetto di questi elementi, il seed finisce sopra la radice (v₀ > v*). I teoremi A1/A2 coprono solo v ∈ (0, v*): sopra la radice la monotonia e la non-overshoot non sono dimostrate. La frase "absorb the last-bit differences" è un'affermazione empirica, non una garanzia.
- In sintesi, la garanzia di limite inferiore vale per il seed L3 calcolato esattamente su prezzi ammissibili (c ∈ (0,1), x ≤ 0). Nel solver in double vale solo approssimativamente, e non vale affatto per i rami alternativi (Bachelier, riparazione, eventuale seed near-ATM di A.3).

**Scelta di implementazione**
- Lo strumento T1 dichiara le deviazioni DV2–DV4 (forme equivalenti di p₃, complemento per p₃ > 1/2, clamp esplicito) e DV8 (Φ⁻¹ di SciPy). Sono anch'esse fuori dalle condizioni esatte.

---

## D14

**Dalla fonte**
- CHS2024, p. 10, §3.3 ("Numerical Experiment"): P_V è valutato tramite erfcx, con R(x) = √(π/2)·erfcx(x/√2), "because a fast evaluation algorithm [Johnson 2015, Faddeeva] is available in Python **scipy** package". Il costo di un'iterazione log-NR è quindi simile a quello di un NR "naive". CHS non riportano misure di accuratezza di erfcx.
- LF2026, p. 4, §2.2:
  - erfcx deve essere un'implementazione di alta qualità, non il prodotto letterale e^{z²}erfc(z) nella coda positiva;
  - le implementazioni di **Apache Commons Numbers** sono le più accurate;
  - quella di **Cody** (Netlib) è "nearly as good";
  - quella di **Johnson** in *Julia* `SpecialFunctions.jl` "is less accurate, but may still be satisfactory (especially with the polishing step)".
- LF2026, App. D, p. 19, Tabella `tab:accuracy_erfcx` (max error in ulp della volatilità totale di riferimento, prezzi multiprecisione arrotondati), per esempio:
  - ThiopheneIV, Market: Cody 520 / Commons 177 / Johnson 1210; CLY-3D: 190 / 133 / 400;
  - ThiopheneIV+, Market: 30 / 29 / 29; CLY-3D: 23 / 23 / 22.
  Testo: "The polished ThiopheneIV+ path is robust across erfcx choices. The unpolished fast solver is where Apache Commons implementation is clearly better."
- LF2026, p. 3–4 (Tabella 1): nella diagnostica di prezzo il percorso erfcx/log usa Apache Commons Numbers.

**Deduzione mia**
- Confronto diretto: no, o solo in parte.
  1. CHS usano SciPy (Python); LF testano la versione Julia (`SpecialFunctions.jl`) attribuita a Johnson. Entrambe sono ricondotte a Johnson, ma le fonti non dicono che siano lo stesso codice o abbiano la stessa accuratezza. Le tabelle stampate di LF non contengono SciPy.
  2. CHS non misurano l'accuratezza di erfcx né del solver in ulp; motivano erfcx solo con il costo.
  3. I solver sono diversi (NR sul log-prezzo con σ₂ = G∘G∘L₃ in CHS; Euler–Chebyshev/Halley a tre passi, con o senza polish, in LF), così come i dataset e le metriche.
  L'unica conclusione trasferibile, con cautela, è che un erfcx "tipo Johnson" pesa di più su un solver senza polish (in LF fino a circa 7× l'errore massimo di Commons sul dataset Market) che su un solver con polish.
- Nel sorgente LaTeX di LF c'è un commento **non stampato** su un'osservazione relativa a SciPy erfcx nella diagnostica a un ulp. Non fa parte del paper pubblicato, quindi non lo uso come affermazione della fonte.

**Scelta di implementazione**
- Lo strumento T1 usa erfc/erfcx e Φ⁻¹ di SciPy (DV8) e nessun polish (DV7): è la combinazione per cui LF segnalano la maggiore sensibilità all'implementazione di erfcx. SciPy però non è testata nelle tabelle di LF, quindi la sua accuratezza in questo contesto resta da verificare.
