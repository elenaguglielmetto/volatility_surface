# Scheda metodologica — ThiopheneIV (LF2026) · Parte 3: il seed L3 di Choi–Huh–Su

*Versione 0.1 — 2026-11-13. Scheda ricontrollata dalla studentessa sul PDF dopo la stesura; le etichette `DRAFT` delle singole voci sono quelle della versione del 2026-11-13.*

| Campo | Valore |
|---|---|
| Paper principale | F. Le Floc'h, *Faster Monotone Implied Volatility Solver*, arXiv:2605.22427 **v3** — PDF `papers/pdf/LF2026_ThiopheneIV__arXiv2605.22427v3.pdf`, sorgente `papers/source/LF2026_ThiopheneIV__arXiv2605.22427v3/thiophene_iv_mdpi.tex` |
| Paper collegato | J. Choi, J. Huh, N. Su, *Tighter 'uniform bounds for Black–Scholes implied volatility' and the applications to root-finding*, **arXiv:2302.08758 v2** (2024-10-01). |
| — versione su rivista | *Operations Research Letters* 57, 107189 (2024), DOI 10.1016/j.orl.2024.107189: **non consultata** |
| — file locali | PDF `papers/pdf/CHS2024_TighterIVBounds__arXiv2302.08758v2.pdf`; sorgente `papers/source/CHS2024_TighterIVBounds__arXiv2302.08758v2/BSIV-Bounds.tex` |
| Accesso a CHS2024 | **Ottenuto legittimamente**: preprint arXiv in accesso aperto (licenza arXiv "non-exclusive distribution 1.0"). Il record arXiv collega questa versione al DOI ORL. Letto per intero dall'assistente AI; **non** ancora dalla studentessa. |
| Ambito | LF2026: §3.2 (p. 6), App. E (p. 20), App. B.2 "Choi seed repair" (p. 16), frase di App. F sul lower bound (p. 21), Abstract (p. 1). CHS2024: §2.1, Prop. 1, Lemma 1, Cor. 5.2, Remark 5.2 e 5.4 (p. 2–7); Prop. 6 e §3.3 solo per il collegamento con LF2026 (p. 9–10). |
| Escluso | Iterazioni e protezioni di ThiopheneIV (Parte 4); gli altri limiti di CHS2024 ($U_2$, $U_3$, $U_{23}$, $L_{U23}$). |
| Report | `method_specs/T1_ThiopheneIV_SPEC_Part3_verification_report.md` |

**Legenda.** È la stessa delle Parti 1–2. In più, nel campo *Fonte* la prima parola indica il paper (`LF2026` o `CHS2024`): lo script di controllo usa il PDF e il sorgente corrispondenti.

**Pagine** = pagine del PDF locale. Per CHS2024 la numerazione di teoremi ed equazioni è quella del **PDF arXiv v2** (es. "Corollary 5.2"). Le etichette interne del sorgente (es. `c:l3`) non compaiono nel PDF.

---

## Il seed in breve

[AI, per orientarsi; non è una voce della scheda]
- ThiopheneIV deve trovare $v$ tale che $c(x,v)$ sia uguale al prezzo osservato. Parte da un valore iniziale $v_0$, il **seed**, e lo migliora con 3 passi (Parte 4).
- Il seed L3 ha una proprietà strutturale: in aritmetica esatta sta **sotto** la soluzione. Partire da sotto è ciò che permette di dimostrare che i passi successivi salgono verso la soluzione senza superarla.
- La formula si calcola in due tempi:
  1. dal prezzo $c$ si calcola una "probabilità" $p_3$, che è un limite inferiore del delta;
  2. si risolve $d_1(v)=\Phi^{-1}(p_3)$, cioè un'equazione di secondo grado in $v$.

---

## Mappa delle dipendenze: chi dimostra che cosa

| Risultato | Dove è affermato | Dove è dimostrato | Stato della dimostrazione |
|---|---|---|---|
| Formula del seed (eq. (14), (A1)–(A6)) | LF2026 p. 6 e p. 20 | La formula di $L_3$ è CHS2024, Cor. 5.2, p. 7. Trascrizione nelle variabili di LF2026: App. E | Trascrizione confrontata (I15) |
| Il seed è un **lower bound** di $v_*$ | LF2026 §3.2 p. 6; App. F p. 21; Abstract p. 1 (A15) | **CHS2024, Cor. 5.2, p. 7** (non in LF2026) | Dimostrazione letta dall'AI (I16); **non verificata** da una persona |
| ↳ $C_\mathcal{D}$ crescente in $\sigma$, decrescente in $k$ | — | CHS2024, Lemma 1, p. 6 | Dipende da due risultati **esterni non letti** (A20) |
| ↳ upper bound $U_1$ | — | CHS2024, Prop. 1, p. 3, con dimostrazione nel testo (originale: Tehranchi 2016, Prop. 4.3) | Dimostrazione presente in CHS2024 |
| Esattezza all'ATM ($k=0$) | LF2026 App. E p. 20 (usa $p_3=(1+c)/2$) | CHS2024, Remark 5.2, p. 7 | Controllo AI (I19) |
| Serie ATM (A6) | LF2026 p. 20 | **Nessuna dimostrazione** in LF2026 né in CHS2024 | Controllo AI (I19) |
| Riparazione del seed (App. B.2) | LF2026 p. 16 | Nessuna: "outside the real-arithmetic convergence proof" | Euristica dichiarata |
| Newton sul log-prezzo converge partendo da un lower bound | LF2026 §1 p. 1 | CHS2024, Prop. 6, p. 9 | Fuori ambito; serve alla Parte 4 |

