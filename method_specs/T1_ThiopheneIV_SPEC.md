# Scheda metodologica — ThiopheneIV (LF2026) · Parte 1: problema, variabili, normalizzazione, equazioni (1)–(4)

*Versione 0.2 — 2026-11-13. Scheda ricontrollata dalla studentessa sul PDF dopo la stesura; le etichette `DRAFT` delle singole voci sono quelle della versione del 2026-11-13.*

*Modifiche rispetto alla v0.1 (richieste dalla studentessa dopo una prima lettura):*
- *nota aggiunta a S09;*
- *nuove voci S14, S15, I07, C07, C08;*
- *voci riscritte I04, A02, A03.*

*Le formule copiate dal sorgente non sono cambiate.*

| Campo | Valore |
|---|---|
| Paper | F. Le Floc'h, *Faster Monotone Implied Volatility Solver*, arXiv:2605.22427 **v3** (2026-05-27) |
| PDF di riferimento | `papers/pdf/LF2026_ThiopheneIV__arXiv2605.22427v3.pdf` — SHA-256 `868e062e…5119`, **identico** al PDF v3 scaricato da arXiv il 2026-11-13 |
| Sorgente LaTeX | `papers/source/LF2026_ThiopheneIV__arXiv2605.22427v3/thiophene_iv_mdpi.tex` (dall'archivio arXiv `e-print/2605.22427v3`) |
| Pagine | Pagine del PDF locale. In questo paper coincidono con il numero stampato a piè di pagina. |
| Ambito | Solo §2.1 (p. 2) ed eq. (4) (§2.2, p. 2). **Escluso**: Prop. 1–3, seed, iterazioni, protezioni. |
| Report dei controlli | `method_specs/T1_ThiopheneIV_SPEC_verification_report.md` |

## Legenda

**Tipo di voce**
- `SUPPORTED` — affermato esplicitamente dal paper, nel punto citato.
- `INFERRED` — deduzione dell'assistente AI a partire dal paper (es. un passaggio algebrico). Va controllata.
- `IMPLEMENTATION_CHOICE` — decisione nostra, necessaria per usare il metodo, che il paper non prende.
- `NOT_SPECIFIED` — il paper non dice nulla su questo punto.
- `AMBIGUITY` — incoerenza, lacuna o punto poco chiaro nel paper.

**Stato di revisione** (umano): `DRAFT` → `CHECKED_BY_STUDENT (data)` oppure `FLAGGED (motivo)`.

**Formato delle voci**
- *Ancora*: poche parole che si trovano sulla pagina citata. Il controllo automatico le cerca nel testo estratto dal PDF, ignorando gli spazi.
- *LaTeX*: copia **testuale** del sorgente. Il controllo automatico verifica che compaia identica nel `.tex`.

---

## A. Affermazioni del paper (`SUPPORTED`)

### S01 — Input del problema
- **Contenuto:** gli input sono prezzi **non scontati** di call ($C$) e put ($P$), il forward $F$, lo strike $K$ e il tempo a scadenza $T$.
- **Fonte:** LF2026 v3, p. 2, §2.1 (testo, non numerato). LaTeX righe 180–181.
- **Ancora:** `Let C and P denote undiscounted call and put prices with forward`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S02 — Definizioni di ATM, OTM, ITM
- **Contenuto:** ATM se $F=K$; near ATM se $|\ln(F/K)|$ è "piccolo"; call OTM se $F<K$; put OTM se $F>K$; i casi opposti sono ITM.
- **Fonte:** LF2026 v3, p. 2, §2.1. LaTeX righe 181–184.
- **Ancora:** `A call is out of the money (OTM) when`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** "piccolo" non è quantificato qui → vedi A08.

### S03 — Ordinamento della coppia forward–strike
- **Contenuto:** si definiscono $F_*$ (il minore tra $F$ e $K$) e $K_*$ (il maggiore), quindi $F_*/K_*\le 1$.
- **Fonte:** LF2026 v3, p. 2, §2.1 (display non numerato). LaTeX righe 187–190.
- **Ancora:** `we order the forward–strike pair as`
- **LaTeX:**
```latex
F_* = \min(F,K), \qquad K_* = \max(F,K), \qquad
  \frac{F_*}{K_*}=\min(F/K,K/F) \le 1.
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S04 — Prezzo OTM tramite put–call parity
- **Contenuto:** ogni prezzo viene trasformato nel prezzo di una call OTM $C_{\mathrm{OTM}}$, in quattro casi.
- **Fonte:** LF2026 v3, p. 2, §2.1 (display non numerato). LaTeX righe 194–201.
- **Ancora:** `The corresponding OTM value is obtained by put–call parity`
- **LaTeX:**
```latex
C_{\mathrm{OTM}}=
\begin{cases}
  C, & \text{call and } F\le K,\\
  C-(F-K), & \text{call and } F>K,\\
  P, & \text{put and } F>K,\\
  P-(K-F), & \text{put and } F<K.
\end{cases}
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Note:** il caso "put con $F=K$" non è coperto (A02). L'estrazione automatica del PDF restituisce le righe in un ordine diverso (A06): l'ordine va controllato a vista.

### S05 — Rappresentazione unica
- **Contenuto:** ogni input "ammissibile" diventa una call OTM non scontata su $(F_*,K_*)$. Le put OTM si trattano scambiando forward e strike.
- **Fonte:** LF2026 v3, p. 2, §2.1. LaTeX righe 191–192 e 202–203.
- **Ancora:** `every admissible input is represented as an undiscounted OTM call`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** "ammissibile" non è definito in §2.1 (A05).

### S06 — Variabili della risoluzione, eq. (1)
- **Contenuto:** log-moneyness ordinata $x\le0$, prezzo normalizzato $c$, total volatility $v=\sigma\sqrt T$.
- **Fonte:** LF2026 v3, p. 2, §2.1, **eq. (1)**. LaTeX righe 205–210 (`\label{eq:normalise}`).
- **Ancora:** `The variables passed to the scalar inversion are`
- **LaTeX:**
```latex
x = \ln\left(\frac{F_*}{K_*}\right) \le 0, \qquad
  e^x = \frac{F_*}{K_*}, \qquad
  c = \frac{C_{\mathrm{OTM}}}{F_*}, \qquad
  v = \sigma\sqrt{T}.
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S07 — Prezzo "sqrt-forward", eq. (2)
- **Contenuto:** una seconda scala di prezzo, $\beta$.
- **Fonte:** LF2026 v3, p. 2, §2.1, **eq. (2)**. LaTeX righe 215–218 (`\label{eq:beta-normalise}`).
- **Ancora:** `We also use the sqrt-forward normalised price`
- **LaTeX:**
```latex
\beta = c e^{x/2} = \frac{C_{\mathrm{OTM}}}{\sqrt{F_*K_*}},
  \qquad c=\beta e^{-x/2}.
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S08 — Ruolo di $\beta$
- **Contenuto:** $\beta$ è solo un cambio di scala del prezzo; l'input del solver resta $c$.
- **Fonte:** LF2026 v3, p. 2, §2.1. LaTeX righe 220–221.
- **Ancora:** `This is only a change of price scale`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S09 — Motivazione della normalizzazione
- **Contenuto:** la normalizzazione elimina il valore intrinseco prima dell'inversione. Le opzioni ITM si prezzano tramite la gamba OTM, evitando la cancellazione dovuta a sottrarre un valore intrinseco grande.
- **Fonte:** LF2026 v3, p. 2, §2.1. LaTeX righe 223–226.
- **Ancora:** `This normalisation removes intrinsic value before inversion`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota — due problemi diversi da non confondere:**
  - **(a) Ciò che il paper afferma qui:** il vantaggio è **interno all'inversione**. Il solver lavora sul prezzo della gamba OTM, quindi la funzione obiettivo non contiene mai la differenza "prezzo ITM − valore intrinseco".
  - **(b) Ciò che la normalizzazione non risolve:** se il dato disponibile è una quotazione ITM già arrotondata, la conversione $C_{\mathrm{OTM}}=C-(F-K)$ (S04) esegue proprio quella sottrazione sul dato di input. La precisione persa nell'arrotondamento non si recupera.
  - Il paper riconosce il problema (b) solo nell'Introduzione (S14). La sua stima è in I07; la scelta operativa in C07.

### S10 — Notazione $\Phi$
- **Contenuto:** $\Phi$ è la funzione di ripartizione (CDF) della normale standard, in tutto il paper.
- **Fonte:** LF2026 v3, p. 2, §2.1. LaTeX righe 228–229.
- **Ancora:** `denotes the standard normal cumulative distribution function`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S11 — Formula di Black normalizzata, eq. (3)
- **Contenuto:** il prezzo normalizzato della call OTM in funzione di $x$ e $v$.
- **Fonte:** LF2026 v3, p. 2, §2.1, **eq. (3)**. LaTeX righe 233–236 (`\label{eq:black}`).
- **Ancora:** `In these coordinates the Black formula for the normalised OTM call price is`
- **LaTeX:**
```latex
c(x, v) = \Phi\left(\frac{x}{v} + \frac{v}{2}\right)
    - e^{-x}\Phi\left(\frac{x}{v} - \frac{v}{2}\right).
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S12 — Obiettivo "a coda più piccola", eq. (4)
- **Contenuto:** dato il prezzo osservato $c_{\mathrm{target}}$, il solver cerca lo zero di $f(v)$. Usa il logaritmo del prezzo se $c_{\mathrm{target}}\le1/2$, il logaritmo del complemento $1-c$ altrimenti.
- **Fonte:** LF2026 v3, p. 2, **§2.2** (non §2.1: vedi A01), **eq. (4)**. LaTeX righe 246–254 (`\label{eq:objective}`).
- **Ancora:** `ThiopheneIV uses the smaller tail`
- **LaTeX:**
```latex
f(v)=
  \begin{cases}
    \ln\left(c(x,v)\right)-\ln\left(c_{\mathrm{target}}\right),
      & c_{\mathrm{target}}\le 1/2,\\[3pt]
    \ln\left(1-c(x,v)\right)-\ln\left(1-c_{\mathrm{target}}\right),
      & c_{\mathrm{target}}>1/2.
  \end{cases}
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Note:** segno della seconda riga diverso altrove (A03); simbolo $f$ usato anche per la vega (A04).

### S13 — Scelta dello spazio logaritmico, attribuita ad altri autori
- **Contenuto:** l'iterazione avviene sul logaritmo del prezzo e non sul residuo del prezzo, "seguendo" Jäckel e Choi et al.
- **Fonte:** LF2026 v3, p. 2, §2.2. LaTeX righe 241–243.
- **Ancora:** `the iteration is performed in logarithmic price space`
- **Tipo:** SUPPORTED (come affermazione di LF2026) · **Revisione:** DRAFT
- **Nota:** che Jäckel 2015 e CHS2024 facciano davvero così **non è verificato**: nessuno dei due è stato letto.

### S14 — Perdita di valore temporale prima del solver
- **Contenuto:** il paper riconosce che, nei prezzi quasi ITM, il valore temporale si può perdere **prima** che il solver venga chiamato. È il problema (b) della nota a S09.
- **Fonte:** LF2026 v3, p. 1, §1 (Introduction). LaTeX righe 127–128.
- **Ancora:** `in-the-money prices can lose time value before the solver is called`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** il paper lo elenca tra le difficoltà numeriche, ma non dà una stima quantitativa → vedi I07.

### S15 — Esistenza e unicità della soluzione nel modello di Black
- **Contenuto:** nel modello di Black, con $x\le0$, il prezzo normalizzato è continuo e strettamente monotono in $v$, tra 0 (per $v\downarrow0$) e 1 (per $v\to\infty$). Quindi per ogni obiettivo in $(0,1)$ esiste **una sola** soluzione $v_*\in(0,\infty)$.
- **Fonte:** LF2026 v3, p. 24, App. G, dimostrazione del Theorem A2. LaTeX righe 1856–1858.
  - Il paper scrive l'argomento per $Q=1-c$: "continuous and strictly decreasing from 1 … to 0 … unique solution $v_*$ for every $Q_*\in(0,1)$".
  - La monotonia viene dalla vega positiva: $Q'=-f(v)$ con $f=\phi(d_1)$ (p. 24, LaTeX righe 1849–1854).
- **Ancora:** `is continuous and strictly decreasing from`
- **Fonte collegata:** App. F, p. 20 (LaTeX righe 1599–1601) afferma "The unique positive root $v_*$" per $c_{\mathrm{target}}\in(0,1)$, senza argomento in quel punto.
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Ambito:** è un risultato **matematico, dentro il modello di Black, in aritmetica reale**. Non dice nulla sulla qualità dei dati di mercato: le ipotesi aggiuntive necessarie per le quotazioni reali sono in I04 (parte B) e nella sezione C.

---

## B. Deduzioni dell'assistente AI (`INFERRED`)

### I01 — Da dove viene l'eq. (3)
- **Contenuto:** l'eq. (3) è la formula di Black **non scontata** per una call con forward $F_*$ e strike $K_*$, divisa per $F_*$:
  $C = F_*\Phi(d_1) - K_*\Phi(d_2)$, con $d_1 = x/v + v/2$, $d_2 = x/v - v/2$, e $K_*/F_* = e^{-x}$.
- **Base:** S06, S11. Il paper **non** scrive $d_1$ in §2.1. Lo definisce in App. F come $d_1(v)=x/v+v/2$ (p. 20, LaTeX riga 1602).
- **Controllo AI:** verificato in multiprecisione su 2000 punti casuali: differenza massima $2\times10^{-50}$ (precisione di calcolo usata: 50 cifre). È un controllo di coerenza, **non** una dimostrazione.
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I02 — Perché funziona lo "scambio" per le put OTM
- **Contenuto:** una put con forward $F$ e strike $K$ vale quanto una call con forward $K$ e strike $F$. Quindi per una put OTM ($F>K$) si ha $F_*=K$, $K_*=F$ e $c=P/K$.
- **Base:** S04, S05.
- **Controllo AI:** stesso test multiprecisione di I01, sia partendo da call sia da put: differenza massima $1.5\times10^{-50}$.
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I03 — Algebra dell'eq. (2)
- **Contenuto:** $c\,e^{x/2} = \dfrac{C_{\mathrm{OTM}}}{F_*}\sqrt{\dfrac{F_*}{K_*}} = \dfrac{C_{\mathrm{OTM}}}{\sqrt{F_*K_*}}$. È coerente con l'eq. (1).
- **Controllo AI:** verificato numericamente (differenza massima $7\times10^{-51}$).
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I04 — Quando $0<c<1$ garantisce una vol implicita unica
- **Tipo:** INFERRED (parte A ricostruita dal paper; parte B proposta AI) · **Revisione:** DRAFT
- **Dove ne parla il paper:** §2.1 **non** dice nulla sull'intervallo di $c$. $c\in(0,1)$ compare:
  - come filtro dei dataset (App. A.2, p. 14, LaTeX righe 1103–1107);
  - come ipotesi dei teoremi (App. F, p. 20, LaTeX riga 1600: $c_{\mathrm{target}}\in(0,1)$; App. G, p. 23: $Q_*\in(0,1)$);
  - nell'argomento di esistenza e unicità (S15, p. 24).

**Parte A — Risultato matematico, nel modello di Black.** È la stessa conclusione di S15, riscritta per $c$ invece che per $Q=1-c$.

Ipotesi:
1. $F>0$, $K>0$, quindi $x=\ln(F_*/K_*)$ è finito e $x\le0$;
2. modello di Black: prezzo europeo **non scontato**, eq. (3);
3. $c$ è un numero reale (aritmetica esatta), con $0<c<1$.

Argomento:
- $\partial c/\partial v=\phi(d_1)>0$, quindi $c(x,\cdot)$ è continua e strettamente crescente;
- $c\to0$ per $v\downarrow0$, anche per $x=0$;
- $c\to1$ per $v\to\infty$.

Conclusione: per ogni $c\in(0,1)$ esiste un solo $v_*\in(0,\infty)$. Se inoltre $T>0$, anche $\sigma=v_*/\sqrt T$ è unica.

**Casi limite (sempre nel modello):**
| Valore di $c$ | Significato | Soluzione |
|---|---|---|
| $c=0$ | valore temporale nullo | nessun $v>0$; corrisponde al limite $v\to0$ |
| $c=1$ | call OTM che vale quanto $F_*$ | nessun $v$ finito; corrisponde al limite $v\to\infty$ |
| $c<0$ | prezzo sotto il valore intrinseco | nessuna soluzione (viola il non arbitraggio) |
| $c>1$ | call OTM che vale più di $F_*$ | nessuna soluzione (viola il non arbitraggio) |
| $T=0$ | scadenza raggiunta | $\sigma$ non definita, anche se $v$ lo è |

**Parte B — Ipotesi e controlli aggiuntivi per le quotazioni reali** (non garantiti dal risultato della parte A; proposta AI, da decidere):
1. **Stile europeo.** Per le opzioni americane l'eq. (3) non è il modello del prezzo (C05).
2. **Forward e discount factor corretti.** Un errore su $F$ o su $D$ cambia $x$ e $c$, e può portare $c$ fuori da $(0,1)$ anche quando il prezzo di mercato è coerente (C01, C02).
3. **$T>0$ con una convenzione di calcolo dei giorni dichiarata** (C03).
4. **Tipo e qualità della quotazione:** bid, ask o mid (C06); quotazioni stantie o non sincrone con il sottostante.
5. **Controllo esplicito $0<c<1$ prima dell'inversione**, con un codice d'errore se fallisce (C04).
6. **Quotazioni solo ITM con valore temporale piccolo:** l'esistenza matematica vale, ma la vol ricavata può essere poco informativa (S14, I07, C07).
7. **Condizionamento numerico.** Distinto dall'esistenza:
   - $c$ molto vicino a 1 → vega minuscola, vol mal condizionata (esempio "saturated", App. A.3, p. 14: vega normalizzata $5.19\times10^{-6}$);
   - $c$ molto piccolo → rischio di underflow (filtro $\ln c\ge-708$, App. A.2, p. 14).

### I05 — Legame con la notazione Mingone
- **Contenuto:** con $k=\ln(K/F)$ (convenzione dei paper Mingone) si ha $x=-|k|$.
  - Per una call OTM ($K>F$): $x=-k$.
  - Per una put OTM ($K<F$): $x=k$.
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I06 — Il cambio di segno nell'eq. (4) non cambia la soluzione
- **Contenuto:** $f$ e $-f$ hanno lo stesso zero. Inoltre i passi di Newton ($f/f'$) e di Halley ($ff''/f'^2$) non cambiano se si cambia segno a $f$.
- **Base:** A03.
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I07 — Effetto di un errore sul prezzo ITM in ingresso
- **Contenuto:**
  - Supponiamo che il prezzo ITM osservato $C$ abbia un errore assoluto $\delta$. Le fonti possono essere: il tick di prezzo, l'arrotondamento a double ($\approx\varepsilon\,C$), errori su $F$ o su $D$.
  - Allora $C_{\mathrm{OTM}}=C-(F-K)$ ha lo **stesso** errore assoluto $\delta$, ma l'errore relativo diventa $\delta/C_{\mathrm{OTM}}$. Questo è grande quando il valore temporale $C_{\mathrm{OTM}}$ è piccolo.
  - Con $\Delta c=\delta/F_*$, l'errore sulla total volatility è circa
    $$\Delta v \approx \frac{\Delta c}{\phi(d_1)},\qquad d_1=\frac{x}{v}+\frac{v}{2}.$$
- **Natura della stima — importante:**
  - È una stima di **sensibilità locale al primo ordine**: si linearizza $c(x,v)$ attorno alla soluzione.
  - Vale solo se la perturbazione $\Delta c$ è **sufficientemente piccola** e se la **vega $\phi(d_1)$ è positiva** e non trascurabile su quell'intervallo.
  - **Non è un limite superiore dell'errore**: non garantisce che l'errore vero sia minore.
  - Smette di valere in tre casi:
    - quando la vega è molto piccola (code profonde, $c$ vicino a 1);
    - quando $\Delta c$ è paragonabile a $c$ o a $1-c$;
    - quando la perturbazione porta $c$ fuori da $(0,1)$: lì la vol non esiste (I04).
- **Base:** S04, S09 (nota, punto b), S14. La derivata $\partial c/\partial v=\phi(d_1)$ è in I01 e S15. **Il paper non contiene questa stima.**
- **Tipo:** INFERRED · **Revisione:** DRAFT

---

## C. Scelte di implementazione e lacune (`IMPLEMENTATION_CHOICE` / `NOT_SPECIFIED`)

*Tutte le righe di questa tabella sono in stato **`DRAFT`**. Sono proposte, non decisioni: vanno discusse con il professore.*

| ID | Punto | Cosa dice il paper | Cosa dovremo decidere noi |
|---|---|---|---|
| C01 | Prezzi di mercato scontati | Lavora solo con prezzi non scontati (S01) | Dividere il prezzo per il discount factor $D_0(T)$ prima di normalizzare. Da dove viene $D$? (Q2) — IMPLEMENTATION_CHOICE |
| C02 | Forward $F$ | NOT_SPECIFIED: lo assume noto | Put–call parity (MM2022_NoArbSVI §7.2) o curva tassi + dividendi (Q2) — IMPLEMENTATION_CHOICE |
| C03 | Tempo $T$ | NOT_SPECIFIED: nessuna convenzione di calcolo dei giorni | Convenzione da fissare con i dati — IMPLEMENTATION_CHOICE |
| C04 | Prezzi con $c\notin(0,1)$ | NOT_SPECIFIED in §2.1 (solo filtro dei dataset, I04) | Restituire un codice "non invertibile" esplicito (Q5) — IMPLEMENTATION_CHOICE |
| C05 | Opzioni americane | NOT_SPECIFIED: il modello è Black europeo | Fuori ambito per ThiopheneIV; da decidere per i singoli titoli (Q1) |
| C06 | Bid, ask o mid | NOT_SPECIFIED | Q6 |
| C07 | Quotazioni ITM | Converte con la parity (S04). Riconosce che il valore temporale si può perdere prima del solver (S14), ma non dice cosa fare | (i) Se allo stesso strike esistono sia la call sia la put, usare **direttamente la quotazione OTM**. (ii) Se esiste solo la quotazione ITM, segnalarla quando il valore temporale stimato $C_{\mathrm{OTM}}$ non è grande rispetto all'incertezza del prezzo (tick, spread). La soglia è da fissare. Vedi I07 — IMPLEMENTATION_CHOICE |
| C08 | Put con $F=K$ (put ATM) | NOT_SPECIFIED: la tabella S04 non copre il caso (A02) | Porre $C_{\mathrm{OTM}}=P$, $F_*=K_*=F$, $x=0$. Giustificazione [AI]: all'ATM la parity dà $C=P$ in teoria. Con dati reali le quotazioni di call e put ATM possono differire (bid/ask): quale usare, o se combinarle, si decide con Q6 — IMPLEMENTATION_CHOICE |

---

## D. Ambiguità e incoerenze (`AMBIGUITY`)

### A01 — L'eq. (4) non è in §2.1
- L'eq. (4) è in **§2.2** ("Tail-Log Objective and erfcx Decomposition"), sempre a p. 2. Le eq. (1)–(3) sono in §2.1.
- **Fonte:** LaTeX righe 239–254; PDF p. 2.
- **Revisione:** DRAFT

### A02 — Put con $F=K$ non coperta dalla tabella dei casi
- **Lacuna nel paper:** i casi delle put sono "$F>K$" e "$F<K$" (S04; p. 2, LaTeX righe 198–199). La put ATM ($F=K$) non è elencata.
- **Come la trattiamo:** come **dettaglio di implementazione**, vedi C08. Il controllo numerico AI ($C-P=0$ per $F=K=100$, $v=0.3$) è nel report di verifica.
- **Revisione:** DRAFT

### A03 — Segno dell'obiettivo sulla coda alta
**Formula originale.** L'eq. (4) resta **identica al sorgente** (S12, LaTeX righe 246–254). La sua seconda riga è $\ln(1-c(x,v))-\ln(1-c_{\mathrm{target}})$, che **decresce** al crescere di $v$.

**Dove compaiono le due convenzioni** (fatti verificabili sul paper):

| Punto | Forma dell'obiettivo sulla coda alta | Andamento in $v$ |
|---|---|---|
| Introduzione, p. 1 (LaTeX riga 157) | $F(v)=\ln(1-c_{\mathrm{target}})-\ln(1-c(x,v))$ | crescente |
| **Eq. (4)**, §2.2, p. 2 (LaTeX righe 246–254) | $\ln(1-c(x,v))-\ln(1-c_{\mathrm{target}})$ | decrescente |
| §3.3, eq. (16), p. 7 (LaTeX righe 600–607) | $\eta_n=-(\ell_q(v_n)-\ell_q(v_*))/\ell_q'(v_n)$, con $\ell_q(v)=\ln(1-c(x,v))$ ed eq. (12), p. 6: **stessa convenzione dell'eq. (4)** | decrescente |
| App. G, eq. (A26), p. 23 (LaTeX righe 1814–1817) | $G(v)=\ln Q_*-\ln Q(x,v)$, che il paper chiama "increasing complementary log objective" | crescente |

Il testo principale (eq. (4), (12)–(13), (16)) è quindi coerente al suo interno. La convenzione opposta compare solo nell'Introduzione e nell'Appendice G. **Il paper non commenta la differenza.**

**Spiegazione proposta** ([AI], `INFERRED`, separata dalla formula):
- **Perché l'Appendice G usa la forma crescente.** Probabilmente per scrivere la dimostrazione con una funzione crescente e convessa: il paper usa $G'(v)=y(v)>0$ a p. 24 (LaTeX righe 1849–1854). È lo stesso schema della coda bassa, dove $\ln c(x,v)-\ln c_{\mathrm{target}}$ è già crescente.
- **Perché la differenza è innocua.** $f$ e $-f$ hanno lo stesso zero, e i passi $\eta=-f/f'$ e $\lambda=ff''/f'^2$ sono identici (I06). Le iterazioni di §3.3 e quelle di App. G coincidono.
- **Attenzione nella lettura.** Usando i teoremi di App. G (es. Theorem A2, p. 23) bisogna riferirsi a $G$, non alla seconda riga dell'eq. (4).

**Revisione:** DRAFT

### A04 — Lo stesso simbolo con significati diversi
| Simbolo | Significato | Dove |
|---|---|---|
| $F$ | forward | §2.1, p. 2 |
| $F(v)$ | funzione obiettivo | Introduzione, p. 1 (LaTeX righe 147–157) |
| $f(v)$ | funzione obiettivo | eq. (4), p. 2 |
| $f(v)=\phi(d_1)$ | vega di Black | App. F, p. 20 (LaTeX riga 1602) |
| $c(x,v)$ / $b(x,v)$ | prezzo normalizzato | eq. (3) / App. F, p. 20 (LaTeX riga 1599) |

- **Revisione:** DRAFT

### A05 — "Input ammissibile" non definito
- §2.1 parla di "every admissible input" senza definirlo. La definizione operativa ($c\in(0,1)$) va ricavata dalle appendici (I04).
- **Revisione:** DRAFT

### A06 — L'estrazione automatica del PDF altera la tabella dei casi
- Il testo estratto con PDFKit da p. 2 elenca le righe della tabella S04 nell'ordine "put $F>K$, put $F<K$, call $F\le K$, call $F>K$". Spezza anche le eq. (1)–(2) su più righe.
- È un artefatto di estrazione: il LaTeX ha l'ordine call → put.
- **Conseguenza:** per tabelle e formule il testo estratto dal PDF **non** è affidabile. Va guardato il PDF.
- **Revisione:** DRAFT

### A07 — Chiavi di citazione
- Nel sorgente Jäckel è citato con la chiave `jaeckel2017` e Choi–Huh–Su con `choi2023`. Secondo Crossref gli anni sono 2015 e 2024 (già registrato in `VERIFICATION_LOG.md` §9.2).
- Impatto nullo sulle formule.
- **Revisione:** DRAFT

### A08 — "Near ATM" non quantificato
- In §2.1 "near ATM" significa "$|\ln(F/K)|$ piccolo", senza soglia. Le soglie numeriche compaiono più avanti, nelle protezioni (fuori da questa parte della scheda).
- **Revisione:** DRAFT
