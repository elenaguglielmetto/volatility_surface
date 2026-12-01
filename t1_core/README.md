# `t1_core/` — ThiopheneIV-core (prototipo di ricerca, T1)

*Creato il 2026-11-13 secondo `method_specs/T1_IMPLEMENTATION_READINESS.md` (passi 2 e 3; passi 4, 5 e 6 il 2026-11-15). Codice **nuovo e isolato**: il codice preliminare in `t1_iv_inversion/` non è stato toccato. Nessun benchmark.*

| Percorso | Contenuto |
|---|---|
| `reference/LF2026_reference_cases.md` / `.json` | **Passo 2.** Casi di riferimento RC01–RC09 dal paper, con pagina, righe LaTeX e frammenti verbatim; separazione tra PUBBLICATO e CALCOLATO; perimetro |
| `reference/verify_reference_cases.py` → `LF2026_reference_cases_mp_check.json` | Controllo di trascrizione e ricalcolo in multiprecisione |
| `normalization_pricing.py` | **Passo 3.** Normalizzazione OTM (eq. (1)), $\beta$ (eq. (2)), Black da manuale (eq. (3), solo diagnostica), $\ln c$ (eq. (5)–(6)), $\ln(1-c)$ (eq. (7)–(8)), derivate (eq. (9)–(13)) |
| `tests/test_normalization_pricing.py` | 191 test unitari (pytest) contro mpmath |
| `seed.py` | **Passo 4.** Seed L3 (eq. (14), (A1)–(A6)) con DV2–DV5, e riparazione di App. B.2 |
| `tests/mp_ref.py` | Riferimenti mpmath del passo 4: Black normalizzato, $\Phi^{-1}$, $L_3$ esatto, $v_*$ |
| `tests/test_seed.py` | 287 test del passo 4: (a)–(d) della readiness, DV2–DV4, casi RC01–RC03, RC06 |
| `diagnostics/seed_diagnostics.py` → `seed_diagnostics.json` | Errore del seed su 123 punti, conteggio seed > $v_*$, RC06 |
| `iterations.py` | **Passo 5.** Passi (15)/(16) come funzioni pure; `refine` (3 passi fissi + protezioni DV6); `solve_normalized` (ramo di Bachelier nel dominio microscopico, altrimenti seed + 3 passi) |
| `tests/test_iterations.py` | 340 test del passo 5: formule, teoremi in mp, errore di metodo, deviazione da floating point, RC03, regressione, protezioni, fuori perimetro |
| `diagnostics/iterations_diagnostics.py` → `iterations_diagnostics.json` | 131 punti per categoria: errore in ulp contro $v_*$ e contro $v_{\rm ref}$, residuo di prezzo, errore di metodo, deviazione da floating point |
| `api.py` | **Passo 6.** `implied_volatility(option_type, price, forward, strike, maturity, discount)` → `IVResult` (sigma, v, esito, stato, messaggio, diagnostica, traccia, deviazioni, problemi aperti) |
| `tests/test_api.py` | 248 test end-to-end: quotazioni contro mp, casi pubblicati RC01–RC09, esiti, protezioni, tracciabilità |
| `diagnostics/api_diagnostics.py` → `api_diagnostics.json` | 217 quotazioni: errore totale e sua scomposizione (normalizzazione, troncamento, floating) |
| `A41_INVESTIGATION.md`; `diagnostics/a41_investigation.py` → `.json` | **Indagine diagnostica su A41** (errore di metodo dopo 3 passi) |
| `bachelier_micro.py` | **Ramo microscopico di Bachelier** (LF2026 App. B.1), aggiunto il 2026-11-21: coda profonda, seed razionale LFK-4 di Le Floc'h (2016), due correzioni di Newton (DV9) |
| `tests/test_bachelier_micro.py` | 118 test del ramo: rapporto di Mills, LFK-4, vega, casi RC04 e RC05, griglia di 96 punti contro la radice esatta (errore ≤ 4 eps) |

