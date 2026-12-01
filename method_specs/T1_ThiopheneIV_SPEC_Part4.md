# Scheda metodologica — ThiopheneIV (LF2026) · Parte 4: iterazioni, teoremi di convergenza, protezioni, polish e algoritmo completo

*Versione 0.1 — 2026-11-13. Scheda ricontrollata dalla studentessa sul PDF dopo la stesura; le etichette `DRAFT` delle singole voci sono quelle della versione del 2026-11-13.*

| Campo | Valore |
|---|---|
| Paper | LF2026 v3 — PDF `papers/pdf/LF2026_ThiopheneIV__arXiv2605.22427v3.pdf`; sorgente `papers/source/LF2026_ThiopheneIV__arXiv2605.22427v3/thiophene_iv_mdpi.tex` |
| Paper collegato | CHS2024 arXiv v2 (Parte 3) — qui solo per il seed |
| Ambito | §3.3 (p. 6–7), §3.4 (p. 7), §3.5 e Figura 3 (p. 7); §5.2 polish (p. 10–11); Discussione (p. 12); App. B.1 Bachelier (p. 15–16); App. C Jäckel espanso (p. 17–19); App. D (p. 19); App. F (p. 20–23); App. G (p. 23–25); Data availability (p. 25) |
| Già coperto altrove | App. B.2 "Choi seed repair": Parte 3, S40. Eq. (12)–(13): Parte 2, S29. Eq. (4): Parte 1, S12 |
| Report | `method_specs/T1_ThiopheneIV_SPEC_Part4_verification_report.md` |

**Legenda:** come nelle Parti 1–3. La numerazione continua (S53…, I23…, C19…, A25…). Le App. B e C non hanno equazioni numerate: si citano pagina e righe del LaTeX.

---

## 0. L'algoritmo in breve

[AI, per orientarsi; non è una voce della scheda]

1. Si normalizza il prezzo (Parte 1).
2. Se l'opzione è *quasi esattamente* ATM e il prezzo è minuscolo, si usa un ramo speciale basato sul modello normale (Bachelier). Questo ramo restituisce direttamente il risultato.
3. Altrimenti si calcola il seed L3 (Parte 3), riparandolo se non è valido.
4. Si fanno **3 passi fissi**:
   - di **Euler–Chebyshev** su $\ln c$ se $c\le1/2$;
   - di **Halley** su $\ln(1-c)$ se $c>1/2$.
5. Opzionale (**ThiopheneIV+**), solo se $c\le1/2$: un passo di Newton sul prezzo calcolato con la formula "espansa" di Jäckel.

I teoremi (App. F, G) garantiscono che i passi 4, **in aritmetica esatta e se ripetuti all'infinito**, salgono verso la soluzione senza superarla. Non dicono nulla sui rami speciali, sul floating point né su quanto si è precisi dopo esattamente 3 passi.

---

## A. Le iterazioni (§3.3–3.5) — `SUPPORTED`

### S53 — Spostamento di Newton e parametro di curvatura
- **Contenuto:** dato un seed $v_n$ finito, positivo e **sotto la radice**, si definiscono lo spostamento di Newton $\eta_n$ e il parametro adimensionale di Chebyshev–Halley $\lambda_n$.
- **Fonte:** LF2026 v3, p. 6, §3.3. LaTeX righe 576–581.
- **Ancora:** `Given a finite positive seed`
- **LaTeX:**
```latex
\eta_n=-\frac{g(v_n)}{g'(v_n)},\qquad
  \lambda_n=\frac{g(v_n)g''(v_n)}{[g'(v_n)]^2}.
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S54 — Eq. (15): passo di Euler–Chebyshev (coda bassa)
- **Contenuto:** sul ramo $\ln c$ si usa il metodo di Euler–Chebyshev di ordine tre (fonte citata: Traub 1982, p. 81).
- **Fonte:** LF2026 v3, p. 6, §3.3, **eq. (15)**. LaTeX righe 582–588.
- **Ancora:** `On the lower-tail log-price branch`
- **LaTeX:**
```latex
v_{n+1}=v_n+\eta_n\left(1+\frac{1}{2}\lambda_n\right).
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** Traub 1982 non è stato letto (tabella delle dipendenze, §H).

### S55 — Tre passi fissi; garanzia in aritmetica reale
- **Contenuto:**
  - il percorso di produzione fa **tre passi a precisione piena** su entrambi i rami;
  - l'App. F dimostra che, **in aritmetica reale**, la mappa (15) soddisfa $0<T(v)-v\le v_*-v$ per ogni $v\in(0,v_*)$ quando $x\le0$;
  - quindi la successione che parte dal seed L3 è crescente, limitata dalla radice e convergente.