---

## A. Affermazioni di LF2026 (`SUPPORTED`)

### S31 — Ruolo del seed in ThiopheneIV
- **Contenuto:** il seed L3 **non** è scelto perché sia l'approssimazione più accurata. Il suo vantaggio è "strutturale": Choi et al. dimostrano che è un **lower bound** della vol implicita. ThiopheneIV lo usa come punto di partenza di un raffinamento monotono, non come semplice tentativo empirico.
- **Fonte:** LF2026 v3, p. 6, §3.2. LaTeX righe 564–568.
- **Ancora:** `The seed is not selected because it is the most accurate`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S32 — Equazione (14): la mappa prezzo → probabilità
- **Contenuto:** con $k=-x\ge0$ ed $E=e^k$, il prezzo normalizzato $c$ viene trasformato in $p_3$ e poi in $z_3=\Phi^{-1}(p_3)$. Si risolve $z_3=d_1(v)=-k/v+v/2$ rispetto a $v>0$. Quando $z_3<0$ si usa la forma razionalizzata, per evitare la cancellazione.
- **Fonte:** LF2026 v3, p. 6, §3.2, **eq. (14)**. LaTeX righe 552–562.
- **Ancora:** `The Choi–Huh–Su L3 seed maps the`
- **LaTeX:**
```latex
p_3=\frac{c(c+E)}{2c+E-1},\qquad z_3=\Phi^{-1}\left(p_3\right),
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S33 — Come si calcola $\Phi^{-1}$
- **Contenuto:** la funzione normale inversa $\Phi^{-1}$ si calcola con un'"approssimazione razionale a tratti", **non specificata**. Secondo il paper, i passi cubici successivi e il polish opzionale assorbono le differenze nell'ultima cifra dovute a questa approssimazione.
- **Fonte:** LF2026 v3, p. 6, §3.2. LaTeX righe 568–571.
- **Ancora:** `The inverse normal CDF is evaluated by a`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** quale approssimazione, e con quale accuratezza, non è detto (A17).

### S34 — Variabili del seed, eq. (A1)
- **Fonte:** LF2026 v3, p. 20, App. E, **eq. (A1)**. LaTeX righe 1520–1527.
- **Ancora:** `This appendix records the formula`
- **LaTeX:**
```latex
k=-x\ge0, \qquad E=e^k=\frac{1}{e^x}=\frac{K_*}{F_*}.
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S35 — Probabilità $p_3$, eq. (A2), valida per $k>0$
- **Contenuto:** stessa formula dell'eq. (14). Il paper la introduce esplicitamente "For $k>0$". Il caso $k=0$ è trattato con (A5)–(A6).
- **Fonte:** LF2026 v3, p. 20, App. E, **eq. (A2)**. LaTeX righe 1529–1533.
- **Ancora:** `the L3 seed first maps the observed price to`
- **LaTeX:**
```latex
p_3 = \frac{c(c+E)}{2c+E-1}, \qquad z_3=\Phi^{-1}\left(p_3\right).
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S36 — Denominatore e clamp in doppia precisione
- **Contenuto:** il denominatore $2c+E-1$ è positivo sull'intervallo dei prezzi OTM ammissibili. Nel codice, però, il paper dice che:
  - si **rifiutano** denominatori non positivi o non finiti;
  - si **"clampa"** $p_3$ all'intervallo aperto rappresentabile in doppia precisione, prima di calcolare $\Phi^{-1}$.
- **Fonte:** LF2026 v3, p. 20, App. E. LaTeX righe 1534–1537.
- **Ancora:** `The denominator is positive on the admissible`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** i dettagli del clamp (quali valori) non sono dati (A17).

### S37 — Risoluzione in $v$, eq. (A3)–(A4)
- **Contenuto:** il passo finale è "puramente algebrico". $d_1(v)=z_3$ equivale a $v^2/2-z_3v-k=0$. La soluzione positiva si scrive in due forme equivalenti; la seconda, razionalizzata, evita la cancellazione quando $z_3<0$.
- **Fonte:** LF2026 v3, p. 20, App. E, **eq. (A3)–(A4)**. LaTeX righe 1539–1559.
- **Ancora:** `The final step is purely algebraic`
- **LaTeX:**
```latex
d_1(v)=\frac{x}{v}+\frac{v}{2}=-\frac{k}{v}+\frac{v}{2},
```
```latex
v_{\mathrm{L3}} =
  \begin{cases}
    z_3+\sqrt{z_3^2+2k}, & z_3\ge0,\\[3pt]
    \dfrac{2k}{\sqrt{z_3^2+2k}-z_3}, & z_3<0,
  \end{cases}
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S38 — Limite ATM ($k=0$), eq. (A5)–(A6)
- **Contenuto:**
  - per $k=0$ l'eq. (A2) dà $p_3=(1+c)/2$ e il prezzo di Black è $c=2\Phi(v/2)-1$, quindi si usa la formula (A5);
  - per $c<10^{-4}$ si usa la serie (A6), "per non spendere una valutazione di $\Phi^{-1}$ su un caso quasi lineare".
