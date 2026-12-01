# Casi di riferimento numerici da LF2026 (passo 2)

*2026-11-13. Fonte: LF2026 arXiv v3. PDF `papers/pdf/LF2026_ThiopheneIV__arXiv2605.22427v3.pdf`; sorgente `papers/source/LF2026_ThiopheneIV__arXiv2605.22427v3/thiophene_iv_mdpi.tex`. Stato: `DRAFT`.*

**Due tipi di valori, sempre separati:**
- **PUBBLICATO**: copiato dal paper (blocchi `latex` sotto, controllati con `method_specs/tools/check_spec.py`);
- **CALCOLATO**: ricalcolato da noi in multiprecisione (mpmath, 80 cifre) da `verify_reference_cases.py` e salvato in `LF2026_reference_cases_mp_check.json`. **Non** è un valore del paper.

La versione leggibile da programma è `LF2026_reference_cases.json`, con gli stessi ID.

**Perimetro** (`method_specs/T1_IMPLEMENTATION_READINESS.md` §5):
- `CORE` = nel perimetro iniziale;
- `OUT_OF_SCOPE_DV1` = ramo microscopico di Bachelier, escluso dal prototipo fino al 2026-11-21 (ora implementato: `bachelier_micro.py`);
- `PRICING_ONLY` = utile solo per testare le formule di prezzo.

---

### RC01 — Caso Corners near-ATM con prezzo piccolo
- **Contenuto:** $S=100$, $K=100.5$, $T=0.01$, $\sigma=0.05$, $r=0$. Valori pubblicati di $e^x$, $x$, $v_{\mathrm{ref}}$, $\ln c$, $c$. Il paper dice che il caso entra nel "near-ATM small-price seed branch".
- **Fonte:** LF2026 v3, p. 14, App. A.3. LaTeX righe 1114–1127.
- **Ancora:** `For example, the near-ATM small-price Corners case`
- **LaTeX:**
```latex
F &= 100, & e^x &= 100/100.5 = 0.9950248756218906,\\
x &= -0.004987541511039051, & v_{\rm ref} &= 0.005000000000000001,\\
\ln\left(c\right) &= -7.776203975967922, & c &= 4.196019744216237\times10^{-4}.
```
- **Perimetro:** `CORE`, ramo $\ln c$.
- **Nota:** tocca l'incoerenza A38 (seed "near-ATM" nel paper; noi usiamo L3, deviazione DV5).

### RC02 — Prezzo saturo vicino all'ATM
- **Contenuto:** $S=100$, $K=100.01$, $T=10$, $\sigma=3$, $r=0$. Ramo $\ln(1-c)$. Il paper indica una vega normalizzata di $5.19\times10^{-6}$ (problema mal condizionato).
- **Fonte:** LF2026 v3, p. 14, App. A.3. LaTeX righe 1128–1145.
- **Ancora:** `A complementary saturated-price corner`
- **LaTeX:**
```latex
e^x &= 0.9999000099990001,
& x &= -9.999500033332494\times10^{-5},\\
v_{\rm ref} &= 9.486832980505138,
& \ln\left(c\right) &= -2.1015432345450336\times10^{-6},\\
c &= 0.9999978984589737,
& 1-c &= 2.1015410263114376\times10^{-6}.
```
- **Perimetro:** `CORE`, ramo $\ln(1-c)$.

### RC03 — Caso di regressione sulla metà alta
- **Contenuto:** input double "esatti" $x=-10^{-6}$, $c=0.9999$, $T=1$. Valori pubblicati:
  - $v_*$ in multiprecisione;
  - output di ThiopheneIV (circa 1.9 ulp da $v_*$);
  - output con il polish di Jäckel forzato (circa 609 ulp).
- **Fonte:** LF2026 v3, p. 14, App. A.3. LaTeX righe 1147–1170.
- **Ancora:** `A smaller but useful upper-half regression case`
- **LaTeX:**
```latex
x=-10^{-6}, \qquad c=0.9999, \qquad T=1.
```
```latex
v_*=7.7811840154613839563\ldots .
```
```latex
7.781184015461386,
```
```latex
7.781184015461925,
```
- **Perimetro:** `CORE` per $v_*$ e per l'output di ThiopheneIV. Il valore con polish forzato è fuori perimetro (DV7).

