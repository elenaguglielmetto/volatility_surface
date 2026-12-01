# T1 — Revisione di prontezza all'implementazione (ThiopheneIV)

*2026-11-13. Audit **senza modifiche al codice** e senza benchmark. Basato sulle schede ThiopheneIV, Parti 1–4 (tutte `DRAFT`), e su `T1_COMPLETION_AND_GAP_REPORT.md`.*

*I risultati del test di fedeltà (run 1) restano **PROVVISORI**: valutatore con conflitto dichiarato, riferimenti non ancora controllati dalla studentessa, limiti ed errori delle fonti come riportati in `ai_evaluation/T1_source_fidelity/runs/2026-11-13_run1/SCORES_AND_REPORT.md`.*

Codice esaminato (impronte al momento dell'audit):
- `t1_iv_inversion/ivlib.py`: `7160e9ea…0432`
- `t1_iv_inversion/run_benchmark.py`: `cdc9565c…e4`

Riferimenti: P1–P4 = Parti 1–4 della scheda; S/I/C/A = voci.

---

## 1. Audit del codice esistente contro il pseudocodice (P4 §F)

### 1.1 Già corretto (da lettura del codice; i test unitari sono ancora da scrivere)

| Componente | Codice | Specifica | Note |
|---|---|---|---|
| Normalizzazione OTM e limiti $0<c<1$ | `normalize_otm` | P1 S04–S06, I04, C04 | Gestisce anche la put con $F=K$ (dà $C_{\mathrm{OTM}}=P$, coerente con P1 C08). Divide per il discount factor (P1 C01) |
| Black da manuale, eq. (3) | `c_textbook` | P1 S11 | — |
| $\ln c$ con erfcx, eq. (5)–(6) | `logc_erfcx` | P2 S16 | Se $N^+-N^-\le0$ solleva un'eccezione (vedi §1.3) |
| $\ln(1-c)$ con erfcx, eq. (7)–(8) | `log1mc_erfcx` | P2 S18 | — |
| Seed per $k=0$: (A5) e (A6) | `seed_L3` | P3 S38 | Esatto solo per $x=0$ (P3 A16) |
| Seed per $k>0$: (A2), (A4) | `seed_L3` | P3 S35, S37 | (A2) è scritta in una forma **algebricamente equivalente** (diviso per $E$, con `expm1`): è una deviazione numerica dichiarata (P3 C14), non una formula diversa |
| Passo di Euler–Chebyshev, (15)/(A8) con eq. (9)–(10) | `thiophene_core` | P4 S54, P2 S27 | — |
| Passo di Halley, (16) con eq. (12)–(13) | `thiophene_core` | P4 S56, P2 S29 | Coerente con I23 (invarianza al segno) |
| 3 passi fissi; scelta del ramo con $c\le1/2$ | `thiophene_core` | P4 S55, S57 | — |
| Riferimento in multiprecisione | `c_mp`, `q_mp` | LF2026 §4.1 | Solo per i test |

### 1.2 Diverso da LF2026

| ID | Differenza | Specifica | Effetto |
|---|---|---|---|
| D1 | La riparazione del seed è **semplificata** ($\max(\sqrt{2k},10^{-10})$). Mancano il seed near-ATM $\sqrt{x^2+2\pi c^2}$ e il seed asintotico OTM con $D$ dell'App. B.2 | P3 S40 | Il ramo di riparazione non è quello del paper |
| D2 | Nessun clamp di $p_3$ e nessun calcolo tramite il complemento quando $p_3\to1$ | P3 S36, C15, C17, I22 | Per $c$ vicino a 1, $z_3$ perde cifre |
| D3 | Commento obsoleto: "NEEDS VERIFICATION contro CHS2024 (non letto)" | P3 I15 | CHS è stato letto; la formula coincide |
| D4 | `newton_L3` fa **Newton sul prezzo** partendo da L3 e dichiara la giustificazione di CHS. Ma CHS dimostra la convergenza per **Newton sul log-prezzo** (Prop. 6, p. 9) | P3 S51, P4 A22 | **Etichetta scorretta**. Manca la baseline effettivamente dimostrata (Newton sul log-prezzo) |
| D5 | `newton_price` cita Manaster–Koehler come "TO VERIFY" | — | CHS2024, §3.1, p. 9 conferma la partenza dal punto di flesso $\sqrt{2k}$ (citando Manaster–Koehler 1982). Il criterio di arresto è troppo severo (visto nel run del 12/11) |
| D6 | `brent_price` lavora sul prezzo da manuale | — | Baseline poco equa (già notato il 12/11) |
| D7 | `run_benchmark.py`: griglie inventate, non quelle dell'App. A.1; nessun criterio di accettazione | P4 A34; Q4 | Da rifare dopo le decisioni |

### 1.3 Mancante

| ID | Manca | Specifica |
|---|---|---|
| M1 | Ramo microscopico di Bachelier (tre uscite) | P4 S67–S70 |
| M2 | Protezioni durante i passi: aggiornamento non finito o non positivo; $N^+-N^-\le0$ | P4 S65, A32, C20 |
| M3 | Polish di Jäckel–Newton (ThiopheneIV+) | P4 S71–S78 |
| M4 | Funzione pubblica completa: quotazione di mercato → $\sigma=v/\sqrt T$, controllo $T>0$, codici di errore | P1 C01–C04; P4 §F, passi 0 e 5 |
| M5 | Test di regressione con gli esempi del paper (App. A.3, B.1, B.2) e test di `erfcx` e `ndtri` contro mpmath | P2 C09; P3 C13; P4 C26; R6–R7 |
| M6 | Tracciabilità: ogni ramo del codice collegato a un ID della scheda | R9 |

### 1.4 Nuova lacuna trovata durante l'audit (non nelle schede)

**A38 — Esiste un "near-ATM small-price seed branch" nel percorso normale?**
- **Cosa dice il paper:**
  - App. A.3 (p. 14, LaTeX righe 1124–1127): il caso Corners "enters the near-ATM small-price seed branch ($c\le5\times10^{-4}$ and $|x|<0.01$)".
  - La Figura 3 (p. 7) dice invece che, fuori dal ramo di Bachelier, si forma **sempre** il seed L3.
  - L'App. B.2 (p. 16) usa una regola near-ATM ($c<10^{-4}$, $|x|<0.01$) **solo come riparazione** di un seed non valido.
- **Il problema:** soglia diversa ($5\times10^{-4}$ contro $10^{-4}$) e ruolo diverso (seed normale contro riparazione). Non si capisce quale seed usi ThiopheneIV per $c\le5\times10^{-4}$, $|x|<0.01$.
- **Stato:** `AMBIGUITY`, `DRAFT`. Da aggiungere alla scheda della Parte 4 nella prossima revisione. È un candidato per la domanda all'autore (Q22).

---

## 2. Classificazione delle lacune

**Definizioni**
- **Bloccante (nucleo):** impedisce di implementare in modo fedele e controllabile il percorso principale, cioè seed L3 + 3 passi, senza polish.
- **Bloccante (ramo):** blocca solo un ramo opzionale o estremo.
- **Non bloccante:** non impedisce un primo prototipo di ricerca, purché sia dichiarato.

| Lacuna | Classe | Perché | Come si sblocca |
|---|---|---|---|
| Validazione di `erfcx` e `ndtri` in SciPy (P2 C09, P3 C13, P4 C26) | **Bloccante (nucleo)** | Il nucleo dipende da erfcx; l'App. D mostra che l'accuratezza senza polish dipende molto dall'implementazione. Il controllo preliminare del 12/11 non è validato | Test contro mpmath (primo passo di codice, §6) |
| $\Phi^{-1}$ e clamp di $p_3$ non specificati (P3 A17) | **Bloccante (nucleo)**, sbloccabile da noi | La formula è nota; mancano solo dettagli numerici | Scelta dichiarata: clamp a $[\mathrm{nextUp}(0),\mathrm{nextDown}(1)]$ e complemento per $p_3>1/2$ (P3 C15, C17) |
| Riparazione del seed (D1) | **Bloccante (nucleo)**, sbloccabile da noi | Ramo del nucleo per seed non validi; **è descritto per intero** nel paper (P3 S40) | Implementarlo come scritto |
| Protezioni durante i passi (M2; P4 A32, C20) | **Bloccante (nucleo)**, sbloccabile da noi | Senza protezioni il codice va in eccezione | Regola dichiarata come deviazione: fermarsi, restituire l'ultima iterata valida e un codice di stato |
| Seed near-ATM con $c\le5\times10^{-4}$ (A38) | **Bloccante (nucleo)** per $|x|<0.01$ e $c$ piccolo | Incoerenza nel paper | Scelta provvisoria: usare **L3 per tutti gli input**, come dice la Figura 3, e segnalarlo come deviazione possibile. Chiedere all'autore |
| Criteri di accettazione (Q4) | **Bloccante per l'accettazione**, non per scrivere codice | Senza tolleranze non si può dire "passa" | Decisione del professore. Nel frattempo test **relativi** (§6) |
| Ramo di Bachelier, transizione (seed razionale; P4 A30) | **Bloccante (ramo)** | Serve LF_BPVol | §4 |
| Ramo di Bachelier, coda profonda (P4 A26–A28) | **Bloccante (ramo)** | Metodo per risolvere l'equazione non specificato | Scelta dichiarata, oppure esclusione del dominio (§5) |
| Polish: $\Omega$ in Regione I, $a(h)$ in Regione II (P4 A31) | **Bloccante (ramo opzionale)** | Mancano formule di Jäckel | §4: il codice di Jäckel è disponibile |
| Decisione sul polish (Q20, P4 C25) | **Bloccante (ramo opzionale)** | Ha senso solo se il prezzo di riferimento è quello di Jäckel | Decisione del professore |
| 3 passi fissi contro criterio di arresto (P4 C19, A34) | **Non bloccante** | Il prototipo riproduce il paper con 3 passi; si misura l'errore | Si misura nel test (§6, passo 5) |
| Uscita a volatilità zero (P4 A29) | **Non bloccante** | Esiste solo nel ramo di Bachelier | Codice di stato |
| Baseline mal etichettate (D4–D6) | **Non bloccante** per ThiopheneIV; da correggere prima del benchmark | — | Riscrivere le baseline con le fonti giuste |
| Griglie dell'App. A.1 (D7) | **Non bloccante** per il prototipo; serve per il benchmark | — | Dopo il passo 5 |
| Dimostrazioni e lemmi esterni non verificati (P3 A20, P4 A33) | **Non bloccante** per il codice | Riguardano la fiducia nella teoria, non l'implementazione | Revisione R2, in parallelo |
| Dati reali: forward, DF, bid/ask, opzioni americane (P1 C01–C06) | **Non bloccante** per il nucleo; bloccante per la fase sui dati | — | Decisioni Q1, Q2, Q6 |

**Sintesi:** il **nucleo** di ThiopheneIV (seed L3, riparazione, 3 passi, senza polish) **non è bloccato da fonti mancanti**. È bloccato solo da:
- la validazione di `erfcx` e `ndtri`;
- alcune scelte numeriche che possiamo fare noi e dichiarare (clamp, protezioni, A38).

I blocchi legati a fonti mancanti riguardano solo il ramo di Bachelier e il polish.

---

## 3. Che cosa conta davvero per i dati di mercato [AI]

- **Ramo di Bachelier ($|x|\le10^{-8}$, $c\le10^{-6}$).**
  - $|x|\le10^{-8}$ vuol dire forward e strike uguali fino all'ottava cifra. Con strike quotati su una griglia discreta, accade in pratica solo per $x=0$ esatto.
  - Con $x=0$, $c\approx v/\sqrt{2\pi}$, quindi $c\le10^{-6}$ vuol dire $v\lesssim2.5\times10^{-6}$. Ad esempio $\sigma=10\%$ con $T\approx6\times10^{-10}$ anni.
  - **Irrilevante per quotazioni reali.**
- **Polish in Regione I ($c<5.1\times10^{-35}$).** Irrilevante per quotazioni reali.
- **Polish nella fascia $c_{\mathrm J}<c\le1/2$.** Utile solo se il prezzo di riferimento del sistema è quello di Jäckel (P4 S79).

---

## 4. Le fonti mancanti si possono recuperare legittimamente?

Ricerca del 2026-11-13. **Nulla è stato scaricato.**

| Fonte | Stato | Note |
|---|---|---|
| **Jäckel, *Let's Be Rational*, PDF** | **Disponibile** sul sito dell'autore: `http://www.jaeckel.org/LetsBeRational.pdf` (risposta HTTP 200, 1,27 MB, ultima modifica 2022-04-28) | È una revisione dell'autore successiva all'articolo su Wilmott (2015): **le versioni potrebbero differire**. Il certificato HTTPS del sito non corrisponde al nome del dominio (scaricare via HTTP e registrare l'impronta) |
| **Jäckel, codice C++ di riferimento** | **Disponibile**: `http://www.jaeckel.org/LetsBeRational.7z` (HTTP 200, ultima modifica 2024-02-18) | Fonti secondarie dicono che la licenza permette uso, copia, modifica e distribuzione. **Licenza non verificata da noi.** Esistono port (`py_lets_be_rational`, `vollib`, crate Rust) di qualità non verificata: meglio partire dall'originale |
| **Le Floc'h, "Fast and accurate analytic basis point volatility" (SSRN 2420757, metodo "LFK-4", 2016)** | Pagina SSRN **non accessibile in automatico** (HTTP 403, protezione anti-bot) | SSRN di solito permette il download gratuito con un account: **la studentessa può scaricarlo a mano** |
| **Alternativa aperta: Le Floc'h, "Explicit Rational Formulae for Bachelier (Normal) Implied Volatility", arXiv:2605.18343 v4 (2026-06-14)** | **Disponibile** (arXiv) | Propone nuove formule (LFK-2026, LFK-2026C) che "follow the branch structure of LFK-4". Usarle sarebbe una **sostituzione dichiarata**, non il metodo citato da LF2026 |
| **Codice di ThiopheneIV** | **Non trovato**: nessun repository pubblico; l'archivio arXiv contiene solo LaTeX | Paper collegato: Le Floc'h & Healy, "Implying Volatility: How Fast Can We Go?", arXiv:2605.29102 (FlashIV), con la stessa formula sulla "accompanying source distribution". Il suo archivio arXiv non è stato esaminato. Contatto indicato nel paper: l'autore (Q22) |

---

## 5. Perimetro minimo proposto: "ThiopheneIV-core (riproducibile)"

**Che cosa include** (tutto ricostruibile dalle fonti verificate):

| Passo | Contenuto | Fonte |
|---|---|---|
| 0 | Normalizzazione, controllo $0<c<1$ e $T>0$ | P1 S04–S06, I04 |
| 1 | **Esclusione dichiarata del dominio microscopico**: se $c\le10^{-6}$ e $|x|\le10^{-8}$ → codice `OUT_OF_SCOPE_MICRO_ATM`, senza calcolare | Deviazione **DV1** (sostituisce P4 S67–S70) |
| 2 | Seed L3 da (A1)–(A6) con: forma riscalata con `expm1` (DV2); complemento per $p_3>1/2$ (DV3); clamp a $[\mathrm{nextUp}(0),\mathrm{nextDown}(1)]$ (DV4); $\Phi^{-1}$ = `scipy.special.ndtri` se validata. **L3 per tutti gli input non esclusi** (DV5, per A38) | P3 S32–S38 |
| 3 | Riparazione del seed **come nell'App. B.2** | P3 S40 |
| 4 | 3 passi fissi: (15) su $\ln c$ se $c\le1/2$, (16) su $\ln(1-c)$ se $c>1/2$, con erfcx = `scipy.special.erfcx` se validata | P4 S53–S57; P2 S16–S29 |
| 5 | **Protezione dichiarata**: se un passo dà un valore non finito o $\le0$, oppure $N^+-N^-\le0$ → stop, si restituisce l'ultima iterata valida con un codice di stato | Deviazione **DV6** (P4 C20) |
| 6 | Output: $v$, $\sigma=v/\sqrt T$, codice di stato, numero di passi eseguiti | P1 S06 |
| — | **Senza polish** (cioè ThiopheneIV, non ThiopheneIV+) | Deviazione **DV7** in attesa di Q20 |

**Deviazioni dal paper, tutte da dichiarare nel codice e nel report**

| ID | Deviazione | Giustificazione |
|---|---|---|
| DV1 | Dominio microscopico escluso, invece del ramo di Bachelier | Fonte del seed razionale non disponibile; dominio irrilevante per i dati di mercato (§3). **Chiusa il 2026-11-21**: ramo implementato in `t1_core/bachelier_micro.py` con la fonte Le Floc'h 2016 |
| DV9 | Nel ramo di Bachelier, $1/a-R(a)$ senza sottrazione (frazione continua) per $a\ge3$; Newton in $a$; forma delle due correzioni di Newton | Il paper non specifica il metodo (A26, A30); la forma letterale perde ~2 cifre per cancellazione (2026-11-21) |
| DV2 | (A2) riscritta in forma equivalente con `expm1` e divisione per $E$ | Evita la cancellazione e l'overflow (P3 I22, punti 1 e 3). **Conseguenza osservata al passo 4 (2026-11-15)**: sul caso avverso di App. B.2 (RC06) il seed L3 resta finito e la riparazione non scatta, mentre il paper dice che con (A2) la probabilità diventa non finita (`t1_core/README.md`) |
| DV3 | $z_3=-\Phi^{-1}(1-p_3)$ quando $p_3>1/2$ | Evita la perdita di cifre (P3 I22, punto 2) |
| DV4 | Valori espliciti del clamp | Il paper non li dà (P3 A17) |
| DV5 | L3 anche per $c\le5\times10^{-4}$, $|x|<0.01$ | Coerente con la Figura 3; incoerenza A38 non risolta. **Costo osservato al passo 5 (2026-11-15)**: con L3, 3 passi esatti lasciano fino a 66 ulp di errore di metodo per $|x/v|\approx1$ e $v$ piccolo; il caso peggiore è RC01 (A41, `t1_core/README.md`) |
| DV6 | Regola di protezione durante i passi | Protezioni citate ma non descritte (P4 A32). **Implementata al passo 5** (G1 prezzo non calcolabile, G2 passo non finito, G3 passo ≤ 0 → stop con l'ultima iterata valida e un codice di stato); mai attivata dal seed L3 sui 131 punti di test |
| DV7 | Niente polish | Opzionale; dipende da Q20 |
| DV8 | `scipy.special.erfcx` (algoritmo di Johnson) e `scipy.special.ndtri` per il prototipo, con le limitazioni documentate. Nel ramo $\ln c$ vicino all'ATM l'errore su $v$ arriva fino a circa 1.9e-13 nei casi tipici, circa 5× una erfcx ideale; per $v\lesssim10^{-3}$ near-ATM c'è anche un limite di formulazione | Scelta **ingegneristica provvisoria** (opzione A di `t1_validation/special_functions/REPORT.md` §5), approvata dalla studentessa il 2026-11-13. **Non** è un'approvazione dell'accuratezza del solver né della tolleranza Q4. Alternative con fonte: Cody / Commons (LF2026 App. D) o polish |

**Giustificazione matematica.**
- In aritmetica esatta il nucleo è coperto dai Theorem A1 e A2 per ogni $x\le0$, $c\in(0,1)$ (P4 S58, S62, S63), più la proprietà di lower bound di CHS (P3 S47).
- DV2 e DV3 sono identità algebriche (P3 I17).
- DV1 esclude un dominio, non cambia formule.
- DV4 e DV6 agiscono solo dove il paper stesso dichiara di essere fuori dalla dimostrazione.

**Baseline per il benchmark successivo** (da implementare dopo il nucleo, con fonti corrette):
1. Newton **sul log-prezzo** da L3 (CHS Prop. 6, p. 9) → sostituisce `newton_L3` (D4). **Fatto il 2026-11-16 in `t1_baselines/`**;
2. Newton sul prezzo dal punto di flesso $\sqrt{2k}$ (CHS §3.1, p. 9; Manaster–Koehler) → correggere il criterio di arresto (D5);
3. Brent su $\ln c$ con erfcx (D6). **Fatto il 2026-11-16 in `t1_baselines/`**, sull'obiettivo a rami di ThiopheneIV ($\ln c$ / $\ln(1-c)$), con bracket [L3, U1];
4. *Let's Be Rational* dal codice originale di Jäckel, se il professore lo vuole.

---

## 6. Sequenza di implementazione e test

**Regola per ogni passo:** codice nuovo in un modulo separato. Il codice preliminare resta intatto fino al passo 5. Ogni funzione cita gli ID della scheda.

| Passo | Che cosa | Criterio di accettazione | Voci |
|---|---|---|---|
| **1. Validazione delle funzioni speciali** (primo passo sicuro) | Test di `scipy.special.erfcx` e `ndtri` contro mpmath **sugli argomenti che il nucleo usa davvero**: erfcx in $-(h\pm t)/\sqrt2$ e $\pm(h+t)/\sqrt2$ su una griglia di $(x,v)$; ndtri per $p_3\in(c,1)$, compresi i valori vicini a 0 e a 1 | Tabella dell'errore relativo massimo e mediano per intervallo di argomenti, in eps, con gli intervalli peggiori identificati. **Decisione**: SciPy adeguata per il prototipo sì/no. Nessuna soglia imposta finché Q4 non è deciso | P2 C09; P3 C13; P4 C26, S80 |
| 2. Valori di riferimento dal paper | File di test con i casi documentati: App. A.3 (near-ATM, saturated, $x=-10^{-6}$, $c=0.9999$ → $v_*=7.7811840154613839563\ldots$ e output del paper $7.781184015461386$); B.2 ($x\approx-720$, $c=\mathrm{nextUp}(0)$ → percorso di riparazione); B.1 (atteso: `OUT_OF_SCOPE_MICRO_ATM`) | Valori trascritti e controllati con `check_spec.py` (ancore sulle pagine) | P4 S70; P3 S40; App. A.3 |
| 3. Normalizzazione e formule di prezzo | Funzioni dei passi 0, eq. (3), (5), (7), (9)–(13), con test contro mpmath (trasformare P1 I01–I03 e P2 I08–I11 in test automatici) | Errore relativo entro una soglia **misurata e documentata** (dipende dal passo 1); parity verificata nei 4 casi + put ATM | P1 S04–S11; P2 S16–S29 |
| 4. Seed L3 + riparazione | DV2–DV5, App. B.2 | (a) Seed calcolato contro $L_3$ in multiprecisione: errore relativo documentato. (b) Conteggio dei casi con seed > $v_*$ (in floating point possono esserci, P3 I21). (c) Esattezza all'ATM. (d) Il caso $x\approx-720$ attiva la riparazione e dà un valore finito positivo | P3 S32–S40, I19–I22 |
| 5. Nucleo con 3 passi e protezioni | (15)/(16), DV6, codici di stato | (a) **Stessa logica eseguita in mpmath**: iterate crescenti e ≤ $v_*$ (controllo empirico dei Theorem A1–A2). (b) In doppia precisione: conteggio delle iterate non monotone. (c) Caso $c=0.9999$ dell'App. A.3: risultato entro pochi ulp dal valore del paper. (d) Residuo all'indietro in eps e errore in ulp **riportati**, non ancora giudicati (Q4) | P4 S53–S66, I23–I24 |
| 6. Funzione pubblica e tracciabilità | Quotazione → $\sigma$, codici di stato, tabella codice ↔ ID della scheda | Ogni ramo del codice ha un ID; ogni deviazione DV1–DV7 è dichiarata nel docstring e nel report | P1 C01–C04; P4 §F · **Fatto il 2026-11-15** (`t1_core/api.py`; A41 e Q4 aperti) |
| 7. Dopo le decisioni del professore | Baseline corrette (§5), griglie dell'App. A.1, polish (se Q20), Bachelier (se servono le fonti del §4), dati reali | Protocollo di `T1_IV_INVERSION_COMPARISON.md` §4 approvato | R3–R6 |

---

## 7. Problemi bloccanti e primo passo sicuro

**Bloccano il nucleo**, e si risolvono senza fonti nuove:
1. la validazione di `erfcx` e `ndtri` (passo 1);
2. le scelte numeriche dichiarate DV2–DV6, inclusa la nuova incoerenza A38.

**Bloccano solo rami opzionali o estremi:**
- il ramo di Bachelier: serve LF_BPVol (download manuale da SSRN) o una sostituzione dichiarata (arXiv:2605.18343);
- il polish: serve il PDF o il codice di Jäckel, disponibili sul suo sito, e la decisione Q20.

**Bloccano l'accettazione** (non la scrittura del codice): i criteri Q4.

**Primo passo di codice sicuro: il passo 1, la validazione di `scipy.special.erfcx` e `ndtri` contro mpmath sugli argomenti effettivi del nucleo.**
- Non dipende da nessuna decisione aperta.
- Non tocca il codice esistente.
- Non è un benchmark di solver.
- Il suo esito decide se il resto del nucleo può poggiare su SciPy.