- **Fonte:** LF2026 v3, p. 20, App. E, **eq. (A5)–(A6)**. LaTeX righe 1561–1576.
- **Ancora:** `At the ATM limit`
- **LaTeX:**
```latex
v_{\mathrm{ATM}}=2\Phi^{-1}\left(\frac{1+c}{2}\right),
```
```latex
v_{\mathrm{ATM}} \approx \sqrt{2\pi}\,c
  \left(1+\frac{\pi c^2}{12}\right), \qquad c<10^{-4},
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** la serie (A6) **non è derivata** nel paper (A24). Il suo controllo è in I19.

### S39 — Fallback e coda alta
- **Contenuto:**
  - se un passo produce un seed non finito o non positivo, ThiopheneIV ricorre alla "same asymptotic safeguard used by the standalone reference implementation";
  - per $c>1/2$ lo **stesso** seed viene raffinato con l'obiettivo complementare $\ln(1-c)$.
- **Fonte:** LF2026 v3, p. 20, App. E. LaTeX righe 1577–1581.
- **Ancora:** `falls back to the same asymptotic safeguard`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** l'"implementazione di riferimento" non è disponibile (A18). La procedura di riparazione descritta nel paper è in S40.

### S40 — Riparazione del seed (App. B.2)
- **Contenuto:**
  - **Quando si usa:** solo se il seed L3 è non finito o non positivo dopo il calcolo in floating point. **Non viene mai raggiunta** nei benchmark del paper.
  - **Esempio avverso:** $x\simeq-720$, $c=\mathrm{nextUp}(0)$.
  - **Gerarchia dei tentativi:**
    1. se $c<10^{-4}$ e $|x|<0.01$: $v_0=\sqrt{x^2+2\pi c^2}$;
    2. altrimenti il seed asintotico OTM con $D$, accettato solo se finito e positivo;
    3. altrimenti $v_0=\sqrt{2|x|}$, con minimo $10^{-10}$.
  - Questi rami sono **fuori dalla dimostrazione** di convergenza in aritmetica reale.
- **Fonte:** LF2026 v3, p. 16, App. B.2 ("Choi seed repair"). LaTeX righe 1297–1323.
- **Ancora:** `The seed-repair fallback`
- **LaTeX:**
```latex
v_0=\sqrt{x^2+2\pi c^2},
```
```latex
D=\sqrt{\max\{-2\ln(c)-\ln(2\pi),0\}},\qquad
  v_0=\frac{-2x}{D+\sqrt{D^2-2x}},
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** questi seed di riparazione **non** sono garantiti come lower bound (I21).

### S41 — La proprietà di lower bound è attribuita a CHS2024
- **Contenuto:** "Choi et al. prove the lower-bound property: $0<v_0\le v_*$ for all admissible $(x,c)$". Il teorema di convergenza di App. F la usa come ipotesi.
- **Fonte:** LF2026 v3, p. 21, App. F. LaTeX righe 1615–1617.
- **Ancora:** `prove the lower-bound property`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S42 — Abstract: "We prove … the seed lies below the root"
- **Contenuto:** l'abstract dice: "We prove that, in exact arithmetic, the seed lies below the root and both maps increase monotonically without overshooting."
- **Fonte:** LF2026 v3, p. 1, Abstract. LaTeX righe 101–103.
- **Ancora:** `the seed lies below the root`
- **Tipo:** SUPPORTED (come testo del paper) · **Revisione:** DRAFT
- **Nota:** è in conflitto con S41. LF2026 non contiene questa dimostrazione (A15).