**Esecuzione dei test** (dalla cartella del progetto):
```bash
python -m pytest t1_core/tests -q -p no:cacheprovider
```

## Esito (2026-11-13)

**Passo 2: casi di riferimento**
- Trascrizione: 0 errori. Ancore sulle pagine: 0 controlli falliti.
- Ricalcolo in multiprecisione:
  - RC03: $v_*$ confermato a 20 cifre; output di ThiopheneIV a 1.86 ulp e con polish a 608.9 ulp, come dichiarato dal paper;
  - RC04, RC05 confermati;
  - **A39 (nuova)**: in RC02, $1-c$ e $\ln c$ pubblicati sono calcolati da $c$ già arrotondato, quindi hanno circa 9 cifre corrette; in RC01, $c$ ha un errore di circa 2e-14 relativo;
  - RC07 si riproduce a 3 cifre solo con l'ipotesi $T=10/252$;
  - RC06 non ha un input esatto nel paper.

**Passo 3: test unitari — 191 passati, 0 falliti** (Python 3.14.6, SciPy 1.18.0, mpmath 1.3.0, pytest 9.0.3).

La prima esecuzione ha dato **8 fallimenti**. Erano errori nel **disegno dei test**, non nel modulo; due di essi hanno rivelato comportamenti reali, documentati qui sotto e non corretti:

| Fallimento | Causa | Trattamento |
|---|---|---|
| Eq. (3) con `ndtr` nella coda (4 casi) | L'errore relativo di `ndtr` cresce come circa $z^2\cdot$eps (129 eps a $z=-20$, 514 a $z=-37$): condizionamento di $\Phi$ dovuto all'arrotondamento interno dell'argomento. In un caso il prezzo vero (circa 1e-2179) non è rappresentabile | Tolleranza estesa con il condizionamento; nel caso non rappresentabile si verifica che l'eq. (3) vada in underflow e l'eq. (5) no. **`ndtr` non è usata dal nucleo** |
| Parity con strike lontani e $v=0.02$ (2 casi) | Il valore temporale della quotazione ITM (circa 1e-42) sparisce nell'arrotondamento: $c=0$, stato `BELOW_INTRINSIC` | Comportamento atteso e ora testato. La quotazione OTM equivalente resta accurata (C07) |
| Cancellazione ITM (1 caso) | Il caso scelto aveva già valore temporale nullo in double | Nuovo caso: valore temporale circa 1e-7, amplificazione circa 5e7. L'errore resta entro eps·amplificazione |
| RC01 contro il valore pubblicato (1 caso) | La tolleranza non includeva il nostro errore documentato (DV8) | Tolleranza = errore DV8 + errore del valore pubblicato (A39) |

**Errore effettivo di $\ln c$ (eq. (5)) in casi chiave** (diagnostica; amplificazione = $(N^++N^-)/(N^+-N^-)$):

| Caso | Amplificazione | Errore su $\ln c$ |
|---|---|---|
| Tipico OTM ($x=-0.1$, $v=0.3$) | 9.7 | 2.9e-15 (13 eps) |
| Tipico ATM ($x=0$, $v=0.1$) | 25 | 4.2e-15 (19 eps) |
| **RC01** ($x\approx-0.005$, $v=0.005$) | 761 | **1.0e-13** (456 eps) |
| Near-ATM con $v=10^{-5}$ | 2.5e5 | 4.1e-11 |
| Deep OTM ($x=-200$, $v=2$; $\ln c\approx-5000$) | 100 | 4.5e-13 assoluto (circa 1e-16 relativo) |

## Deviazioni dal paper in questo modulo

