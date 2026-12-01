# Scheda metodologica — ThiopheneIV (LF2026) · Parte 2: decomposizione erfcx (Prop. 1–2) e derivate (Prop. 3)

*Versione 0.1 — 2026-11-13. Scheda ricontrollata dalla studentessa sul PDF dopo la stesura; le etichette `DRAFT` delle singole voci sono quelle della versione del 2026-11-13.*

| Campo | Valore |
|---|---|
| Paper | F. Le Floc'h, *Faster Monotone Implied Volatility Solver*, arXiv:2605.22427 **v3** |
| PDF di riferimento | `papers/pdf/LF2026_ThiopheneIV__arXiv2605.22427v3.pdf` (SHA-256 `868e062e…5119`, identico al PDF v3 di arXiv) |
| Sorgente LaTeX | `papers/source/LF2026_ThiopheneIV__arXiv2605.22427v3/thiophene_iv_mdpi.tex` (SHA-256 `400922c2…35ad`) |
| Ambito | §2.2 dopo l'eq. (4): Prop. 1–2, eq. (5)–(8), Remark 1, note sull'erfcx (p. 3–5). §3.1: definizione di $g$, Prop. 3, eq. (9)–(13) (p. 5–6). |
| Escluso | Valori numerici delle Tabelle 1–2 e delle Figure 1–2 (risultati sperimentali); seed L3 (§3.2); iterazioni (§3.3); protezioni (§3.5, App. B). |
| Prerequisiti | Parte 1: variabili $x$, $c$, $v$ (S06), eq. (3) (S11), eq. (4) (S12) |
| Report dei controlli | `method_specs/T1_ThiopheneIV_SPEC_Part2_verification_report.md` |

**Legenda.** È la stessa della Parte 1:
- tipi di voce: `SUPPORTED` / `INFERRED` / `IMPLEMENTATION_CHOICE` / `NOT_SPECIFIED` / `AMBIGUITY`;
- stato di revisione: `DRAFT` → `CHECKED_BY_STUDENT (data)` / `FLAGGED (motivo)`.

La numerazione continua quella della Parte 1 (S16…, I08…, C09…, A09…), così ogni codice è unico su tutta la scheda.

---

## Che cosa fa questa parte, in breve

[AI, per orientarsi; non è una voce della scheda]
- Il solver non lavora sul prezzo $c$ ma sul suo **logaritmo**, oppure sul logaritmo di $1-c$.
- Le Prop. 1–2 riscrivono questi logaritmi con la funzione **erfcx**. Così si possono calcolare anche quando il prezzo è troppo piccolo per essere rappresentato in doppia precisione.
- La Prop. 3 e le eq. (12)–(13) danno le **derivate** di questi logaritmi rispetto a $v$, che servono ai passi di Chebyshev e Halley (Parte 4). Riusano gli stessi due valori di erfcx.

---

## A. Affermazioni del paper (`SUPPORTED`)

### S16 — Proposizione 1: $\ln c$ tramite erfcx, eq. (5)–(6)
- **Contenuto:** con $h=x/v$ e $t=v/2$, il logaritmo del prezzo normalizzato si scrive con due valori di erfcx, $N^+$ e $N^-$.
- **Fonte:** LF2026 v3, p. 3, §2.2, **Proposition 1, eq. (5)–(6)**. LaTeX righe 257–268.
- **Ancora:** `the log-price admits the representation`
- **LaTeX:**
```latex
\ln\left(c\right) = -\tfrac{1}{2}(h^2 + t^2) - \ln\left(2\right) - \tfrac{x}{2}
           + \ln\left(N^+ - N^-\right),
```
```latex
N^+ = \erfcx\left(-(h+t)/\sqrt{2}\right), \qquad
  N^- = \erfcx\left(-(h-t)/\sqrt{2}\right).
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S17 — Dimostrazione della Proposizione 1
- **Contenuto:** tre ingredienti:
  1. si scrive $\Phi$ con erfc;
  2. si scrive erfc con erfcx;
  3. si usa $ht=x/2$.

  I due termini dell'eq. (3) hanno allora lo **stesso** fattore esponenziale, che si raccoglie prima di prendere il logaritmo.
- **Fonte:** LF2026 v3, p. 3, §2.2, dimostrazione della Prop. 1. LaTeX righe 271–288.
- **Ancora:** `share the common factor`
- **LaTeX:**
```latex
e^{-(h+t)^2/2}=e^{-(h^2+t^2)/2-x/2},
  \qquad
  e^{-x}e^{-(h-t)^2/2}=e^{-(h^2+t^2)/2-x/2}.
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** le identità usate, $\Phi(z)=\tfrac12\operatorname{erfc}(-z/\sqrt2)$ e $\operatorname{erfc}(z)=e^{-z^2}\operatorname{erfcx}(z)$, sono scritte nel testo della dimostrazione (righe 273 e 280).