---

## B. Affermazioni di CHS2024, dal testo originale (arXiv v2) (`SUPPORTED`)

### S43 — Prezzo standardizzato e biiezione prezzo ↔ vol
- **Contenuto:**
  - CHS standardizzano il prezzo sottraendo il valore intrinseco e dividendo per $\min(K,F)$, con $\sigma=\Sigma\sqrt T$ e $k=|\log(F/K)|\ge0$;
  - il prezzo standardizzato è una **biiezione** tra $\sigma\in(0,\infty)$ e $c\in(0,1)$: crescente, a forma di S, con un solo punto di flesso in $\sigma=\sqrt{2k}$. Quindi la vol implicita esiste sempre per $0<c<1$.
- **Fonte:** CHS2024 arXiv v2, p. 2, §2.1. LaTeX righe 98–106.
- **Ancora:** `is a bijection between`
- **LaTeX:**
```latex
\price(\sigma) = \frac{C - [\,\theta(F-K)\,]^+}{\min(K, F)} =
\Phi\circ d_1(\sigma) - e^\kk\,\Phi\circ d_2(\sigma) \qtext{with}
d_{1,2}(\sigma) = -\frac{\kk}{\sigma} \pm \frac{\sigma}2,
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** è la stessa conclusione di S15 (Parte 1), dimostrata qui in modo indipendente.

### S44 — Inversa di $d_1$, eq. (1)
- **Contenuto:** $d_1$ è crescente in $\sigma$, quindi è invertibile. All'ATM ($k=0$) l'inversa vale $2(x)^+$.
- **Fonte:** CHS2024 arXiv v2, p. 2, §2.1, **eq. (1)**. LaTeX righe 106–109.
- **Ancora:** `the inverse is well-defined by`
- **LaTeX:**
```latex
d_1^{-1}(x) = x + \sqrt{x^2 + 2\kk} \quad (\;=2(x)^+ \qtext{if} \kk=0\;).
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S45 — Proposition 1 (da Tehranchi 2016, Prop. 4.3): limiti $L_1$ e $U_1$
- **Contenuto:** $L_1(c)\le\sigma\le U_1(c)$. La **dimostrazione è riportata in CHS2024**:
  - $L_1$: un'opzione ATM vale più di una OTM;
  - $U_1$: argomento dell'"esercizio sbagliato" con soglia $K^*=F$.
- **Fonte:** CHS2024 arXiv v2, p. 3, §2.2, **Proposition 1**. LaTeX righe 130–151.
- **Ancora:** `is bounded between`
- **LaTeX:**
```latex
L_1(c) = -2\,\Phi^{-1}\left(\frac{1 - c}{2}\right)
	\qtext{and} U_1(c) = -2\,\Phi^{-1}\left(\frac{1 - c}{1 + e^\kk}\right).
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** $U_1$ serve nella dimostrazione di $L_3$ (S47).

### S46 — Lemma 1: il rapporto prezzo/delta
- **Contenuto:** $C_\mathcal{D}(\sigma)=$ prezzo / delta è **crescente in $\sigma>0$** e **decrescente in $k\ge0$**. La dimostrazione usa due risultati esterni:
  - il rapporto di Mills $R(x)=\Phi(-x)/\phi(x)$ è strettamente decrescente e convesso (citato da Baricz 2008, p. 6, LaTeX riga 244);
  - $0<m'(x)<1$ per $m=1/R$ (citato da Sampford 1953, Eq. (3), LaTeX riga 269).
- **Fonte:** CHS2024 arXiv v2, p. 6, §2.3, **Lemma 1** e dimostrazione. LaTeX righe 242–270.
- **Ancora:** `The price-to-delta ratio defined by`
- **LaTeX:**
```latex
\pdelta(\sigma) = \frac{\price(\sigma)}{\bsdelta(\sigma)} = 1 - e^\kk \frac{\Phi\circ d_2(\sigma)}{\Phi\circ d_1(\sigma)} = 1 - \frac{R(-d_2(\sigma))}{R(-d_1(\sigma))},
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** i due risultati esterni **non sono stati letti** (A20).

### S47 — Corollary 5.2: il lower bound $L_3$
- **Contenuto:** $L_3(c)$ è un lower bound di $\sigma$, più stretto di $L_2(c)$. La dimostrazione combina:
  - $U_1$ (Prop. 1);
  - la monotonia di $C_\mathcal{D}$ in $\sigma$ e in $k$ (Lemma 1);
  - il calcolo esplicito di $C_\mathcal{D}(U_1(c);k=0)$.