| ID | Deviazione | Dove |
|---|---|---|
| ~~DV1~~ | **Chiusa il 2026-11-21.** Prima il dominio microscopico ATM era escluso (stato `OUT_OF_SCOPE_MICRO_ATM`); ora è risolto dal ramo di Bachelier di App. B.1. Resta la nostra lettura della tolleranza $10^{-12}$ come relativa (P4 A27, C21) | `normalize`, `bachelier_micro` |
| DV9 | Nel ramo di Bachelier, $D(a)=1/a-R(a)$ (rapporto di Mills) è calcolato senza sottrazione per $a\ge3$, con la frazione continua di Laplace. Stessa equazione del paper, valutata più accuratamente: sull'esempio RC04 il paper dichiara 5.0e-15, noi 1 ulp. Metodo di soluzione in $a$ (Newton con $h'=-1/(a^2D)$) e forma delle due correzioni di Newton: scelte nostre (P4 A26, A30) | `bachelier_micro` |
| DV8 | erfcx e (per la sola diagnostica) ndtr di SciPy, con le limitazioni misurate | `log_c`, `log_one_minus_c`, `black_normalized_cdf` |
| — | Input non validi → `ValueError`; prezzi non invertibili → codice di stato (P1 C04). Scelta nostra | `normalize`, `_check_xv` |
| — | Se $N^+-N^-\le0$ (o la somma non è finita) la funzione restituisce `ok=False` e `nan`, **senza** formule alternative | `log_c`, `log_one_minus_c` |
| — | `itm_amplification` (prezzo / $C_{\mathrm{OTM}}$) esposto come diagnostica per le quotazioni ITM (P1 I07, C07); nessuna correzione | `normalize` |

Nessuna formula alternativa è stata introdotta: tutte le formule sono quelle delle eq. (1)–(13) di LF2026.

## Passo 4: seed L3 e riparazione (2026-11-15)

**Test: 287 passati, 0 falliti**; in tutto 478 con il passo 3.

La prima esecuzione ha dato 1 fallimento, nella soglia del test. P3 I19 riporta per la serie (A6) un errore "≤1.4e-17", che è un valore arrotondato: quello vero a $c=9.99\times10^{-5}$ è 1.43e-17. La soglia è ora 1.5e-17.

| Test della readiness | Esito |
|---|---|
| (a) Seed contro $L_3$ esatto, 123 punti | Errore ≤ **0.97 eps·(1+κ)**, mediana 0.46 eps. Massimo assoluto 1477 eps (3.3e-13) a $x=-10^{-7}$, $c=4\times10^{-4}$: condizionamento ($p_3\approx1/2$, $z_3$ piccolo), non instabilità. Tolleranza dei test: 8 eps·(1+κ) |
| (b) Seed > $v_*$ | In mp: $L_3\le v_*$ in tutti i punti (controllo, non prova). In double: **6 su 123**, tutti con $x=0$, dove $L_3=v_*$ esattamente. Eccesso massimo 1.2e-14 relativo, entro l'arrotondamento |
| (c) ATM | (A5) esatta in mp entro 1e-80. Il seed in double resta entro la tolleranza. La serie (A6) resta sotto il valore esatto nei punti testati |
| (d) RC06 ($x=\ln(2.03\times10^{-313})$, $c$ = nextUp(0)) | (A2) letterale: $E=\infty$, $p_3$ = NaN, come dice il paper. **Con DV2: seed L3 finito**, 15.5672, sotto $v_*=15.5766$ (rapporto 0.9994); **la riparazione non scatta**. Riparazione chiamata direttamente: 15.5400 (ramo asintotico, rapporto 0.9977), finita e positiva. Percorso integrato testato forzando un L3 non valido |

**Deviazioni e interpretazioni del passo 4**