### S18 — Proposizione 2: $\ln(1-c)$ tramite erfcx, eq. (7)–(8)
- **Contenuto:** stessa idea per il complemento $1-c$, con due valori $M^+$ e $M^-$. Qui i due termini si **sommano**.
- **Fonte:** LF2026 v3, p. 3, §2.2, **Proposition 2, eq. (7)–(8)**. LaTeX righe 291–305.
- **Ancora:** `the complementary log-price admits the representation`
- **LaTeX:**
```latex
\ln\left(1-c\right)
  = -\tfrac{1}{2}(h+t)^2 - \ln\left(2\right)
    + \ln\left(M^+ + M^-\right),
```
```latex
M^+ = \erfcx\left((h+t)/\sqrt{2}\right), \qquad
  M^- = \erfcx\left(-(h-t)/\sqrt{2}\right).
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S19 — Dimostrazione della Proposizione 2
- **Contenuto:** $1-c$ si scrive come **somma** di due erfc. Il fattore comune è $e^{-(h+t)^2/2}/2$, perché $ht=x/2$ implica $e^{-x}e^{-(h-t)^2/2}=e^{-(h+t)^2/2}$.
- **Fonte:** LF2026 v3, p. 3, §2.2, dimostrazione della Prop. 2. LaTeX righe 308–317.
- **Ancora:** `After writing`
- **LaTeX:**
```latex
1-c = \tfrac{1}{2}\erfc\left((h+t)/\sqrt{2}\right)
      + \tfrac{1}{2}e^{-x}\erfc\left(-(h-t)/\sqrt{2}\right).
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S20 — Quando si usa l'eq. (7)
- **Contenuto:** l'eq. (7) si usa quando $c_{\mathrm{target}}>1/2$. Evita la "perdita di scala" di $\ln c$ vicino al limite superiore del prezzo e richiede le stesse due valutazioni di erfcx dell'eq. (5).
- **Fonte:** LF2026 v3, p. 3, §2.2. LaTeX righe 320–322.
- **Ancora:** `is used whenever`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S21 — Remark 1: perché la forma logaritmica
- **Contenuto:** il paper afferma tre cose:
  - erfcx è "bounded and positive for all real $z$";
  - quindi $N^+-N^-$ resta calcolabile anche quando il prezzo andrebbe in underflow;
  - per questo l'obiettivo resta ben definito e derivabile anche per opzioni arbitrariamente deep OTM.
- **Fonte:** LF2026 v3, p. 3, §2.2, **Remark 1**. LaTeX righe 324–332.
- **Ancora:** `is bounded and positive for all`
- **Tipo:** SUPPORTED (come affermazione del paper) · **Revisione:** DRAFT
- **⚠️ Vedi A09 e A10:** la parola "bounded" non è corretta per $z<0$; inoltre il paper stesso segnala più avanti una cancellazione in $N^+-N^-$.

### S22 — Obiettivi di default e ruolo del ramo di Jäckel
- **Contenuto:**
  - le eq. (5) e (7) sono gli obiettivi di default del solver senza polish: passi di Euler–Chebyshev su $\ln c$, passi di Halley su $\ln(1-c)$;
  - il ramo "espanso" di Jäckel (App. C) si usa a parte, come prezzo di riferimento nei benchmark e come bersaglio del polish opzionale.
- **Fonte:** LF2026 v3, p. 3, §2.2. LaTeX righe 334–339.
- **Ancora:** `are the default ThiopheneIV iteration objectives`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S23 — Requisito sulla qualità di erfcx
- **Contenuto:**
  - serve una erfcx "di alta qualità", **non** il prodotto letterale $e^{z^2}\operatorname{erfc}(z)$ nella coda positiva;
  - l'autore valuta Apache Commons Numbers come la migliore, Cody (Netlib) "nearly as good", Johnson (Julia `SpecialFunctions.jl`) meno accurata ma forse sufficiente.