- **Fonte:** CHS2024 arXiv v2, p. 7, §2.3, **Corollary 5.2** ("Second tighter lower bound") e dimostrazione. LaTeX righe 297–310.
- **Ancora:** `Second tighter lower bound`
- **LaTeX:**
```latex
L_3(c) = d_1^{-1} \circ \Phi^{-1}\left(\frac{c\,(c+e^\kk)}{2c + e^\kk - 1} \right).
```
```latex
\pdelta(\sigma) \le \pdelta(U_1(c)) \le \pdelta(U_1(c); \kk=0) = \frac{2\,\Phi(U_1(c)/2)-1}{\Phi(U_1(c)/2)} = \frac{2c + e^\kk - 1}{c+e^\kk} \le 1.
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S48 — Remark 5.2: $L_3$ è esatto all'ATM
- **Contenuto:** a differenza di $L_2$, $L_3$ diventa **esatto** per $k=0$: in quel caso $L_3(c)=\sigma$.
- **Fonte:** CHS2024 arXiv v2, p. 7, **Remark 5.2**. LaTeX righe 312–315.
- **Ancora:** `becomes exact when k = 0`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S49 — Remark 5.4: $p_3$ è un limite inferiore del delta
- **Contenuto:** dalle dimostrazioni segue $c\le p_3\le\Phi(d_1(\sigma))\le\min\{\cdots\}$. Quindi $p_3$ sta tra il prezzo e il delta vero.
- **Fonte:** CHS2024 arXiv v2, p. 7, **Remark 5.4**. LaTeX righe 321–325.
- **Ancora:** `we obtain the bounds of the delta as functions`
- **LaTeX:**
```latex
c \le \frac{c\,(c+e^\kk)}{2c + e^\kk - 1} \le \bsdelta(\sigma) \le \min\left(\frac{1 + c}{2},\, c + e^\kk \Phi(-\sqrt{2\kk})\right).
```
- **Tipo:** SUPPORTED · **Revisione:** DRAFT

### S50 — $L_3$ non è sempre più stretto di $L_1$
- **Contenuto:** $L_3$ è in generale un'approssimazione migliore di $L_1$, ma "not always tighter": ci sono eccezioni vicino a $k\approx0$ (Figura 3 di CHS).
- **Fonte:** CHS2024 arXiv v2, p. 7, §2.3. LaTeX riga 344.
- **Ancora:** `is not always tighter than`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** riguarda solo quanto il seed è vicino alla soluzione, non la sua validità come lower bound.

### S51 — Prop. 6: Newton sul log-prezzo converge partendo da un lower bound
- **Contenuto:** Newton–Raphson sull'obiettivo $\log C_{BS}(y)-\log c$ converge alla radice se il valore iniziale è un lower bound. Motivo: l'obiettivo è crescente e concavo, cioè il prezzo è log-concavo (Lemma 2).
- **Fonte:** CHS2024 arXiv v2, p. 9, §3.2, **Proposition 6**. LaTeX righe 383–398.
- **Ancora:** `The iteration converges to the root`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:** è il risultato a cui si riferisce LF2026, p. 1 ("prove monotone convergence of Newton's method from their lower bounds"). ThiopheneIV però usa Chebyshev/Halley, non Newton (Parte 4). Vedi A22.

### S52 — Scelta di $L_3$ e implementazione in CHS2024
- **Contenuto:**
  - CHS scelgono $L_3$ come compromesso tra precisione e costo: una sola valutazione di $\Phi^{-1}$;
  - nella loro implementazione Python calcolano $R$ con `scipy` tramite erfcx (algoritmo di Johnson, Faddeeva).
- **Fonte:** CHS2024 arXiv v2, p. 10, §3.3. LaTeX righe 405–411.
- **Ancora:** `we select L3(c)`
- **Tipo:** SUPPORTED · **Revisione:** DRAFT
- **Nota:**
  - il codice dichiarato (GitHub `PyFE/PyfengForPapers`, p. 11) **non è stato consultato**;
  - LF2026 (Parte 2, S23) valuta l'erfcx di Johnson meno accurata di Apache Commons.

---

## C. Deduzioni dell'assistente AI (`INFERRED`)

### I15 — Le due trascrizioni del seed coincidono
- **Contenuto:** corrispondenza dei simboli: CHS $\sigma$ = LF $v$; CHS $\Sigma$ = LF $\sigma$; CHS $k$ = LF $k=-x$; $e^k=E$.
  - L'argomento di $\Phi^{-1}$ in CHS Cor. 5.2 (S47) è **identico** a $p_3$ in LF (A2) (S35).
  - $d_1^{-1}(z)=z+\sqrt{z^2+2k}$ (CHS eq. (1), S44) è il primo ramo di LF (A4) (S37).
  - Il prezzo standardizzato di CHS, (prezzo − intrinseco) / $\min(K,F)$, coincide con $c=C_{\mathrm{OTM}}/F_*$ di LF (Parte 1, S04–S06), per la put–call parity.
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I16 — La catena della dimostrazione di CHS Cor. 5.2 (lettura AI)
- **Contenuto:** lettura passo per passo, **da verificare a mano**:
  1. $\sigma\le U_1(c)$ (Prop. 1) e $C_\mathcal{D}$ crescente in $\sigma$ (Lemma 1) ⇒ $C_\mathcal{D}(\sigma)\le C_\mathcal{D}(U_1(c))$.
  2. $C_\mathcal{D}$ decrescente in $k$ e $k\ge0$ (Lemma 1) ⇒ $C_\mathcal{D}(U_1(c))\le C_\mathcal{D}(U_1(c);k=0)$.
  3. Dalla definizione di $U_1$: $\Phi(U_1/2)=(c+e^k)/(1+e^k)$. Quindi $C_\mathcal{D}(U_1;k=0)=(2\Phi(U_1/2)-1)/\Phi(U_1/2)=(2c+e^k-1)/(c+e^k)$.
  4. Per definizione $C_\mathcal{D}(\sigma)=c/\Phi(d_1(\sigma))$. Quindi $\Phi(d_1(\sigma))\ge c\,(c+e^k)/(2c+e^k-1)=p_3$.
  5. $\Phi^{-1}$ e $d_1^{-1}$ sono crescenti ⇒ $\sigma\ge d_1^{-1}(\Phi^{-1}(p_3))=L_3(c)$.
- **Ipotesi usate:** modello di Black, $k\ge0$ (opzione OTM), $0<c<1$, aritmetica reale.
- **Dipendenze non verificate:** Lemma 1, tramite Baricz 2008 e Sampford 1953 (A20).
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I17 — $p_3$ è sempre una probabilità valida
- **Contenuto:** per $0<c<1$ e $k\ge0$ si ha $c<p_3<1$:
  - $p_3>c$ equivale a $c+E>2c+E-1$, cioè a $c<1$;
  - $1-p_3=\dfrac{(1-c)(E-1+c)}{2c+E-1}>0$.

  Quindi $\Phi^{-1}(p_3)$ è finito in aritmetica reale, e il denominatore è positivo (S36).
- **Controllo AI:** identità per $1-p_3$ verificata numericamente (differenza $<10^{-61}$); $c<p_3<1$ verificata su 247 punti.
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I18 — Le due forme di (A4) sono la stessa radice
- **Contenuto:** moltiplicando e dividendo per $\sqrt{z^2+2k}-z$ si ottiene $z+\sqrt{z^2+2k}=\dfrac{2k}{\sqrt{z^2+2k}-z}$.
  - Con $z<0$ la prima forma sottrae due numeri vicini e perde cifre; la seconda somma due quantità positive.
- **Controllo AI:** differenza massima $3\times10^{-61}$ nei punti con $z_3<0$.
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I19 — Limite ATM e serie (A6)
- **Contenuto:**
  - **Formula (A5).** Con $k=0$: $E=1$, $p_3=(1+c)/2$, e $d_1^{-1}(z)=2z^+$ (S44). Quindi $v=2\Phi^{-1}((1+c)/2)$, che è la soluzione **esatta**: inverte $c=2\Phi(v/2)-1$, coerente con S48.
  - **Serie (A6).** È lo sviluppo di Taylor di $2\Phi^{-1}(\tfrac12+\tfrac c2)$ attorno a $c=0$, troncato al termine cubico: $\sqrt{2\pi}\,c+(2\pi)^{3/2}c^3/24=\sqrt{2\pi}\,c(1+\pi c^2/12)$.
- **Controllo AI:**
  - $L_3-v$ all'ATM $<3\times10^{-59}$ in tre punti;
  - per $c<10^{-4}$ la serie ha errore relativo $\le1.4\times10^{-17}$ (sotto la precisione double);
  - nei 24 punti testati ($10^{-12}\le c<10^{-4}$) la serie è sempre $\le$ del valore esatto, quindi resta un lower bound in quei punti.
  - **Non è una dimostrazione** che la serie sia sempre $\le$ del valore esatto.
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I20 — Controllo numerico del lower bound
- **Contenuto:** su 247 punti ($k\in\{0,10^{-8},\dots,10\}$, $v\in[10^{-3},31.6]$) il seed L3 calcolato in multiprecisione non supera mai la vol vera **a 200 cifre** (0 violazioni).
  - A 60 cifre comparivano 4 violazioni apparenti, tutte con $v=31.6$ e $1-c\approx10^{-124}$. A 60 cifre $c$ si arrotonda a 1: è un artefatto di precisione, non un controesempio. Mostra però quanto è mal condizionato il problema vicino a $c=1$.
- **Limite:** è un controllo su punti campione, non una prova. La prova è CHS Cor. 5.2 (S47, I16).
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I21 — Che cosa copre, e che cosa no, la garanzia di lower bound
- **Contenuto:** la garanzia (S47) vale per il valore **matematico** $L_3$: aritmetica reale, $\Phi^{-1}$ esatta, $c$ esatto, $k\ge0$, $0<c<1$.
- **Non** copre:
  - $\Phi^{-1}$ approssimata (S33);
  - il clamp di $p_3$ (S36);
  - la serie ATM (A6), su cui c'è solo un controllo numerico (I19);
  - i seed di riparazione (S40);
  - errori di arrotondamento nel calcolo di $p_3$ (I22).

  In doppia precisione il seed calcolato può quindi superare di poco $v_*$. Secondo LF2026 (S33) questo è assorbito dai passi successivi, ma non è dimostrato.
- **Tipo:** INFERRED · **Revisione:** DRAFT

### I22 — Problemi numerici nel calcolo di $p_3$ e $z_3$
- **Contenuto:** tre situazioni critiche in doppia precisione. Gli esempi sono calcolati dall'AI e confrontati con mpmath.
  1. **$k$ e $c$ piccoli:** nel denominatore $2c+E-1$ il termine $E-1=e^k-1$ perde cifre.
     - Esempio: $k=10^{-12}$, $c=10^{-13}$, calcolo diretto ⇒ errore relativo su $p_3$ di $1.3\times10^{-4}$.
     - Con $k=c=10^{-9}$ l'errore è $8.6\times10^{-9}$.
  2. **$c$ vicino a 1:** $p_3\to1$ e $\Phi^{-1}(p_3)$ perde precisione perché $1-p_3$ è arrotondato.
     - Esempio: $c=1-10^{-12}$, $k=0.5$ ⇒ $z_3$ calcolato 7.1003091 contro il valore esatto 7.1002970.
     - Si evita con $1-p_3=(1-c)(E-1+c)/(2c+E-1)$ (I17) e $\Phi^{-1}(p)=-\Phi^{-1}(1-p)$.
  3. **$k$ grande:** $E=e^k$ va in overflow per $k\gtrsim709$. È il caso avverso di LF2026 ($x\simeq-720$, S40).
- **Nota:** nessuno dei due paper discute i punti 1 e 2. LF2026 menziona solo il rifiuto dei denominatori non positivi e il clamp (S36).
- **Tipo:** INFERRED · **Revisione:** DRAFT

---

## D. Scelte di implementazione e lacune

*Tutte le righe di questa tabella sono in stato **`DRAFT`**. Sono proposte, non decisioni.*

| ID | Punto | Cosa dicono le fonti | Proposta (da decidere) |
|---|---|---|---|
| C13 | Implementazione di $\Phi^{-1}$ | LF2026: approssimazione razionale non specificata (S33). CHS2024: non specificata per $\Phi^{-1}$ | Usare `scipy.special.ndtri` solo dopo un test contro `mpmath` sugli argomenti effettivi, incluso $p_3$ vicino a 0 e a 1 — IMPLEMENTATION_CHOICE |
| C14 | Calcolo di $E-1$ e di $E$ per $k$ grande | NOT_SPECIFIED | $E-1$ con `expm1(k)`; per $k$ grande dividere numeratore e denominatore per $E$ (I22, punti 1 e 3) — IMPLEMENTATION_CHOICE |
| C15 | $z_3$ quando $p_3$ è vicino a 1 | NOT_SPECIFIED | Calcolare $1-p_3$ con la formula di I17 e usare $z_3=-\Phi^{-1}(1-p_3)$ (I22, punto 2) — IMPLEMENTATION_CHOICE |
| C16 | Soglia tra ramo ATM e ramo $k>0$ | LF2026 usa (A2) "for $k>0$" e (A5)–(A6) per $k=0$; nessuna soglia per $k$ piccolo ma positivo (A16) | Da decidere insieme a C14 e alle protezioni near-ATM (Parte 4) — IMPLEMENTATION_CHOICE |
| C17 | Valori del clamp di $p_3$ | LF2026: "open interval representable by doubles", senza valori (S36) | Es. $[\mathrm{nextUp}(0),\ \mathrm{nextDown}(1)]$; da documentare — IMPLEMENTATION_CHOICE |
| C18 | Riparazione del seed | LF2026 App. B.2 la descrive per intero (S40); è fuori dalle garanzie | Implementarla come scritta e testarla con l'esempio avverso del paper (Parte 4) — IMPLEMENTATION_CHOICE |

---

## E. Ambiguità, lacune e dipendenze non verificate (`AMBIGUITY`)

### A15 — Chi dimostra il lower bound?
- **Abstract**, p. 1 (S42): "We prove that, in exact arithmetic, the seed lies below the root".
- **§3.2**, p. 6 (S31) e **App. F**, p. 21 (S41): la dimostrazione è attribuita a Choi et al.
- LF2026 non contiene una dimostrazione propria. La dimostrazione è in CHS2024, Cor. 5.2 (S47).
- **Lettura [AI]:** l'abstract attribuisce a LF2026 un risultato di CHS2024. Probabilmente intende l'intero enunciato "seed sotto la radice + mappe monotone" come risultato complessivo; non è chiaro.
- **Revisione:** DRAFT

### A16 — Nessuna soglia per $k$ piccolo ma positivo
- (A2) vale "for $k>0$" e (A5)–(A6) per $k=0$. Per $0<k\ll1$ il calcolo diretto di (A2) perde precisione (I22, punto 1).
- Il paper non dice se esista una soglia oltre la quale si usa il ramo ATM. Collegato a Parte 1, A08.
- **Revisione:** DRAFT

### A17 — $\Phi^{-1}$ e clamp non specificati
- Non è indicato quale approssimazione di $\Phi^{-1}$ si usi né con quale accuratezza (S33), né quali siano i limiti del clamp (S36).
- Senza queste informazioni l'implementazione del seed non è riproducibile esattamente dal testo.
- **Revisione:** DRAFT

### A18 — L'"implementazione di riferimento" non è disponibile
- App. E (p. 20) rimanda alla "same asymptotic safeguard used by the standalone reference implementation". Il codice non è nell'archivio arXiv (Q22).
- Assumiamo che sia la riparazione descritta in App. B.2 (S40). Il paper non lo dice esplicitamente.
- **Revisione:** DRAFT

### A19 — Versione di CHS2024 consultata
- Abbiamo letto il **preprint arXiv v2** (2024-10-01), che arXiv collega al DOI della rivista. Il `.tex` riporta la data "October 2, 2024" e il campo `\journal{Operations Research Letters}`.
- La **versione pubblicata su ORL non è stata consultata**: eventuali differenze, incluse la numerazione di teoremi e pagine, non sono note.
- La numerazione usata qui (es. Cor. 5.2) è quella del PDF arXiv v2.
- **Revisione:** DRAFT

### A20 — Dipendenze esterne della dimostrazione di CHS (NOT VERIFIED)
- Il Lemma 1 (S46), su cui poggia Cor. 5.2, usa due risultati di altri autori, citati ma **non letti**:
  - Baricz (2008): il rapporto di Mills è strettamente decrescente e convesso;
  - Sampford (1953), Eq. (3): $0<m'(x)<1$ per $m=1/R$.
- Finché non li leggiamo, la catena "seed ≤ radice" è **verificata solo fino al Lemma 1**, e solo come lettura AI (I16).
- **Revisione:** DRAFT

### A21 — Conflitti di notazione tra CHS2024 e LF2026
| Simbolo | CHS2024 | LF2026 |
|---|---|---|
| $\sigma$ | total vol ($=\Sigma\sqrt T$) | vol annua; la total vol è $v$ |
| $G$ | mappa di Newton $G(y)$ (Prop. 6) | obiettivo complementare $G(v)$ (App. G) |
| $R$ | rapporto di Mills | $R(v)=G''/G'$ (App. G) |
| $F$ | funzione ausiliaria $F(x)$ (dimostrazione del limite $U_3$, LaTeX righe 225–228) e forward | forward |
| $g$ | obiettivo log di Newton | obiettivo log di Chebyshev (Parte 2, S26) |
| $c$ | prezzo standardizzato | prezzo normalizzato OTM (coincidono, I15) |
- **Revisione:** DRAFT

### A22 — "Newton's method" in LF2026 contro "Newton sul log-prezzo" in CHS
- LF2026, p. 1: CHS "prove monotone convergence of Newton's method from their lower bounds".
- In CHS il risultato (Prop. 6, S51) riguarda Newton applicato al **logaritmo** del prezzo, non al prezzo. La frase di LF2026 è corretta nel contenuto ma imprecisa sull'obiettivo.
- **Revisione:** DRAFT

### A23 — Citazione con anno diverso
- LF2026 cita CHS con la chiave `choi2023`; la pubblicazione è del 2024. Già registrato in Parte 1, A07. Impatto nullo.
- **Revisione:** DRAFT

### A24 — Serie ATM (A6) senza derivazione
- LF2026 non deriva la serie (A6) e non giustifica la soglia $c<10^{-4}$.
- Il controllo AI (I19) mostra che l'errore è sotto la precisione double e che la serie resta sotto il valore esatto nei punti testati. Non dimostra che la proprietà di lower bound valga sempre.
- **Revisione:** DRAFT