| ID | Che cosa | Effetto osservato |
|---|---|---|
| DV2 | $p_3=c(1+cu)/(m+2cu)$ e $1-p_3=(1-c)(m+cu)/(m+2cu)$, con $u=e^{-k}$ e $m=-\mathrm{expm1}(-k)$ | Esempio di P3 I22.1: (A2) letterale ha errore relativo > 1e-6, DV2 ≤ 8 eps. **Su RC06 cambia il percorso rispetto al paper**: L3 resta finito e la riparazione non è usata |
| DV3 | $z_3=-\Phi^{-1}(1-p_3)$ se $p_3>1/2$ | $c=1-10^{-12}$, $k=0.5$: $z_3$ entro 16 eps |
| DV4 | Clamp a [nextUp(0), nextDown(1)] | **Mai attivo**: con DV2 e DV3 si ha $p_3\ge c\ge$ nextUp(0) e argomento ≤ 1/2. Resta come protezione |
| DV5 | L3 per tutti gli input (A38) | Nessun ramo near-ATM nel percorso normale |
| — | $k=0$ esatto → (A5)/(A6); $k>0$ anche minuscolo → (A2) senza soglie (P3 A16, C16) | $x=-10^{-300}$: seed accurato |
| **A40** (nuova) | App. B.2 non dice cosa succede se il ramo near-ATM della riparazione fallisce, né se il floor $10^{-10}$ valga per tutti i rami | **Interpretazione nostra**: ogni ramo deve dare un valore finito e > 0, altrimenti si passa al ramo terminale; il floor si applica solo a quello. Rilevante solo per input degeneri ($x=0$) |

## Passo 5: tre passi e protezioni DV6 (2026-11-15)

**Test: 340 passati, 0 falliti**; in tutto **818** (191 + 287 + 340). I file passano anche eseguiti uno per uno.

La prima esecuzione ha dato 1 fallimento, e durante il lavoro sono emersi 2 errori nei **riferimenti di test**, non nel modulo. Li ho corretti tutti:

| Problema | Causa | Correzione |
|---|---|---|
| 8 "violazioni" del Theorem A1/A2 in mp (diagnostica) | `iterate_mp` convertiva il seed con `mp.mpf` **fuori** da `workdps`: il seed esatto veniva troncato a 15 cifre e all'ATM finiva sopra $v_*$ | Conversione dentro `workdps`. Dopo: 0 violazioni |
| Controllo delle derivate con `mp.diff` → divisione per zero | `mp.diff` alza la precisione, `black_c` la riportava a 100 cifre | Prezzo calcolato alla precisione corrente |
| RC03 fallisce solo se il file è eseguito da solo | `mp.mpf("7.78…")` letto alla precisione globale (15 cifre se nessun altro file la imposta) | Parsing dentro `workdps` |

### Struttura: formule separate dalle protezioni

- `euler_chebyshev_step` = eq. (15), `halley_step` = eq. (16): **solo le formule**, nessuna decisione.
- `refine` fa **esattamente 3 passi** (P4 S55). Prima di accettare ogni passo applica le protezioni DV6, nell'ordine:

| ID | Si attiva se | Effetto |
|---|---|---|
| G1 | Log-prezzo o derivate in $v_n$ non calcolabili in double: $N^+-N^-\le0$ o non finito (ramo $\ln c$); $M^++M^-\le0$ o non finito (ramo $\ln(1-c)$) | Stop; si restituisce $v_n$; stato `GUARD_PRICE_UNAVAILABLE` |
| G2 | $\eta$, $\lambda$ o $v_{n+1}$ non finiti | Stop; $v_n$; `GUARD_NONFINITE_STEP` |
| G3 | $v_{n+1}\le0$ | Stop; $v_n$; `GUARD_NONPOSITIVE_STEP` |

**Non** sono protezioni, e vengono solo registrati: un passo che fa scendere $v$, un'iterata sopra $v_*$, un passo nullo.

**Attivazioni osservate:** su 131 punti partendo dal seed L3, **nessuna**. G1 scatta in modo naturale solo con un seed assurdo, per esempio $v_0=1000$, che manda erfcx in overflow. G2 e G3 sono testate iniettando un passo non valido.

### Risultati (diagnostica, 131 punti)

**1. Teoremi in multiprecisione.** Partendo dal seed L3 esatto, con 3 passi esatti:
- iterate crescenti e $\le v_*$ in **tutti** i punti (0 violazioni). È un controllo su punti, non una prova;
- vale anche per Euler–Chebyshev con $c>1/2$ (Remark S62);
- vale anche per Halley partendo da $v_0$ arbitrario in $(0,v_*)$ (Theorem A2).