- **Fonte:** LF2026 v3, p. 4, §2.2. LaTeX righe 357–361. Rimanda all'App. D.
- **Ancora:** `not the literal product`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** la riga 362 del sorgente contiene un **commento non stampato** su SciPy (vedi A14). Non fa parte del paper.

### S24 — Diagnostica delle formule di prezzo (solo conclusioni qualitative)
- **Contenuto:** il paper confronta tre modi di calcolare il prezzo in doppia precisione contro un riferimento ad alta precisione:
  - CDF da manuale, eq. (3);
  - erfcx/log;
  - Jäckel espanso.

  Conclusioni qualitative: l'erfcx/log **migliora** sulla CDF nei casi pratici; il ramo espanso di Jäckel è ancora più pulito ed è il riferimento "last-bit".
- **Fonte:** LF2026 v3, p. 4, §2.2, Tabella 1, Figura 1 e testo. LaTeX righe 341–355 e 403–406. Tabella 2: p. 5, righe 440–471.
- **Ancora:** `the beta-normalised erfcx/log formula improves on the textbook CDF path`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:**
  - i **valori numerici** delle Tabelle 1–2 **non** sono trascritti: sono risultati sperimentali, fuori ambito;
  - questi test usano Apache Commons in Java, non SciPy;
  - sul percorso erfcx/log usato nei test vedi A12.

### S25 — La monotonia vale in aritmetica reale, non in doppia precisione
- **Contenuto:** il prezzo di Black reale è monotono in $v$. Una sua valutazione in doppia precisione può invece **diminuire** quando $v$ aumenta di un ulp, con tutte e tre le formule. Ridurre la cancellazione non dà una garanzia di monotonia in floating point.
- **Fonte:** LF2026 v3, p. 5, §2.2. LaTeX righe 421–428 e 473–480. Figura 2.
- **Ancora:** `The real Black price is monotone in total`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** il paper attribuisce questa distinzione a un **post di blog** dello stesso autore (bibitem `lefloc2024monotonicity`, righe 2005–2008), non a una pubblicazione con revisione.