- **Fonte:** LF2026 v3, p. 7, §3.3. LaTeX righe 589–595.
- **Ancora:** `The production path uses three full-precision refinement steps`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S56 — Eq. (16): passo di Halley (coda alta)
- **Contenuto:** per $c>1/2$ si applica Halley all'obiettivo complementare $\ell_q=\ln(1-c)$, con le derivate dell'eq. (12)–(13) (Parte 2, S29). $\eta_n$ e $\lambda_n$ sono definiti con $\ell_q$, e $\eta_n>0$.
- **Fonte:** LF2026 v3, p. 7, §3.3, **eq. (16)**. LaTeX righe 595–607.
- **Ancora:** `records the corresponding`
- **LaTeX:**
```latex
v_{n+1}=v_n+\frac{\eta_n}{1-\frac{1}{2}\lambda_n},
```
```latex
\eta_n=-(\ell_q(v_n)-\ell_q(v_*))/\ell_q'(v_n)>0
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** $\ell_q(v_*)=\ln(1-c_{\mathrm{target}})$ è noto, anche se $v_*$ non lo è. Sul segno vedi I23 e Parte 1, A03.

### S57 — Mappa dei rami (Figura 3)
- **Contenuto:** l'ordine dei controlli nel solver:
  1. per primo si controlla il caso "tiny near-ATM";
  2. per tutti gli altri input si forma il seed L3, riparato solo se non valido o non finito;
  3. poi 3 passi di Euler–Chebyshev su $\ln c$ se $c\le1/2$, oppure 3 passi di Halley su $\ln(1-c)$ se $c>1/2$;
  4. il polish opzionale si applica **solo** per $c\le1/2$.
- **Fonte:** LF2026 v3, p. 7, §3.5 e didascalia della Figura 3. LaTeX righe 630–646.
- **Ancora:** `The tiny near-ATM guard is tested first`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

---

## B. Teoremi di convergenza (App. F, G) — `SUPPORTED`

### S58 — Theorem A1 (App. F): Euler–Chebyshev monotono dal seed
- **Contenuto:**
  - **Setup:** $g(v)=\ln b(x,v)-\ln c_{\mathrm{target}}$ (eq. (A7)), con $c_{\mathrm{target}}\in(0,1)$; mappa $T$ dell'eq. (A8).
  - **Enunciato:** per ogni $x\le0$, $v\in(0,v_*)$ e $c_{\mathrm{target}}\in(0,1)$ vale l'eq. (A9).
  - **Conseguenza:** le iterate dal seed L3 sono crescenti, limitate da $v_*$ e convergono a $v_*$.
  - L'ipotesi "seed ≤ radice" è **presa da CHS2024** (Parte 3, S41, S47).
- **Fonte:** LF2026 v3, p. 20–21, App. F, **Theorem A1, eq. (A7)–(A9)**. Setup ed eq. (A7) a p. 20; eq. (A8), enunciato ed eq. (A9) a p. 21. LaTeX righe 1593–1627.
- **Ancora:** `This appendix provides a self-contained proof`
- **LaTeX:**
```latex
T(v) = v + \eta(v)\bigl(1 - \tfrac{1}{2}\,q(v)\,\eta(v)\bigr).
```
```latex
0 < T(v) - v \le v_* - v.
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S59 — Lemma A1: log-concavità del prezzo in $v$
- **Contenuto:** $b(x,v)$ è log-concavo in $v$, cioè $g''\le0$ per ogni $x\le0$, $v>0$.
  - La prova usa $a(v)=f'/f$ (A10), $q=a-y$ (A11) e $H=f-ab$ con $H'=\beta b>0$ (A12).
  - Usa anche un limite per $v\downarrow0$ ottenuto con lo "standard Mills expansion", **non dimostrato** nel testo.
- **Fonte:** LF2026 v3, p. 21, App. F, **Lemma A1, eq. (A10)–(A12)**. LaTeX righe 1631–1661.
- **Ancora:** `is log-concave in`
- **LaTeX:**
```latex
a(v) = \frac{k^2}{v^3} - \frac{v}{4}.
```
```latex
q(v) = \frac{g''(v)}{g'(v)} = a(v) - y(v).
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S60 — Lemma A2: disuguaglianza scalare di curvatura, eq. (A13)
- **Contenuto:** $y^2-3ay+2a^2+\beta\ge0$ per ogni $x\le0$, $v>0$. La prova divide in casi: $a\le0$; poi $a>0$ con un confronto integrale e due sottocasi (A14)–(A18).
- **Fonte:** LF2026 v3, p. 21–22, App. F, **Lemma A2, eq. (A13)–(A18)**. LaTeX righe 1667–1716.
- **Ancora:** `For all x≤0, v>0, with y(v)=g′(v)`
- **LaTeX:**
```latex
y^2 - 3ay + 2a^2 + \beta \ge 0.
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S61 — Dimostrazione del Theorem A1
- **Contenuto:**
  - il passo di Chebyshev coincide con lo sviluppo di Taylor al secondo ordine della funzione inversa $\psi=g^{-1}$ (A20);
  - la parte destra di (A9) segue da $\psi'''\ge0$, che equivale a $3q^2-\delta_3\ge0$ (A22). Questa espressione, usando l'eq. (10)–(11) della Parte 2, diventa la quantità di Lemma A2 (A24);
  - la convergenza locale **cubica** "follows from the standard Chebyshev error expansion".
- **Fonte:** LF2026 v3, p. 22–23, App. F, dimostrazione del Theorem A1, eq. (A19)–(A24). LaTeX righe 1718–1778.
- **Ancora:** `Observe that the Chebyshev displacement equals`
- **LaTeX:**
```latex
3q^2-\delta_3 = 3(a-y)^2-(-\beta+a^2-3y(a-y)-y^2)
  = 2q^2 - q' = y^2-3ay+2a^2+\beta.
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** è il punto in cui si usa l'eq. (11) (Parte 2, C12).

### S62 — Remark: ambito del Theorem A1
- **Contenuto:** la prova è "interamente real-analytic":
  - vale per l'obiettivo $\ln c$ per ogni $x\le0$, $v>0$, $c\in(0,1)$, senza escludere i prezzi vicini a 1;
  - il ramo $\ln(1-c)$ è "una scelta di condizionamento separata", non una conseguenza del teorema.
- **Fonte:** LF2026 v3, p. 23, App. F, Remark. LaTeX righe 1780–1793.
- **Ancora:** `The proof is entirely real-analytic`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S63 — Theorem A2 (App. G): Halley monotono sull'obiettivo complementare
- **Contenuto:**
  - con $Q=1-b$ e $G=\ln Q_*-\ln Q$ (obiettivo **crescente**, eq. (A26)), la mappa di Halley (A28) soddisfa (A29) per ogni $x\le0$, $Q_*\in(0,1)$, $v\in(0,v_*)$;
  - le iterate da **qualsiasi** $v_0\in(0,v_*)$ sono crescenti, limitate e convergono a $v_*$;
  - la convergenza locale è cubica.
- **Fonte:** LF2026 v3, p. 23, App. G, **Theorem A2, eq. (A25)–(A29)**. LaTeX righe 1799–1844.
- **Ancora:** `This appendix records the complementary analogue`
- **LaTeX:**
```latex
G(v)=\ln Q_* - \ln Q(x,v).
```
```latex
T_H(v)
  =v-\frac{G(v)/G'(v)}{1-\tfrac12G(v)G''(v)/[G'(v)]^2}
  =v+\frac{\eta(v)}{1-\tfrac12\lambda(v)}
  =v+\frac{\eta(v)}{1+\tfrac12 R(v)\eta(v)}.
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S64 — Dimostrazione del Theorem A2
- **Contenuto:** quattro passi:
  1. $G'=y>0$; esistenza e unicità di $v_*$ (A30)–(A31) (Parte 1, S15).
  2. $G$ è convessa: $R=a+y=H/Q>0$, con $H=f+aQ$ decrescente e tendente a 0 per $v\to\infty$, per uno "Mills expansion" **non dimostrato** (A33)–(A36).
  3. La derivata di Schwarz è negativa: $\mathcal SG\le0$, tramite il limite $y\le W$ (A37)–(A42).
  4. Halley su $G$ equivale a Newton su $\Psi=G/\sqrt{G'}$, che è crescente e concava, quindi non c'è overshoot (A43)–(A48).
- **Fonte:** LF2026 v3, p. 24–25, App. G, dimostrazione del Theorem A2. LaTeX righe 1846–1961.
- **Ancora:** `We next show that the Schwarzian`
- **LaTeX:**
```latex
\mathcal{S}G(v)
  =\frac{G'''(v)}{G'(v)}-\frac{3}{2}\left(\frac{G''(v)}{G'(v)}\right)^2
  =\frac12\left(y(v)^2-a(v)^2\right)-\beta(v)\le0.