**2. Errore di metodo** ($v_*-v_3$ in aritmetica esatta):
- quasi ovunque è sotto 1 ulp;
- **fino a 66 ulp (1.15e-14 relativo)** quando $|x/v|\approx1$ e $v$ è piccolo, perché lì il seed L3 parte circa il 30% sotto $v_*$. Il caso peggiore è **RC01**;
- un 4° passo lo porterebbe sotto 1e-40, ma cambierebbe il metodo (C19), quindi non è usato. **Vedi A41.**

**3. Deviazione da floating point** ($v_{\rm double}-v_3^{\rm mp}$):
- è sempre ≤ **2.54 eps·(1+A·κ)**, dove A è l'amplificazione della cancellazione di erfcx (DV8) e κ il condizionamento della vol implicita;
- è quindi spiegata interamente da DV8 e dal condizionamento.

**4. Errore finale contro $v_*$ del double $c$**, per categoria:

| Categoria | Punti | Errore max (ulp) | Mediana (ulp) | Errore relativo max | Residuo di prezzo max (eps) |
|---|---|---|---|---|---|
| Quasi saturo ($c>1-10^{-6}$) | 14 | 0.9 | 0.27 | 1.5e-16 | 23 |
| Estremo ($x\le-300$ o $c<10^{-300}$) | 6 | 2.0 | 0.43 | 3.6e-16 | 1015 |
| Deep OTM ($\ln c<-50$) | 16 | 21 | 0.29 | 4.6e-15 | 2111 |
| Tipico | 48 | 314 | 1.2 | 5.4e-14 | 2852 |
| ATM ($x=0$) | 9 | 401 | 2.9 | 7.0e-14 | 313 |
| Near-ATM ($|x|\le10^{-3}$) | 25 | 533 | 3.7 | 9.2e-14 | 416 |
| *Limite di formulazione*: near-ATM/ATM con $v\le10^{-3}$ (DV8) | 12 | fino a 1.0e6 | 2.5e4 | **2.0e-10** | 9.8e5 |
| *Limite di formulazione*: deep OTM | 1 | 948 | — | 1.3e-13 | 6.0e4 |

Come leggere la tabella:
- Il **residuo di prezzo** è relativo a $c$ (a $1-c$ sul ramo alto). Nei casi deep OTM ed estremi è grande in eps anche quando l'errore su $v$ è di pochi ulp: lì il prezzo è molto sensibile a $v$, cioè κ è piccolo.
- **Contro $v_{\rm ref}$**, la vol usata per generare il prezzo (la misura usata dal paper, Table 4), gli errori sono più grandi nei casi con $c$ vicino a 1: fino a 19902 ulp. Questo **non dipende dal solver**: l'arrotondamento di $c$ a double sposta già $v_*$, e sullo stesso punto il solver è a 0.23 ulp da $v_*$.
- Per confronto, il paper riporta per ThiopheneIV errori massimi di 2–329 ulp contro $v_{\rm ref}$, a seconda del dataset (Table 4). **Non è un confronto diretto**: i dati sono diversi, erfcx è diversa, e non ho eseguito i loro benchmark.

**5. Floating point e proprietà teoriche:**
- in 27 punti c'è almeno un passo che scende, ma **solo vicino alla radice**: prima della discesa l'iterata è già entro 2.3 eps·(1+A·κ) da $v_*$, e la discesa è ≤ 4.8;
- il risultato finale supera $v_*$ in 68 punti su 131. In double la proprietà di lower bound **non** si conserva, come previsto da P4 I24.

### RC03 e casi di riferimento

| Caso | Risultato | $v_*$ | Errore |
|---|---|---|---|
| **RC03** ($x=-10^{-6}$, $c=0.9999$, Halley) | 7.781184015461385 | 7.7811840154613839563… (**uguale al paper a 20 cifre**) | **0.86 ulp** da $v_*$; 1 ulp sotto l'output pubblicato 7.781184015461386, che sta a 1.86 ulp da $v_*$ |
| RC02 (quasi saturo, Halley) | 9.486832980266964 | 9.486832980266964 | 0.33 ulp |
| RC06 (x ≈ −720, $c$ = nextUp(0)) | 15.576566334796127 | 15.576566334796125 | 0.50 ulp |
| RC01 (near-ATM, A38) | 0.0050000000000000756 | 0.005000000000000035 | 47 ulp; l'errore di metodo da solo è 66 ulp |