### RC04 — Bachelier, coda profonda
- **Contenuto:** $x=-10^{-14}$, $T=1$, $\ln c=-100$. Valori pubblicati:
  - $C_{\mathrm{OTM}}$ e $c$;
  - $\ln m-\ln c=67.76…$;
  - $\hat v$ del ramo, $m/\hat v$;
  - $v_{\mathrm{ref}}$ a 120 cifre;
  - un valore di controllo per $v=1.25\times10^{-15}$.
- **Fonte:** LF2026 v3, p. 15–16, App. B.1. LaTeX righe 1234–1266.
- **Ancora:** `A deep-tail example is obtained`
- **LaTeX:**
```latex
x=-10^{-14}, \qquad e^x=0.99999999999999, \qquad
  T=1, \qquad \ln\left(c\right)=-100.
```
```latex
\ln\left(m\right) - \ln\left(c\right) = 67.76380869808337 > 20.
```
```latex
\hat v = 9.155604419747184\times10^{-16}, \qquad
  m/\hat v = 10.922271803739784 > 4.
```
- **Perimetro:** `OUT_OF_SCOPE_DV1` fino al 2026-11-21. Ora il nucleo restituisce `OK_MICRO_ATM_BACHELIER`, entro 1 ulp dal riferimento.
- **Nota:** $C_{\mathrm{OTM}}=3.7200759760207988\times10^{-44}$, $c=3.720075976020836\times10^{-44}$ e $v_{\mathrm{ref}}=9.155604419747139\times10^{-16}$ sono scritti nel testo (righe 1241–1242 e 1258) e riportati nel JSON.

### RC05 — Bachelier, regione di transizione
- **Contenuto:** $x=-10^{-8}$, $T=1$, $c=10^{-16}$. Valori pubblicati:
  - $\beta$, $\ln(m/\beta)$;
  - la radice dal seed razionale $v$, $m/v$;
  - il prezzo ricalcolato dal paper a quella $v$.
- **Fonte:** LF2026 v3, p. 16, App. B.1. LaTeX righe 1268–1295.
- **Ancora:** `A second example shows why the rational`
- **LaTeX:**
```latex
x=-10^{-8}, \qquad e^x=0.9999999900000001, \qquad
  T=1, \qquad c=10^{-16}.
```
```latex
v = 1.9952018436169516\times10^{-9}, \qquad m/v=5.012024238044884,
```
- **Perimetro:** `OUT_OF_SCOPE_DV1`.

### RC06 — Caso avverso per la riparazione del seed
- **Contenuto:** $x\simeq-720$, $e^x\simeq2.03\times10^{-313}$, $c=\mathrm{nextUp}(0)$. Il calcolo della probabilità di L3 diventa non finito e la riparazione fornisce un seed finito e positivo.
- **Fonte:** LF2026 v3, p. 16, App. B.2. LaTeX righe 1300–1306.
- **Ancora:** `A concrete adversarial example`
- **Perimetro:** `CORE` (percorso di riparazione).
- **⚠ Input non esatto:** il paper dà solo "$\simeq$". Per i test serve una scelta nostra di $x$ (nel JSON: $x$ tale che $e^x$ sia vicino a $2.03\times10^{-313}$), dichiarata come tale. Nessun output numerico è pubblicato: si verifica solo che il seed sia finito e positivo.

### RC07 — Diagnostica di prezzo: "two-week 7.5% OTM, 15% vol"
- **Contenuto:** $(F_*/K_*,v)=(0.925,\ 2.99\times10^{-2})$, $c_{\mathrm{ref}}=4.42\times10^{-5}$. Il prezzo di riferimento è pubblicato con **3 cifre significative**.
- **Fonte:** LF2026 v3, p. 4, §2.2, Table 1. LaTeX righe 378–384.
- **Ancora:** `Concrete double-precision Black pricing diagnostics`
- **Perimetro:** `PRICING_ONLY`.

### RC08 — Diagnostica di prezzo: "monotonicity diagnostic"
- **Contenuto:** $(0.955,\ 5.00\times10^{-2})$, $c_{\mathrm{ref}}=4.94\times10^{-3}$ (3 cifre).
- **Fonte:** LF2026 v3, p. 4, §2.2, Table 1. LaTeX righe 385–391.
- **Ancora:** `Concrete double-precision Black pricing diagnostics`
- **Perimetro:** `PRICING_ONLY`.