```
```latex
\Psi(v)=\frac{G(v)}{\sqrt{G'(v)}}.
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S65 — Discussione: parte dimostrata e parte ingegneristica
- **Contenuto:**
  - la parte con dimostrazione è "deliberately narrow": seed sotto la radice, mappe crescenti senza overshoot, tutto in aritmetica reale;
  - in doppia precisione servono decisioni su: probabilità arrotondate agli estremi, aggiornamenti non finiti, prezzi vicini al limite superiore, prezzi microscopici near-ATM;
  - questi rami "proteggono le precondizioni" del teorema, non lo contraddicono.
- **Fonte:** LF2026 v3, p. 12, §6 (Discussion). LaTeX righe 965–978.
- **Ancora:** `The engineering story is less clean`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** il paper menziona una protezione per gli "aggiornamenti non finiti", che non è descritta nell'App. B (A32).

### S66 — Dopo il polish la proprietà di lower bound non vale più
- **Contenuto:** il piccolo errore medio non nullo di ThiopheneIV+ è un effetto floating point, "not evidence that the polished method remains a lower bound". Dopo il polish il segno dell'errore è dominato da arrotondamenti e da differenze tra gli obiettivi.
- **Fonte:** LF2026 v3, p. 11, §5.2. LaTeX righe 933–937.
- **Ancora:** `is a floating-point effect, not evidence`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** vedi anche Parte 2, S25: il prezzo calcolato in doppia precisione non è monotono.

---

## C. Protezioni: ramo microscopico di Bachelier (App. B.1) — `SUPPORTED`

### S67 — Quando si entra nel ramo di Bachelier
- **Contenuto:** solo se $c\le10^{-6}$, $|x|\le10^{-8}$ e $x\le0$, "with a one-part-in $10^{12}$ tolerance on the price cut-off". In questa zona i due termini normali sono quasi uguali e la vol è dello stesso ordine della log-moneyness.
- **Fonte:** LF2026 v3, p. 15, App. B.1. LaTeX righe 1177–1185.
- **Ancora:** `The microscopic branch is deliberately narrower`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S68 — Variabili ed espansione locale del prezzo di Black
- **Contenuto:**
  - variabili "sqrt-forward": $\beta=ce^{x/2}$, $m=-x$, $a=m/v$;
  - prezzo principale: l'integrale di Bachelier $I_0$;
  - correzione locale di Black: $I_0-I_2/8+I_4/128$;
  - la vega usata nel passo di Newton è l'identità esatta $\partial\beta/\partial v=\phi(a)e^{-v^2/8}$.
- **Fonte:** LF2026 v3, p. 15, App. B.1. LaTeX righe 1187–1212.
- **Ancora:** `The branch first removes the first-order lognormal skew`
- **LaTeX:**
```latex
\beta = c e^{x/2}, \qquad m=-x\ge0, \qquad a=m/v .
```
```latex
I_0(m,v) = v\phi\left(a\right)-m\Phi\left(-a\right),
```
```latex
\beta_{\mathrm{Bl}}(m,v)
  \approx I_0 - \frac{I_2}{8} + \frac{I_4}{128},
```
```latex
I_2=\frac{v^3\phi\left(a\right)-m^2I_0}{3}, \qquad
  I_4=\frac{v^5\phi\left(a\right)-m^2I_2}{5}.
```
```latex
\frac{\partial \beta}{\partial v}
  = \phi\left(a\right)e^{-v^2/8},
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S69 — Le tre uscite del ramo di Bachelier
- **Contenuto:**
  1. **Coda profonda:** se $m>0$ e $\ln(m/\beta)>20$, si risolve per $a=m/v$ l'equazione con il rapporto di Mills scalato. Il risultato è accettato solo se $m/v>4$.
  2. **Altrimenti:** si usa il seed razionale di Bachelier di Le Floc'h (`lefloc2016basispoint`) e si applicano **due** correzioni di Newton sull'espansione $\beta_{\mathrm{Bl}}$.
  3. **Uscita difensiva:** se nessuno dei due percorsi dà un valore finito e positivo, il ramo restituisce il **limite a volatilità zero**. Secondo il paper non dovrebbe accadere per input finiti ammissibili.
- **Fonte:** LF2026 v3, p. 15, App. B.1. LaTeX righe 1214–1232.
- **Ancora:** `There are three exits`
- **LaTeX:**
```latex
\ln\left(\frac{\beta}{m}\right)
  = -\frac{a^2}{2}-\frac{1}{2}\ln\left(2\pi\right)
    + \ln\left(\frac{1}{a}-\sqrt{\frac{\pi}{2}}\,
      \erfcx\left(\frac{a}{\sqrt{2}}\right)\right).
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S70 — Esempi numerici del ramo di Bachelier
- **Contenuto:** due esempi, utilizzabili come test di regressione.
  - **Coda profonda:** $x=-10^{-14}$, $\ln c=-100$. Si ha $\ln m-\ln c=67.76>20$; la soluzione è $\hat v=9.155604419747184\times10^{-16}$, contro il riferimento a 120 cifre $v_{\mathrm{ref}}=9.155604419747139\times10^{-16}$ (differenza relativa circa $5\times10^{-15}$).
  - **Transizione:** $x=-10^{-8}$, $c=10^{-16}$. Si ha $\ln(m/\beta)=18.42<20$, quindi si usa il seed razionale: $v=1.9952018436169516\times10^{-9}$.
  - Il paper osserva che in doppia precisione la differenza di log-prezzi erfcx "collapses" nel primo esempio: per questo serve il ramo speciale.
- **Fonte:** LF2026 v3, p. 15–16, App. B.1. LaTeX righe 1234–1295.
- **Ancora:** `A deep-tail example is obtained`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** la regola dice $\ln(m/\beta)$; il primo esempio calcola $\ln m-\ln c$ (A26). Nel secondo esempio compare il termine "Black H3 path" (A25).

---

## D. Polish opzionale di Jäckel–Newton (§3.4, App. C, §5.2) — `SUPPORTED`

### S71 — Che cosa fa il polish e quando si applica
- **Contenuto:**
  - quando l'obiettivo è riprodurre il prezzo **espanso di Jäckel**, si applica **una** correzione di Newton finale sul residuo nel prezzo $\beta=ce^{x/2}$, **solo** per $c\le1/2$;
  - si usano il prezzo di riferimento dell'App. C e la vega normalizzata analitica;
  - la soglia $c\le1/2$ è "an objective-conditioning cutoff": sopra 1/2 la quantità piccola è $1-c$.
- **Fonte:** LF2026 v3, p. 7, §3.4. LaTeX righe 612–625.
- **Ancora:** `The default ThiopheneIV objective is the selected`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S72 — Prezzo nella scala $\beta$ e sua derivata
- **Contenuto:** $\beta(x,s)=c(x,s)e^{x/2}$, con $h=x/s$ e $t=s/2$. Vale $\partial\beta/\partial s=\nu(x,s)$ esattamente. L'implementazione di Jäckel calcola spesso $\beta/\nu$ e moltiplica per $\nu$ solo alla fine.
- **Fonte:** LF2026 v3, p. 17, App. C. LaTeX righe 1329–1354.
- **Ancora:** `The cancellation-avoiding computation used`
- **LaTeX:**
```latex
\nu(x,s)=\frac{1}{\sqrt{2\pi}}\exp\left[-\frac{1}{2}\left(h^2+t^2\right)\right].
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S73 — Suddivisione in regioni e valutatore $\beta_{\mathrm J}$
- **Contenuto:**
  - costanti di Jäckel: $\eta=-13$ e $\tau=2\epsilon^{1/16}$;
  - Regione I (testata per prima), poi Regione II, altrimenti il ramo "Cody".
- **Fonte:** LF2026 v3, p. 17, App. C. LaTeX righe 1356–1376.
- **Ancora:** `The branch dispatcher is applied`
- **LaTeX:**
```latex
x<\eta s, \qquad
  s\left(\frac{s}{2}-\left(\tau+\frac{1}{2}+\eta\right)\right)+x<0,
```
```latex
s(s-2\tau)-\frac{x}{\eta}<0 .
```
```latex
\beta_{\mathrm{J}}(x,s)=
  \begin{cases}
    \nu(x,s)\,R_{\mathrm{I}}(h,t), & \text{Region~I},\\[2pt]
    \nu(x,s)\,R_{\mathrm{II}}(h,t), & \text{Region~II},\\[2pt]
    \beta_{\mathrm{Cody}}(x,s), & \text{otherwise}.
  \end{cases}
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S74 — Regione I: espansione asintotica (polinomio $\Omega$ NON fornito)
- **Contenuto:** $R_{\mathrm I}$ ha la forma indicata, ma $\Omega(q,e)$ è "Jäckel's Horner-evaluated polynomial in $q$", con coefficienti che dipendono da $e$ e un numero di termini "chosen by the tail bound". **Né coefficienti né numero di termini sono nel paper.**
- **Fonte:** LF2026 v3, p. 17, App. C. LaTeX righe 1377–1387.
- **Ancora:** `Region I is tested first`
- **LaTeX:**
```latex
R_{\mathrm{I}}(h,t)=\frac{t}{(h+t)(h-t)}\,\Omega(q,e),
  \qquad e=\left(\frac{t}{h}\right)^2,
  \qquad q=\left(\frac{h}{(h+t)(h-t)}\right)^2,
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S75 — Regione II: serie di Taylor con coefficienti $b_0$–$b_6$
- **Contenuto:**
  - $R_{\mathrm{II}}$ è lo sviluppo dispari in $t$ di $\beta/\nu$, con $a(h)=1+h\sqrt{\pi/2}\,\mathrm{erfcx}(-h/\sqrt2)$;
  - per $h$ molto negativo $a(h)$ soffre di cancellazione, e "the implementation uses rational approximations to $a(h)$ in that tail". **Queste approssimazioni non sono date.**
- **Fonte:** LF2026 v3, p. 17–18, App. C. LaTeX righe 1387–1419.
- **Ancora:** `the odd Taylor expansion of the same exact beta-normalised Black`
- **LaTeX:**
```latex
R_{\mathrm{II}}(h,t)=t
  \sum_{j=0}^{6} b_j(h)t^{2j}.
```
```latex
a(h)=1+h\sqrt{\frac{\pi}{2}}\,
  \erfcx\left(-\frac{h}{\sqrt{2}}\right).
```
```latex
b_0 &= 2a,\\
b_1 &= \frac{-1+a(3+h^2)}{3},\\
b_2 &= \frac{-7-h^2+a(15+10h^2+h^4)}{60},\\
b_3 &= \frac{-57-18h^2-h^4+a(105+105h^2+21h^4+h^6)}{2520},\\
b_4 &= \frac{1}{181440}\Bigl[-561-285h^2-33h^4-h^6\\
&\quad +a(945+1260h^2+378h^4+36h^6+h^8)\Bigr],\\
b_5 &= \frac{1}{19958400}\Bigl[-6555-4680h^2-840h^4-52h^6-h^8\\
&\quad +a(10395+17325h^2+6930h^4+990h^6+55h^8+h^{10})\Bigr],\\
b_6 &= \frac{1}{3113510400}\Bigl[-89055-82845h^2-20370h^4-1926h^6-75h^8-h^{10}\\
&\quad +a(135135+270270h^2+135135h^4+25740h^6+2145h^8+78h^{10}+h^{12})\Bigr].
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S76 — Ramo "Cody" (fuori dalle Regioni I e II)
- **Contenuto:** lo stesso prezzo esatto, scegliendo tra erfc ed erfcx secondo $q_1$, $q_2$ e la soglia $\rho=0.46875$. Le quattro righe sono algebricamente identiche: cambia solo dove si raccoglie il fattore esponenziale.
- **Fonte:** LF2026 v3, p. 18, App. C. LaTeX righe 1421–1442.
- **Ancora:** `The fallback branch evaluates the same exact price`
- **LaTeX:**
```latex
q_1=-\frac{h+t}{\sqrt{2}}, \qquad
  q_2=-\frac{h-t}{\sqrt{2}}, \qquad \rho=0.46875 .
```
```latex
\begin{cases}
e^{x/2}\erfc(q_1)-e^{-x/2}\erfc(q_2),
  & q_1<\rho,\ q_2<\rho,\\[2pt]
e^{x/2}\erfc(q_1)-e^{-(h^2+t^2)/2}\erfcx(q_2),
  & q_1<\rho\le q_2,\\[2pt]
e^{-(h^2+t^2)/2}\erfcx(q_1)-e^{-x/2}\erfc(q_2),
  & q_2<\rho\le q_1,\\[2pt]
e^{-(h^2+t^2)/2}\left[\erfcx(q_1)-\erfcx(q_2)\right],
  & \rho\le q_1,\ \rho\le q_2 .
\end{cases}
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** l'espressione nel blocco è $2\beta_{\mathrm{Cody}}$.

### S77 — La formula del polish
- **Contenuto:** dato $\beta_*=c_{\mathrm{target}}e^{x/2}$ e la vol corrente $s$, si fa **una** correzione di Newton. Si applica solo sulla metà a prezzo basso; sopra si resta sull'obiettivo $\ln(1-c)$.
- **Fonte:** LF2026 v3, p. 18, App. C. LaTeX righe 1444–1451.
- **Ancora:** `The optional ThiopheneIV+ polish uses this evaluator`
- **LaTeX:**
```latex
s_{\mathrm{new}}=s+\frac{\beta_* - \beta_{\mathrm{J}}(x,s)}{\nu(x,s)}.
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S78 — Le regioni di Jäckel coprono solo prezzi bassi
- **Contenuto:** il prezzo massimo della Regione II è $c_{\mathrm J}=2\Phi(\tau)-1\approx0.1665$; quello della Regione I è $\approx5.14\times10^{-35}$. Quindi le espansioni I/II non si applicano mai per $c\ge1/2$.
- **Fonte:** LF2026 v3, p. 19, App. C. La formula di $\sup_{\mathrm{II}}$ può iniziare a p. 18; la conclusione è a p. 19. LaTeX righe 1453–1474.
- **Ancora:** `explicit Region I/II expansions are strictly lower-price`
- **LaTeX:**
```latex
\sup_{\mathrm{II}} c
  = 2\Phi(\tau)-1
  = \erf\left(\frac{\tau}{\sqrt{2}}\right)
  \approx 0.16650723223355586 .
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S79 — Diagnostica del polish: dipende dalla formula di prezzo bersaglio
- **Contenuto:**
  - la soglia $c\le1/2$ non coincide con le regioni di Jäckel;
  - per $c\le c_{\mathrm J}$ il polish porta l'errore a pochi ulp;
  - nella fascia $c_{\mathrm J}<c\le1/2$ l'effetto contro il riferimento in multiprecisione è **misto** (migliori/peggiori/uguali 2124/676/3803). È più favorevole se il bersaglio è la formula di Jäckel stessa (2188/121/4294);
  - quindi sopra $c_{\mathrm J}$ il polish è "mainly a choice to align with Jäckel's double-precision pricing formula";
  - costa 48–55 ns. Con la formula CDF da manuale "the polish may provide no practical benefit".
- **Fonte:** LF2026 v3, p. 10–11, §5.2, Table 5. LaTeX righe 853–915.
- **Ancora:** `is not the boundary of Jäckel`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S80 — Sensibilità all'implementazione di erfcx (App. D)
- **Contenuto:** il percorso con polish è robusto rispetto alla scelta di erfcx. Senza polish, Apache Commons è nettamente migliore di Cody e di Johnson (Julia) (Table A1).
- **Fonte:** LF2026 v3, p. 19, App. D. LaTeX riga 1514.
- **Ancora:** `The polished ThiopheneIV+ path is robust`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** per i valori di Table A1, in conflitto con Table 4, vedi `VERIFICATION_LOG.md` §9.2.

### S81 — Disponibilità del codice
- **Contenuto:** il paper dichiara che il codice (varianti del solver, harness, dataset) è "available in the accompanying source distribution".
- **Fonte:** LF2026 v3, p. 25, Data Availability. LaTeX righe 1970–1973.
- **Ancora:** `source code used to generate the benchmark`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** l'archivio arXiv v3 contiene **solo** LaTeX e figure (verificato il 2026-11-13: 48 file). Vedi A36.

---

## E. Deduzioni dell'assistente AI (`INFERRED`)

### I23 — Le varie forme delle mappe sono equivalenti
- **Contenuto:**
  - eq. (15) ≡ eq. (A8) (usando $\lambda=-q\eta$);
  - le tre forme di (A28) coincidono;
  - $\eta$ e $\lambda$ non cambiano se si cambia segno all'obiettivo. Quindi l'eq. (16), scritta con $\ell_q$ decrescente, e $T_H$ dell'App. G, scritta con $G=-(\ell_q-\ell_q(v_*))$ crescente, danno **lo stesso passo**.
- **Controllo AI:** 1000 terne casuali $(g,g',g'')$; differenza massima $10^{-44}$ (50 cifre).
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I24 — Che cosa garantiscono i teoremi, e che cosa no
- **Garantito** (aritmetica reale, Black, $x\le0$, $c_{\mathrm{target}}\in(0,1)$):
  - nessun overshoot;
  - iterate crescenti;
  - convergenza **per $n\to\infty$**;
  - convergenza locale cubica.

  Per Euler–Chebyshev serve un seed ≤ radice (CHS2024). Per Halley basta **qualsiasi** $v_0\in(0,v_*)$ (S63).
- **Non garantito:**
  1. l'errore dopo **3** passi: nessun limite dimostrato, solo risultati empirici (Table 4, Figura 5);
  2. il comportamento in doppia precisione: prezzo non monotono (Parte 2, S25), $\Phi^{-1}$ approssimata e clamp (Parte 3, I21);
  3. il ramo di Bachelier, la riparazione del seed e l'uscita a volatilità zero;
  4. il polish, dopo il quale non vale più nemmeno la proprietà di lower bound (S66);
  5. l'accuratezza di erfcx (S80).
- **Caso limite:** all'ATM il seed è esatto ($v_0=v_*$). Allora $\eta=0$ e la mappa resta ferma: è coerente con il teorema, che però è enunciato per $v\in(0,v_*)$ aperto.
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I25 — Controllo numerico dei lemmi (non è una prova)
- **Contenuto:** su 60 punti ($k\in\{0,10^{-4},10^{-2},0.1,1,5\}$, $v\in[0.01,10]$), a 50 cifre, **0 violazioni** di:
  - $q\le0$ (Lemma A1);
  - (A13) (Lemma A2);
  - $R=a+y>0$ (A36);
  - $\mathcal SG\le0$ (A42).
- **Limite:** i passaggi asintotici delle prove (limite per $v\downarrow0$ in Lemma A1 e per $v\to\infty$ in App. G) **non** sono controllati da questo test, né a mano.
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I26 — Le due formule della vega nel ramo $\beta$ sono la stessa
- **Contenuto:** con $h=x/v=-a$ e $t=v/2$: $\nu=\tfrac{1}{\sqrt{2\pi}}e^{-(h^2+t^2)/2}=\phi(a)e^{-v^2/8}$. Quindi l'App. B.1 (S68) e l'App. C (S72) usano la stessa vega. Inoltre $\partial\beta/\partial s=\nu$.
- **Controllo AI:** 200 punti, errore relativo massimo $2\times10^{-47}$.
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I27 — Costanti delle regioni di Jäckel
- **Contenuto:** ricalcolate a 50 cifre:
  - $c_{\mathrm J}=\mathrm{erf}(\sqrt2\,\epsilon^{1/16})=2\Phi(\tau)-1=0.166507232233555\mathbf{85}$; il paper riporta $…\mathbf{86}$, probabilmente il valore arrotondato in doppia precisione;
  - $\sup_{\mathrm I}c=\Phi(-13+1/2+\tau)=5.1395297547074\times10^{-35}$, che coincide con il paper.
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I28 — I coefficienti $b_0$–$b_6$ sono trascritti in modo coerente
- **Contenuto:** usando $a(h)$ letterale in multiprecisione (80 cifre), la serie $t\sum b_jt^{2j}$ riproduce $\beta/\nu$ esatto con errore relativo:
  - da $8\times10^{-26}$ a $3\times10^{-32}$ per $t=0.05$;
  - da $10^{-35}$ a $4\times10^{-42}$ per $t=0.01$;
  - con $h\in\{-0.5,-3,-8\}$.

  È coerente con un troncamento all'ordine $t^{13}$, quindi i coefficienti sono stati copiati senza errori evidenti.
- **Limite:** non dice nulla sul calcolo di $a(h)$ in doppia precisione (A31).
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I29 — Le quattro righe del ramo Cody sono identiche al prezzo esatto
- **Controllo AI:** 200 punti; errore relativo massimo $4\times10^{-44}$.
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I30 — Accuratezza dell'espansione di Bachelier nella zona microscopica
- **Contenuto:** per $(m,v)\in\{(10^{-9},10^{-9}),(10^{-8},2\times10^{-9}),(10^{-10},10^{-8})\}$:
  - $I_0-I_2/8+I_4/128$ coincide con $\beta$ esatto entro $2\times10^{-50}$ in relativo;
  - il solo $I_0$ sbaglia di circa $10^{-19}$–$10^{-18}$.
- **Limite:** non dimostra l'accuratezza su tutta la zona di S67.
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I31 — Il ramo di Bachelier restituisce direttamente il risultato
- **Contenuto:** la didascalia della Figura 3 (S57) dice che il controllo near-ATM viene per primo e che "for all remaining inputs" si forma il seed L3. Ne deduciamo che, se si entra nel ramo di Bachelier, non si fanno i passi di Chebyshev/Halley né il polish.
- **Nota:** il paper non lo scrive esplicitamente (A32).
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I32 — Che cosa si può riprodurre dalle fonti disponibili
| Componente | Riproducibile dal testo? | Che cosa manca |
|---|---|---|
| Normalizzazione, eq. (1)–(4) | Sì | — |
| erfcx/log, derivate (Parte 2) | Sì, come formule | Una erfcx Python validata (C26) |
| Seed L3 | Quasi | $\Phi^{-1}$ e valori del clamp (Parte 3, A17) |
| Riparazione del seed | Sì | — |
| Passi (15)–(16), 3 iterazioni | Sì | — |
| Ramo di Bachelier: coda profonda | Parzialmente | Metodo per risolvere l'equazione in $a$ (A28) |
| Ramo di Bachelier: transizione | **No** | Seed razionale di LF_BPVol, non disponibile (A30) |
| Uscita a volatilità zero | Sì (letteralmente) | Come segnalarla (C24) |
| Polish: ramo Cody | Sì | — |
| Polish: Regione II | Parzialmente | Approssimazioni razionali di $a(h)$ (A31) |
| Polish: Regione I | **No** | Polinomio $\Omega$ di Jäckel (A31) |
| Altre protezioni citate nella Discussione | **No** | Non descritte (A32) |
- **Tipo:** INFERRED · **Revisione:** DRAFT

---

## F. Specifica completa dell'algoritmo (pseudocodice collegato alle fonti)

*[Ricostruzione AI, `DRAFT`. Ogni riga rimanda alle voci della scheda. Le righe marcate **⚠** non sono riproducibili fedelmente dal solo testo; quelle marcate **◆** sono scelte nostre.]*

```text
INPUT: prezzo P di mercato (call o put), forward F, strike K, scadenza T, discount factor D
OUTPUT: σ, oppure un codice "non invertibile"

0. Prezzo non scontato e normalizzazione                       [Parte 1: S01, S04–S06; C01–C03]
   p ← P / D                                                     ◆ (C01)
   F* ← min(F,K);  K* ← max(F,K);  C_OTM ← tabella S04 (put ATM: C08)
   x ← ln(F*/K*) ≤ 0;  c ← C_OTM / F*
   se c ≤ 0 o c ≥ 1:  restituisci NON_INVERTIBILE               ◆ (Parte 1, I04, C04)
   se T ≤ 0:          restituisci NON_INVERTIBILE               ◆ (Parte 1, I04)

1. Ramo microscopico di Bachelier                              [S67–S70; I31]
   se c ≤ 1e-6 (tolleranza 1e-12: ⚠ A27) e |x| ≤ 1e-8 e x ≤ 0:
       β ← c·e^{x/2};  m ← −x
       1a. se m > 0 e ln(m/β) > 20  (⚠ A26: β o c?):
             risolvi in a l'equazione di coda (S69)          ⚠ metodo non specificato (A28, C22)
             v ← m / a;  se m/v > 4 e v finito > 0: restituisci σ = v/√T
       1b. v ← seed razionale di Bachelier (LF_BPVol)         ⚠ NON DISPONIBILE (A30, C23)
           ripeti 2 volte:  v ← v + (β − β_Bl(m,v)) / (φ(m/v)·e^{−v²/8})   [S68]
           se v finito > 0: restituisci σ = v/√T
       1c. restituisci il "limite a volatilità zero"            ◆ come segnalarlo (A29, C24)

2. Seed                                                        [Parte 3: S32–S40]
   se x = 0:  v ← (A5), oppure (A6) se c < 1e-4
   altrimenti: p3 ← (A2) (◆ C14, C15); clamp p3 (⚠ A17, C17); z3 ← Φ⁻¹(p3) (◆ C13)
               v ← (A4), forma diretta se z3 ≥ 0, razionalizzata se z3 < 0
   se v non finito o v ≤ 0: v ← riparazione App. B.2 (Parte 3, S40)

3. Tre passi fissi                                             [S53–S56; Parte 2: S16–S18, S27, S29]
   se c ≤ 1/2:   ripeti 3 volte:
       (ln c(v), N+, N−) ← eq. (5)–(6)
       g ← ln c(v) − ln c;  g' ← eq. (9);  q ← eq. (10)
       η ← −g/g';  v ← v + η·(1 − q·η/2)                     eq. (15) ≡ (A8)
   altrimenti:   ripeti 3 volte:
       (ln(1−c(v)), M+, M−) ← eq. (7)–(8);  S ← M+ + M−
       ℓ ← ln(1−c(v)) − ln(1−c);  ℓ' ← eq. (12);  r ← eq. (13)
       η ← −ℓ/ℓ';  λ ← −r·η;  v ← v + η / (1 − λ/2)          eq. (16)
   ⚠ protezioni per aggiornamenti non finiti: citate (S65) ma non descritte (A32, C20)

4. Polish opzionale (solo ThiopheneIV+ e c ≤ 1/2)               [S71–S79]
   β* ← c·e^{x/2};  h ← x/v;  t ← v/2;  ν ← (S72)
   se Regione I:   β_J ← ν·R_I(h,t)        ⚠ Ω NON DISPONIBILE (A31)
   se Regione II:  β_J ← ν·R_II(h,t)       ⚠ a(h) per h molto negativo (A31)
   altrimenti:     β_J ← β_Cody (S76)
   v ← v + (β* − β_J)/ν                                          (S77)

5. Restituisci σ = v / √T                                       [Parte 1: S06]
```

---

## G. Scelte di implementazione e lacune

*Tutte le righe di questa tabella sono in stato **`DRAFT`**. Sono proposte, non decisioni.*

| ID | Punto | Cosa dice il paper | Da decidere |
|---|---|---|---|
| C19 | Criterio di arresto | 3 passi fissi, senza tolleranza (S55) | Tenere 3 passi fissi (fedeltà al paper) o aggiungere un controllo, che cambierebbe il metodo? |
| C20 | Aggiornamento non finito o fuori dai limiti durante i passi | Citato nella Discussione (S65), non descritto | Regola esplicita, ad esempio tenere l'ultima iterata valida e segnalarlo |
| C21 | "One-part-in $10^{12}$ tolerance" sulla soglia $c\le10^{-6}$ | Non definita con precisione (A27) | Ad esempio $c\le10^{-6}(1+10^{-12})$; da confermare |
| C22 | Come risolvere l'equazione di coda per $a$ | Non specificato (A28) | Ad esempio Newton in $a$ partendo da un'asintotica; da documentare come scelta nostra |
| C23 | Seed razionale di Bachelier | Rimanda a LF_BPVol (SSRN 2420757) | **Recuperare il paper.** In alternativa una sostituzione, dichiarata come deviazione |
| C24 | Uscita "limite a volatilità zero" | Restituisce $v=0$ (S69) | Restituire un codice d'errore invece di $\sigma=0$? |
| C25 | Usare il polish? | Ha senso solo se il prezzo bersaglio è quello di Jäckel (S79) | **Domanda al professore** (Q20). Se sì, servono $\Omega$ e $a(h)$ di Jäckel (codice o paper) |
| C26 | erfcx in Python | Il risultato senza polish dipende molto dall'implementazione (S80) | Test di `scipy.special.erfcx` contro `mpmath` (Parte 2, C09) |
| C27 | $\Phi^{-1}$ | Non specificata | Parte 3, C13 |
| C28 | Validazione degli input e passaggio da $v$ a $\sigma$ | Fuori dal paper | Parte 1, C01–C04 |

---

## H. Dipendenze da altre fonti

| Fonte | Che cosa fornisce | Stato |
|---|---|---|
| CHS2024 (arXiv v2) | Seed L3 e proprietà di lower bound | Letto dall'AI; dimostrazione non verificata (Parte 3) |
| Baricz 2008; Sampford 1953 | Lemmi usati da CHS2024 | **Non letti** (Parte 3, A20) |
| Traub 1982, p. 81 | Metodo di Euler–Chebyshev e sviluppo dell'errore (convergenza cubica) | **Non letto** |
| Le Floc'h, "Fast and accurate analytic basis point volatility" (SSRN 2420757, `lefloc2016basispoint`) | Seed razionale di Bachelier (S69) | **Non letto, non disponibile nel progetto.** Senza questo il ramo di transizione non è riproducibile |
| Jäckel 2015, *Let's Be Rational* (Wilmott) | $\Omega$ della Regione I, approssimazioni di $a(h)$, scelta dei termini | **Non letto** (a pagamento). Senza questo il polish non è riproducibile in Regione I |
| Cody (Netlib erfc/erfcx); Apache Commons Numbers | Implementazioni di erfc/erfcx usate nei test | Software, non verificato |
| Le Floc'h 2024, post di blog sulla monotonia | Distinzione monotonia reale / floating point | Non letto; fonte senza revisione (Parte 2, S25) |
| Codice dell'autore ("accompanying source distribution") | Implementazione di riferimento | **Non disponibile** (A36) |

---

## I. Ambiguità e lacune (`AMBIGUITY`)

### A25 — Termine "H3" non definito
- Compare in §6, p. 12 ("purely empirical H3 chain", LaTeX riga 969) e in App. B.1, p. 16 ("Black H3 path", riga 1266). Non è mai definito in v3.
- **Revisione:** DRAFT

### A26 — Il test di coda profonda usa $\beta$ o $c$?
- La regola (p. 15, righe 1214–1215) è $\ln(m/\beta)>20$. L'esempio (p. 15–16, righe 1248–1250) calcola $\ln m-\ln c=67.76$.
- La differenza è $x/2$, trascurabile per $|x|\le10^{-8}$, ma il testo non è coerente.
- **Revisione:** DRAFT

### A27 — Tolleranza sulla soglia $c\le10^{-6}$
- "With a one-part-in $10^{12}$ tolerance on the price cut-off" (p. 15, righe 1179–1180): non è chiaro se sia relativa o assoluta, né in quale direzione (C21).
- **Revisione:** DRAFT

### A28 — Equazione di coda: metodo di soluzione e soglia $m/v>4$
- Il paper non dice come si risolve l'equazione in $a$ (S69).
- Non quantifica perché, con $m/v>4$, la correzione di Black omessa sia "numerically negligible".
- **Revisione:** DRAFT

### A29 — L'uscita difensiva restituisce volatilità zero
- Il risultato $v=0$ non è una vol implicita valida (Parte 1, I04). Il paper non dice come il chiamante debba interpretarlo (C24).
- **Revisione:** DRAFT

### A30 — Seed razionale di Bachelier non disponibile
- Il ramo di transizione (S69, uscita 2) dipende da `lefloc2016basispoint`, non letto e non nel progetto.
- **Aggiornamento 2026-11-21.** La fonte è ora in `papers/pdf/LF2016_BPVol__SSRN2420757v3.1.pdf`. LFK-4 (eq. 28 del testo; β_e = 300·ln 10) dà v = 1.9952018436169517e−9 nell'esempio di App. B (atteso 1.9952018436169516e−9). Il listato Matlab del paper usa coefficienti e limiti diversi e non lo riproduce. Ambiguità **ridotta**: resta aperta la forma delle due correzioni di Newton.
- **Implementazione 2026-11-21.** `t1_core/bachelier_micro.py`. La forma delle correzioni è una scelta nostra (v ← v − (β_Bl − β)/vega), registrata come DV9. Esito: RC04 e RC05 entro 1 ulp, e una griglia di 96 punti entro 2 eps dalla radice esatta.
- Anche la forma esatta delle "due correzioni di Newton" è ricostruita (pseudocodice, passo 1b) usando la vega di S68. Il paper non la scrive.
- **Revisione:** DRAFT

### A31 — Il polish non è riproducibile per intero dal testo
- **Regione I:** il polinomio $\Omega(q,e)$ e il numero di termini mancano (S74).
- **Regione II:** le approssimazioni razionali di $a(h)$ per $h$ molto negativo mancano (S75). La formula letterale è soggetta a cancellazione.
- Il ramo Cody è completo (S76).
- La Regione I riguarda solo $c<5.1\times10^{-35}$ (S78): per prezzi di mercato realistici è probabilmente irrilevante [AI].
- **Aggiornamento 2026-11-21.** Nemmeno Jäckel (2015) dà questi dettagli. Nella Sez. 6 (pp. 45–47) descrive i quattro regimi (serie asintotica di ordine 17, Taylor di ordine 12 di $Y(h+t)-Y(h-t)$, forma erfc, forma erfcx), ma rimanda al codice di riferimento [Jäc13] per le espansioni. L'ambiguità resta aperta: il valutatore è riproducibile solo dal codice. Il nostro `t1_lbr` usa il port Python di quel codice.
- **Aggiornamento 2026-11-22.** Il codice di riferimento di Jäckel, revisione 1520 (2024), è disponibile (`papers/code/`) e contiene Ω, le approssimazioni della Regione II e le regioni con η = −13 citate da LF2026. Da questa data `t1_lbr` usa quel codice compilato (ENG-22). Il polish è quindi riproducibile, ma dal codice, non dal testo di LF2026.
- **Revisione:** DRAFT

### A32 — Protezioni citate ma non descritte
- La Discussione (p. 12) parla di decisioni per "a candidate update is non-finite" e per prezzi "so close to the no-arbitrage upper bound". L'App. B descrive solo il ramo di Bachelier e la riparazione del seed.
- Non è chiaro se nel codice esistano altre protezioni.
- Non è nemmeno scritto esplicitamente che il ramo di Bachelier restituisca il risultato finale (I31).
- **Revisione:** DRAFT

### A33 — Passaggi delle dimostrazioni non verificati
- I due limiti asintotici ottenuti con "Mills expansion": $v\downarrow0$ in Lemma A1 (p. 21, righe 1654–1657) e $v\to\infty$ in App. G (p. 24, righe 1879–1883).
- La positività della parentesi in (A39) (p. 24, righe 1902–1910).
- La convergenza cubica "standard" (rimanda a Traub, non letto).
- Nessuno di questi passaggi è stato controllato da una persona. Il controllo numerico di I25 non li copre.
- **Revisione:** DRAFT

### A34 — Il teorema riguarda infinite iterazioni, il codice ne fa 3
- I teoremi danno convergenza per $n\to\infty$ e ordine locale cubico. Non danno un limite all'errore dopo 3 passi.
- Che 3 passi bastino è mostrato **solo empiricamente** (Table 4, p. 9; Figura 5, p. 11).
- **Revisione:** DRAFT

### A35 — Simboli riusati in App. B, C, F, G
| Simbolo | Significati |
|---|---|
| $\beta$ | prezzo sqrt-forward (eq. (2), App. B, C); $\beta(v)=-a'(v)$ (App. F, G) |
| $a$ | $a(v)=f'/f$ (App. F, G); $a=m/v$ (App. B); $a(h)$ (App. C) |
| $f$ | vega $\phi(d_1)$ (App. F, G); obiettivo (eq. (4)) |
| $H$ | $f-ab$ (App. F); $f+aQ$ (App. G) |
| $T$ | mappa $T(v)$ contro scadenza $T$ |
| $\eta$ | spostamento di Newton contro costante di Jäckel $\eta=-13$ |
| $s$ | total vol (App. C); $s=-u$ (dimostrazione in App. F); $s=-a$ (App. G) |
| $R$ | $G''/G'$ (App. G) contro rapporto di Mills (CHS2024) |
| $q$ | $g''/g'$ (App. F) contro variabile del polinomio $\Omega(q,e)$ (App. C) |
- **Revisione:** DRAFT

### A36 — Il codice dell'autore non è disponibile
- La Data Availability (p. 25) cita una "accompanying source distribution" che non è nell'archivio arXiv. Le scelte non specificate (A26–A32) non si possono controllare sul codice (Q22).
- **Revisione:** DRAFT

### A37 — Il polish sopra $c_{\mathrm J}$ è una scelta di bersaglio, non di accuratezza
- Secondo il paper stesso (S79), nella fascia $c_{\mathrm J}<c\le1/2$ il polish ha effetto misto contro il riferimento in multiprecisione. Serve solo se il sistema usa la formula di Jäckel come prezzo di riferimento.
- La scelta della soglia ($c_{\mathrm J}$ o $1/2$) dipende dalla decisione Q20.
- **Revisione:** DRAFT