I test di regressione controllano questi 4 valori con una tolleranza di 4 ulp. **Non sono criteri di accettazione.**

### Problemi aperti emersi al passo 5

- **A41 (nuova):** 3 passi esatti dal seed L3 non bastano a raggiungere la precisione double quando $|x/v|\approx1$ e $v\lesssim0.3$: l'errore di metodo arriva a 66 ulp. Il paper (§5.1, p. 9, LaTeX righe 834–837, a commento della Figura 5 di p. 11) dice che i passi "compress the error to the double-precision floor across the diagnostic grid". Due possibili spiegazioni, entrambe **ipotesi**, non verificate:
  - (a) il "near-ATM small-price seed branch" di A38 serve proprio a questo (RC01 è il caso peggiore), e la nostra scelta DV5 ha un costo;
  - (b) la loro griglia non contiene questi punti.

  Da chiedere all'autore (Q22) e da segnalare al professore insieme a Q4.
- **Q4** è ancora aperta: nessuna classificazione di accettazione.
- **Limite di formulazione** near-ATM con $v\le10^{-3}$: errore fino a 2e-10 relativo. È un limite di erfcx/DV8, non delle iterazioni. Le alternative con fonte sono Cody/Commons o il polish, escluso da DV7.

## Indagine A41 (2026-11-15)

Il report completo è in [`A41_INVESTIGATION.md`](A41_INVESTIGATION.md). **A41 resta aperta.**

In sintesi:
- **Che cos'è.** Il seed L3 parte circa il 30% sotto $v_*$ per $h=x/v\approx-1\ldots-1.4$. Dopo **esattamente 3** passi esatti resta fino a **1.34e-14 relativo (108 ulp)**; un 4° passo esatto lo porterebbe a 2e-42.
- **Non è un errore di implementazione né di riferimento.** Due radici calcolate in modi indipendenti concordano entro 1e-97, e le iterate esatte non usano erfcx.
- **Dentro il box A38** ($c\le5\times10^{-4}$, $|x|<0.01$, compreso RC01) il troncamento è solo il 5–25% del rumore della formula erfcx (DV8). Lì un 4° passo in double non migliora, e spesso peggiora.
- **Fuori dal box** ($v\approx0.05$–$0.2$, quotazioni di mercato normali) il troncamento supera il rumore fino a 1.9 volte, con 16–64 ulp. Un ramo mancante limitato al box A38 **non** spiegherebbe questa parte.

## Passo 6: interfaccia pubblica (2026-11-15)

**Test: 248 passati**; in tutto **1066** (191 + 287 + 340 + 248), anche eseguendo i file uno per uno.

La prima esecuzione ha dato 4 fallimenti, tutti nel disegno dei test:

| Problema | Causa | Correzione |
|---|---|---|
| RC07–RC09 (3 casi) | Avevo passato $c$ come prezzo invece di $c\cdot F_*$ | Corretto il prezzo |
| RC02 da quotazione | Soglia di 2 ulp che ignorava la normalizzazione | Ora il test separa la parte del solver (≤ 2 ulp) da quella di normalizzazione |
| RC01, emerso dopo | Avevo stimato male la normalizzazione: domina l'arrotondamento di $x$, non quello di $c$ | Il test confronta l'effetto misurato con la previsione al primo ordine, $\partial v/\partial x\cdot\delta x+\partial v/\partial c\cdot\delta c$, entro l'1% |

**Esiti (mutuamente esclusivi).** Nessuna eccezione per input dell'utente:

| Esito | Stato | Quando | Risultato |
|---|---|---|---|
| `OK` | `OK` | 3 passi accettati | sigma, v |
| `INVALID_INPUT` | `INVALID_INPUT` | Input non finito, F/K/T/D ≤ 0, prezzo < 0, tipo d'opzione non riconosciuto | nan + messaggio |
| `NOT_INVERTIBLE` | `BELOW_INTRINSIC` / `ABOVE_UPPER_BOUND` | $c\le0$ o $c\ge1$ dopo la normalizzazione | nan |
| `OK` | `OK_MICRO_ATM_BACHELIER` | Dominio microscopico ATM, ramo di Bachelier (dal 2026-11-21; prima `OUT_OF_SCOPE`) | sigma calcolata |
| `SAFEGUARD` | `GUARD_*` | Una protezione DV6 (G1–G3) ha fermato i passi | **nan**; l'ultima iterata accettata è in `diagnostics.v_last_accepted` |

Ogni risultato contiene anche:
- la traccia delle voci delle schede attraversate;
- le deviazioni DV2–DV9 (DV1 chiusa il 2026-11-21);
- i problemi aperti (A41, Q4).

Lo stato `OK` significa "calcolato con il metodo documentato", **non** "abbastanza accurato" (Q4). Per le quotazioni ITM il messaggio riporta l'amplificazione dell'errore (P1 I07): è solo un'informazione, senza soglie né correzioni.

**Risultati end-to-end** (217 quotazioni: 9 strike, 3 scadenze, 4 vol, call e put, $D\in\{1,0.97\}$, più una ATM):
- 187 `OK`, 30 `NOT_INVERTIBLE`.
  - Le 30 sono prezzi nulli in double, oppure quotazioni ITM il cui valore temporale è sotto la risoluzione del prezzo.
- **Quotazioni OTM** (103): errore contro $v_*$ della quotazione al massimo **233 ulp (3.4e-14 relativo)**, mediana 2.7 ulp. Le tre parti, ciascuna al suo massimo:
  - normalizzazione ≤ 17 ulp;
  - troncamento (A41) ≤ 67 ulp;
  - floating (DV8) ≤ 234 ulp.
- **Quotazioni ITM** (84): errore relativo fino a **3.6e-3**, tutto dovuto alla normalizzazione, con amplificazione fino a 7.9e15. L'informazione è già persa nel prezzo arrotondato. È un argomento per usare sempre la quotazione OTM.
- **Casi pubblicati:**

| Caso | Esito |
|---|---|
| RC01 da quotazione | $x$ uguale al paper bit per bit. Errore 22 ulp contro $v_*$ della quotazione; 21 ulp contro $v_{\rm ref}$ |
| RC02 da quotazione | Solver a 0.3 ulp. La normalizzazione in double sposta $v$ di 5299 ulp: $1-c\approx2\times10^{-6}$, ed è dello stesso ordine della risoluzione del prezzo quotato |
| RC03 da quotazione ($F=1$, $K=e^{10^{-6}}$) | 7.781184015461385, uguale al passo 5 |
| RC04, RC05 | Dal 2026-11-21: ramo di Bachelier. RC04 entro 1 ulp dal riferimento a 120 cifre (il paper dichiara 5.0e-15); RC05 entro 1 ulp dal valore pubblicato |
| RC06 | **Non esprimibile come quotazione in double**: il prezzo va in underflow a 0 → `NOT_INVERTIBLE`. Il caso esiste solo a livello normalizzato |
| RC07–RC09 | Andata e ritorno entro 1e-11, e $v$ arrotondato a 3 cifre uguale al valore pubblicato. Per RC07 senza bisogno dell'ipotesi $T=10/252$ |

## Prossimo passo

Il nucleo è completo nel perimetro DV2–DV9; dal 2026-11-21 copre anche il dominio microscopico (DV1 chiusa). Le decisioni aperte, da portare al professore, sono:
1. **Q4**: criteri di accuratezza;
2. **A41**: accettare, chiedere all'autore (Q22), oppure scegliere 4° passo o polish (cambiano il metodo);
3. **Q20/DV7**: polish.

Dopo queste decisioni restano il passo 7 della readiness e i benchmark contro baseline con fonti corrette.