### RC09 — Diagnostica di prezzo: "one-day 0.5% OTM, 10% vol"
- **Contenuto:** $(0.995,\ 6.30\times10^{-3})$, $c_{\mathrm{ref}}=7.65\times10^{-4}$ (3 cifre).
- **Fonte:** LF2026 v3, p. 4, §2.2, Table 1. LaTeX righe 392–398.
- **Ancora:** `Concrete double-precision Black pricing diagnostics`
- **Perimetro:** `PRICING_ONLY`.
- **Nota:** in RC07–RC09 la colonna $(F_*/K_*,v)$ è arrotondata dal paper. Gli input esatti usati nei suoi test non sono dati, quindi il confronto ha senso solo a circa 3 cifre.

---

## Esito della verifica (`verify_reference_cases.py`, 2026-11-13)

**Trascrizione:** tutti i frammenti LaTeX dei valori pubblicati compaiono nelle righe dichiarate: **0 errori**. Ancore sulle pagine: 0 controlli falliti (`check_spec.py`).

**Ricalcolo in multiprecisione (CALCOLATO, non pubblicato)**

| Caso | Esito |
|---|---|
| RC01 | Input coerenti: $x$ = `math.log(100/100.5)`, $v_{\mathrm{ref}}$ = `0.05*sqrt(0.01)` in double. **Il $c$ pubblicato dista circa 2e-14 relativo (150 ulp)** dal Black esatto agli input pubblicati; $\ln c$ pubblicato = `math.log(c pubblicato)` → **A39** |
| RC02 | Input coerenti ($x$ = `math.log(100/100.01)`, $v$ = `3*sqrt(10)`); $c$ pubblicato a 11 ulp. **$1-c$ pubblicato = `1 - c_pubblicato` in double**, quindi solo circa 9 cifre corrette (differenza relativa 5.9e-10 dal valore esatto 2.1015410250754499e-6). **$\ln c$ pubblicato** ha lo stesso errore → **A39**. Vega ricalcolata 5.18942e-6 ≈ 5.19e-6 ✓ |
| RC03 | $v_*$ = 7.78118401546138395633776… **coincide** con le 20 cifre pubblicate ✓. Output pubblicato di ThiopheneIV a **1.86 ulp** (il paper dice circa 1.9) ✓; con polish forzato a **608.9 ulp** (circa 609) ✓ |
| RC04 | $c=e^{-100}$ ✓ (0.3 ulp); $C_{\mathrm{OTM}}$ ✓; $v_{\mathrm{ref}}$ a 130 cifre = 9.1556044197471387e-16, il pubblicato è a 0.15 ulp ✓; differenza di $\hat v$ 4.9e-15 (il paper dice "about 5.0e-15") ✓; controllo $\ln c(1.25\times10^{-15})$ ✓ |
| RC05 | $\beta$, $\ln(m/\beta)$, $m/v$ ✓ all'ultima cifra. Prezzo alla $v$ pubblicata: 1.000000000000001e-16 (il paper: 1.0000000000000004e-16), uguale entro circa 6e-16 relativo |
| RC06 | Input scelto da noi: $x$ = `math.log(2.03e-313)` = −720.0010983140919. Nessun output da confrontare |
| RC07 | Agli input arrotondati: 4.444e-5 ≠ 4.42e-5. **Ipotesi AI:** con $\sigma=15\%$ e $T=10/252$ (due settimane di borsa), $v=0.029881$ → $c$ = 4.4177e-5 ✓ a 3 cifre |
| RC08, RC09 | ✓ a 3 cifre |

### A39 — Alcuni valori derivati dell'App. A.3 sono calcolati da $c$ già arrotondato (`AMBIGUITY`, `DRAFT`)
- In RC02, $1-c$ e $\ln c$ pubblicati hanno circa **9 cifre corrette**, non 16, perché ottenuti da $c$ arrotondato in double. In RC01, $c$ è accurato a circa 2e-14.
- **Conseguenza per i test:**
  - questi valori pubblicati si usano solo con tolleranze coerenti con la loro precisione reale;
  - i test ad alta precisione usano i valori **CALCOLATI** in multiprecisione agli stessi input.
- Non cambia i risultati principali del paper ($v_*$ e output del solver per RC03 sono confermati).