### S26 — Obiettivo usato in §3.1
- **Contenuto:** in §3.1 l'obiettivo sulla coda bassa si chiama $g(v)=\ln c(x,v)-\ln c_{\mathrm{target}}$, con $h=x/v$ e $t=v/2$. Le sue derivate vengono dalla stessa decomposizione erfcx.
- **Fonte:** LF2026 v3, p. 5, §3.1 ("Log-Price Derivatives"). LaTeX righe 491–499.
- **Ancora:** `The derivatives needed by the Euler`
- **LaTeX:**
```latex
g(v)=\ln\left(c(x,v)\right)-\ln\left(c_{\mathrm{target}}\right),
  \qquad h=x/v,
  \qquad t=v/2.
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** qui l'obiettivo si chiama $g$; nell'eq. (4) si chiamava $f$ (vedi A13).

### S27 — Proposizione 3: derivate di $g_0=\ln c$, eq. (9)–(11)
- **Contenuto:** forme chiuse per la derivata prima di $g_0(v)=\ln c(x,v)$ e per i rapporti $g_0''/g_0'$ e $g_0^{(3)}/g_0'$.
- **Fonte:** LF2026 v3, p. 6, §3.1, **Proposition 3, eq. (9), (10), (11)**. LaTeX righe 501–515.
- **Ancora:** `admit closed-form`
- **LaTeX:**
```latex
g_0'(v) &= \frac{2/\sqrt{2\pi}}{N^+ - N^-},
```
```latex
\frac{g_0''(v)}{g_0'(v)} &= \frac{(h+t)(h-t)}{v} - g_0'(v),
```
```latex
\frac{g_0^{(3)}(v)}{g_0'(v)} &=
    \frac{-3h^2 - t^2 + (h^2-t^2)^2}{v^2}
    - 3\,g_0'(v)\,\frac{g_0''(v)}{g_0'(v)}
    - \bigl[g_0'(v)\bigr]^2.
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S28 — Dimostrazione della Proposizione 3 (solo abbozzata)
- **Contenuto:**
  - la vega normalizzata è $\partial c/\partial v=\phi(d_1)$, quindi $g_0'=\phi(d_1)/c$;
  - scrivendo $\phi$ in forma esponenziale e usando l'eq. (6) si ottiene l'eq. (9);
  - per le eq. (10)–(11) il paper dice solo che "follow by differentiating with respect to $v$ and simplifying".
- **Fonte:** LF2026 v3, p. 6, §3.1, dimostrazione della Prop. 3. LaTeX righe 517–526.
- **Ancora:** `is the standard normal density`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** i passaggi per le eq. (10)–(11) **non sono nel paper** (vedi A11, I10).

### S29 — Derivate sul ramo complementare, eq. (12)–(13)
- **Contenuto:** con $S=M^++M^-$ e $\ell_q(v)=\ln(1-c(x,v))$, il fattore esponenziale comune si semplifica nei rapporti. Restano la derivata prima e il rapporto $\ell_q''/\ell_q'$.
- **Fonte:** LF2026 v3, p. 6, §3.1, **eq. (12)–(13)**. LaTeX righe 528–538.
- **Ancora:** `The common exponential factor`
- **LaTeX:**
```latex
\ell_q'(v) &= -\frac{2}{\sqrt{2\pi}\,S},
```
```latex
\frac{\ell_q''(v)}{\ell_q'(v)}
  &= -(h+t)\left(\frac{1}{2}-\frac{x}{v^2}\right)
     + \frac{2}{\sqrt{2\pi}\,S}.
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** $\ell_q=\ln(1-c)$ è **decrescente** in $v$: è la stessa convenzione di segno dell'eq. (4) (Parte 1, A03).

### S30 — Costo e ordine di convergenza dichiarati
- **Contenuto:**
  - una volta noti i due valori di erfcx del ramo scelto, i rapporti tra derivate richiedono solo aritmetica elementare;
  - il passo di Halley sulla coda alta non richiede esponenziali in più;
  - i passi di Chebyshev e Halley costano "little more than a Newton step" e hanno convergenza locale **cubica** alla radice semplice.
- **Fonte:** LF2026 v3, p. 6, §3.1. LaTeX righe 539–547.
- **Ancora:** `cost little more than a Newton`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** la convergenza cubica è un'affermazione standard sui metodi del terzo ordine. Qui non è dimostrata (le prove sono in App. F–G, Parte 4). Il "costo" non è misurato in questa sezione.

---

## B. Deduzioni dell'assistente AI (`INFERRED`)

### I08 — Verifica algebrica della Prop. 1
- **Contenuto:** dai passi di S17:
  $c=\tfrac12 e^{-(h^2+t^2)/2-x/2}\,(N^+-N^-)$.
  Prendendo il logaritmo si ottiene esattamente l'eq. (5).
- **Controllo AI:** numerico in multiprecisione (60 cifre), 300 punti con $x\in[-5,0]$ (incluso $x=0$) e $v\in[0.03,5]$: differenza assoluta massima tra eq. (5) e $\ln$ dell'eq. (3) pari a $7\times10^{-55}$. **Non è una dimostrazione.**
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I09 — Verifica algebrica della Prop. 2
- **Contenuto:** $1-c=\tfrac12 e^{-(h+t)^2/2}(M^++M^-)$, da cui l'eq. (7).
- **Controllo AI:** stessi 300 punti; differenza assoluta massima $3\times10^{-58}$.
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I10 — Controllo numerico delle eq. (9)–(11)
- **Contenuto:** le eq. (9)–(11) sono state confrontate con le derivate di $\ln c(x,v)$ calcolate numericamente in multiprecisione (`mpmath.diff`).
- **Controllo AI:** 300 punti; errore relativo massimo:
  - eq. (9): $3\times10^{-55}$;
  - eq. (10): $8\times10^{-52}$;
  - eq. (11): $1.5\times10^{-48}$.

  L'errore cresce con l'ordine della derivata, coerentemente con la differenziazione numerica.
- **Limite:** è un confronto numerico su punti campione. **La derivazione analitica delle eq. (10)–(11) non è stata fatta a mano**, né dal paper né da noi (A11).
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I11 — Controllo numerico delle eq. (12)–(13)
- **Contenuto:** stesso confronto per $\ln(1-c)$.
- **Controllo AI:** 271 punti (sono esclusi quelli con $c<10^{-8}$, dove $\ln(1-c)$ è troppo piatto per la differenziazione numerica); errore relativo massimo $2\times10^{-60}$ per entrambe le equazioni.
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I12 — Struttura comune delle eq. (10) e (13)
- **Contenuto:** con $d_1=h+t$ e $\partial d_1/\partial v=\tfrac12-x/v^2=(t-h)/v$, entrambi i rapporti hanno la forma "$-d_1\,\partial d_1/\partial v$ meno la derivata logaritmica":
  - eq. (10): $\dfrac{g_0''}{g_0'}=\dfrac{(h+t)(h-t)}{v}-g_0' = -d_1\dfrac{\partial d_1}{\partial v}-g_0'$;
  - eq. (13): $\dfrac{\ell_q''}{\ell_q'}=-d_1\dfrac{\partial d_1}{\partial v}+\dfrac{2}{\sqrt{2\pi}S} = -d_1\dfrac{\partial d_1}{\partial v}-\ell_q'$.

  Viene da $g'=\phi(d_1)/c$ (oppure $-\phi(d_1)/(1-c)$) e da $\phi'(d_1)=-d_1\phi(d_1)$.
- **Utilità:** un controllo di coerenza che si può fare a mano in poche righe. È un buon esercizio di verifica umana.
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I13 — Segno degli argomenti di erfcx
- **Contenuto:** poiché $x\le0$, si ha $d_2=h-t=x/v-v/2\le0$. Quindi:
  - $N^-$ e $M^-$ hanno argomento $-d_2/\sqrt2\ge0$ e restano tra 0 e 1;
  - $N^+$ ha argomento $-d_1/\sqrt2$, **negativo quando $d_1>0$**;
  - $M^+$ ha argomento $d_1/\sqrt2$, **negativo quando $d_1<0$**.

  Esempio: con $x=-0.1$, $d_1>0$ per $v>\sqrt{0.2}\approx0.447$.
- **Rilevanza:** è per gli argomenti negativi che erfcx diventa grande (A09).
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I14 — Le derivate di $g$ e di $g_0$ coincidono
- **Contenuto:** $g$ (S26) e $g_0=\ln c$ (S27) differiscono per la costante $\ln c_{\mathrm{target}}$. Quindi $g'=g_0'$, $g''=g_0''$, $g'''=g_0'''$: la Prop. 3 si applica direttamente all'obiettivo $g$.
- **Tipo:** INFERRED · **Revisione:** DRAFT

---

## C. Scelte di implementazione e lacune

*Tutte le righe di questa tabella sono in stato **`DRAFT`**. Sono proposte, non decisioni.*

| ID | Punto | Cosa dice il paper | Cosa dovremo decidere noi |
|---|---|---|---|
| C09 | Quale erfcx usare in Python | Chiede una erfcx "di alta qualità" e valuta solo implementazioni Java, C e Julia (S23) | Testare `scipy.special.erfcx` contro `mpmath` su tutto l'intervallo di argomenti che il solver usa davvero (I13), **prima** di adottarla. Un controllo preliminare del 2026-11-12 (dal benchmark prematuro, non validato) indicava errori fino a circa 250 eps per $z\approx-24$ — IMPLEMENTATION_CHOICE |
| C10 | Overflow di $N^+$ o $M^+$ per argomenti molto negativi | NOT_SPECIFIED in queste sezioni (A09) | Da definire con le protezioni (Parte 4, App. B): ramo o controllo per $d_1$ molto grande in modulo — IMPLEMENTATION_CHOICE |
| C11 | $N^+-N^-\le0$ in doppia precisione (cancellazione near-ATM) | Il paper riconosce la cancellazione (A10) e la tratta con il ramo di Bachelier (App. B, Parte 4) | Controllo esplicito prima di $\ln(N^+-N^-)$ — IMPLEMENTATION_CHOICE |
| C12 | Calcolare o no la derivata terza, eq. (11) | Le formule dei passi (15)–(16) usano $g$, $g'$, $g''$. L'eq. (11) è usata nella dimostrazione dell'App. F (p. 22, LaTeX riga 1752) | [AI] Non serve nel codice dei passi; serve per verificare la dimostrazione. Da confermare leggendo §3.3 (Parte 4) — IMPLEMENTATION_CHOICE |

---

## D. Ambiguità e incoerenze (`AMBIGUITY`)

### A09 — "erfcx è limitata per ogni $z$ reale" non è corretto
- **Cosa dice il paper:** Remark 1 (p. 3, LaTeX righe 325–327): "erfcx … is bounded and positive for all real $z$".
- **Problema:**
  - erfcx è **positiva** per ogni $z$;
  - è **limitata** (tra 0 e 1) solo per $z\ge0$;
  - per $z\to-\infty$ cresce come $2e^{z^2}$.
- **Evidenza [AI]:**
  - $\operatorname{erfcx}(-5)\approx1.44\times10^{11}$;
  - $\operatorname{erfcx}(-27)\approx8\times10^{316}$, oltre il massimo della doppia precisione (circa $1.8\times10^{308}$).
- **Quando conta:** $N^+$ ha argomento negativo quando $d_1>0$ (I13). L'overflow richiede però $d_1\gtrsim37.6$. Poiché $d_1\le v/2$ per $x\le0$, servirebbe $v\gtrsim75$: in pratica irrilevante per dati realistici.
- **Conclusione:** l'affermazione è imprecisa come enunciato matematico. La conclusione pratica del Remark (calcolabilità nelle code profonde OTM, dove gli argomenti sono positivi) non sembra intaccata.
- **Da fare:** controllo umano. È un candidato a una domanda all'autore (Q22).
- **Revisione:** DRAFT

### A10 — $N^+-N^-$ "resta calcolabile", ma può perdere cifre
- **Cosa dice il paper:**
  - Remark 1 (p. 3): $N^+-N^-$ resta calcolabile anche quando il prezzo andrebbe in underflow;
  - §4.1 (p. 8, LaTeX righe 658–660): l'obiettivo erfcx/log "can lose relative bits in nearly-ATM, very-low-volatility cases because it subtracts two close erfcx values".
- **Lettura [AI]:** le due affermazioni non si contraddicono, ma vanno lette insieme:
  - "calcolabile" significa che non va in underflow;
  - non significa "accurato": vicino all'ATM con $v$ piccolo $N^+\approx N^-$ e la differenza perde cifre.
- **Revisione:** DRAFT

### A11 — Le eq. (10)–(11) non sono dimostrate nel paper
- La dimostrazione della Prop. 3 dice solo "follow by differentiating … and simplifying" (p. 6, LaTeX righe 524–525).
- Abbiamo solo un controllo numerico (I10). Per l'eq. (10) la verifica a mano è breve (I12). L'eq. (11) richiede più calcoli.
- **Revisione:** DRAFT

### A12 — Il percorso "erfcx/log" dei test non è letteralmente l'eq. (5)
- Il paper chiama l'eq. (5) "beta-normalised erfcx/log formula" (p. 3–4, LaTeX righe 344–345).
- Ma descrive l'implementazione dei test così: si calcola $\beta=c\sqrt{e^x}$ con erfcx, **poi si divide** per $\sqrt{e^x}$ (righe 349–351).
- Le due cose sono equivalenti in aritmetica reale; in doppia precisione possono dare errori diversi. Non è chiaro se i valori delle Tabelle 1–2 si riferiscano esattamente all'eq. (5).
- **Revisione:** DRAFT

### A13 — Nomi diversi per gli stessi oggetti, o lo stesso nome per oggetti diversi
| Simbolo | Significati | Dove |
|---|---|---|
| obiettivo coda bassa | $f$ nell'eq. (4); $g$ in §3.1; $F$ nell'Introduzione | p. 2, p. 5, p. 1 |
| $g_0$ | $\ln c$ senza la costante | Prop. 3, p. 6 |
| $S$ | $M^++M^-$ (eq. (12)–(13)) contro prezzo spot $S=100$ negli esempi | p. 6 contro App. A.3, p. 14 |
| $t$ | $v/2$ | qui; non va confuso con il tempo $T$ |
- **Revisione:** DRAFT

### A14 — Commento non stampato su SciPy nel sorgente
- Il `.tex` (riga 362) contiene un commento disattivato, assente dal PDF: in una diagnostica a un ulp, l'erfcx di SciPy produceva "visibly larger local step noise".
- **Non è un'affermazione del paper.** La registriamo solo perché motiva il test di C09.
- **Revisione:** DRAFT
