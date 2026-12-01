# Validazione di `scipy.special.erfcx` e `scipy.special.ndtri` — Report

*2026-11-13. Passo 1 di `method_specs/T1_IMPLEMENTATION_READINESS.md`. Criteri fissati prima dei test in `README.md`.*

*Il solver (`t1_iv_inversion/`) non è stato modificato né eseguito; le impronte sono invariate. Nessun benchmark. Nessuna correzione numerica è stata introdotta: le possibili correzioni sono solo **proposte** (§5).*

## 1. Ambiente

| | Versione |
|---|---|
| Python | 3.14.6 (Anaconda) |
| NumPy | 2.4.6 |
| SciPy | 1.18.0 |
| mpmath (riferimento) | 1.3.0, a **80 cifre decimali** |
| Sistema | macOS 26.2, arm64 |

Input, risultati e impronte: vedi `SHA256SUMS.txt`. Riproduzione: `python -I validate_special_functions.py` (circa 2 s).

**Nota sulla fonte di `erfcx`.** CHS2024 (p. 10, LaTeX riga 411) dice che `scipy` calcola erfcx con il pacchetto Faddeeva di **Johnson (2015)**. LF2026 (App. D, Table A1, p. 19) valuta proprio l'implementazione di Johnson contro Cody e Apache Commons.

## 2. Che cosa è stato testato

| Test | Punti | Scopo |
|---|---|---|
| erfcx sull'intera retta | 1609 valori di $z\in[-26.6,10^8]$ (un punto, $z=-26.6$, vicino al limite di overflow: 129 ulp, spiegati dal condizionamento) | Accuratezza della libreria, indipendente dal solver |
| erfcx nel **dominio di ThiopheneIV** | 1297 coppie $(x,v)$ con $c\in(0,1)$ rappresentabile; 2594 chiamate con gli argomenti **calcolati in double come nel solver** (eq. (6) o (8), secondo il ramo) | Accuratezza dove serve |
| Propagazione a $v$ | Stessi 1297 punti | Effetto dell'errore di erfcx su $\ln c$ o $\ln(1-c)$ e sul risultato $v$, confrontato con: (a) **erfcx ideale** (valore esatto arrotondato correttamente a double, il massimo ottenibile in doppia precisione); (b) solo arrotondamento degli argomenti |
| ndtri sull'intera retta | 760 valori di $p$, da $5\times10^{-324}$ (subnormale) a $\mathrm{nextDown}(1)$, inclusi $0.5\pm10^{-k}$ e $1-10^{-k}$ | Accuratezza della libreria |
| ndtri nel seed L3 | 1256 valori di $p_3$ dell'eq. (A2), $k>0$ | Effetto sul seed $v_{\mathrm{L3}}$ (A4); confronto con l'arrotondamento di $p_3$ e con il calcolo tramite complemento (DV3) |

**Regioni del dominio** (definite prima dei test):
- **tipico di mercato:** $|x|\le0.7$, $0.005\le v\le2$;
- **near-ATM, v piccolo:** $|x|\le10^{-4}$, $v\le10^{-3}$;
- **deep OTM:** $\ln c<-50$;
- **altro estremo:** tutto il resto.

## 3. Risultati: erfcx

### 3.1 Accuratezza per singola chiamata

| Regione di $z$ | n | Errore max (ulp) | Mediana (ulp) | Errore rel. max (eps) | κ max | Classi |
|---|---|---|---|---|---|---|
| $[-26.55,-5)$ | 347 | 463 | 46 | 251 | 1405 | 325 condizionamento, 22 arrotondamento |
| $[-5,-0.5)$ | 99 | 12.8 | 1.1 | 7.7 | 50 | 21 condizionamento, 78 arrotondamento |
| **$[-0.5,0.5]$** | 829 | **7.3** | 1.6 | 4.7 | 0.8 | 719 arrotondamento, **110 eccesso** |
| $(0.5,5]$ | 41 | 3.6 | 0.7 | 2.4 | 1.0 | arrotondamento |
| $(5,10^3]$ | 92 | 2.2 | 0.5 | 1.1 | 1.0 | arrotondamento |
| $(10^3,10^8]$ | 200 | 2.2 | 0.5 | 1.5 | 1.0 | arrotondamento |
| **Dominio di ThiopheneIV** (4 regioni, 2594 chiamate) | | **≤ 7.9** | 0.5–1.8 | ≤ 4.6 | ≤ 1.0 | 2353 arrotondamento, **241 eccesso** |

**Come leggerlo**
- Per $z\ll0$ gli errori grandi in ulp (fino a 463) sono **interamente spiegati dal condizionamento**: $\kappa\approx2z^2$, e l'errore relativo resta sotto κ·eps. Non è un'instabilità. Nel solver, inoltre, questi argomenti compaiono solo con volatilità totali enormi.
- L'unico eccesso reale è vicino a **$z\approx0$** ($-0.014\le z\le0.91$ nel dominio): fino a **7.9 ulp** (4.6 eps), contro i ≤4 attesi da una buona libreria. È piccolo in assoluto, ma è proprio la zona che conta: vicino all'ATM i due argomenti di $N^\pm$ sono vicini a 0.

### 3.2 Effetto sul risultato $v$ di ThiopheneIV (errore relativo su $v$, in eps)

| Regione | n | SciPy: max | SciPy: p99 | erfcx **ideale**: max | Solo argomenti: max | SciPy / ideale (mediana; max) |
|---|---|---|---|---|---|---|
| **Tipico di mercato** | 397 | **870** (≈1.9e-13) | 437 | 97 | 22 | **5.0**; 641 |
| Near-ATM, $v$ piccolo | 535 | 5.3e8 (≈1.2e-7) | 2.9e8 | **4.0e7** (≈9e-9) | 2.8e7 | 6.9; 7700 |
| Deep OTM | 54 | 5917 | 4829 | 2999 | 4727 | 1.0; 52 |
| Altro estremo | 311 | 19038 | 6576 | 4561 | 2228 | 0.3; 378 |

- Ramo $\ln(1-c)$ ($c>1/2$) nella regione tipica: SciPy al massimo **1.6 eps**. Il problema riguarda solo il ramo $\ln c$.
- In nessun punto $N^+-N^-$ è risultato $\le0$.

**Interpretazione**
1. **Dove nasce il problema.** Nel ramo $\ln c$ l'eq. (5) contiene $\ln(N^+-N^-)$. Vicino all'ATM $N^+\approx N^-$, e un errore relativo δ su ciascun valore viene amplificato di un fattore $(N^++N^-)/(N^+-N^-)$: circa 300 nella regione tipica, fino a $10^9$–$10^{10}$ con $v$ minuscolo.
2. **Doppia precisione contro libreria.** Anche una erfcx **perfetta** in double darebbe fino a 97 eps (tipico) e fino a 9e-9 (near-ATM con $v$ piccolo): è un limite della formulazione stessa. È la cancellazione che LF2026 ammette a p. 8 (scheda P2, A10). SciPy aggiunge un fattore **mediano di circa 5–7**.
3. **Coerenza con il paper.** LF2026, Table A1 (p. 19), dataset "Market", errore massimo senza polish: Commons **177** ulp, Cody **520**, Johnson **1210**. Il rapporto Johnson/Commons ≈ 7 è dello stesso ordine del nostro rapporto SciPy/ideale (mediana 5, regione tipica). Il paper conclude che il percorso **con polish** è robusto rispetto alla scelta di erfcx (Johnson 29 ulp sul Market).

### 3.3 Verdetto erfcx: **PASS WITH LIMITATIONS**

- **Non PASS**, secondo il criterio fissato prima dei test: nel ramo $\ln c$ vicino all'ATM, l'errore propagato da SciPy supera quello di una erfcx ideale (mediana 5×, nella regione tipica).
- **Non FAIL** perché:
  - (i) per singola chiamata l'errore è ≤7.9 ulp, e ≤4.6 eps relativo;
  - (ii) la limitazione è delimitata al ramo $c\le1/2$ con $|x|$ e $v$ piccoli, e quantificata;
  - (iii) nella regione tipica l'effetto è ≤1.9e-13 relativo su $v$, molti ordini sotto il rumore di mercato;
  - (iv) esistono rimedi documentati nelle fonti (§5).
- **Dominio interessato:** ramo $\ln c$ ($c\le1/2$) con $|x|\lesssim10^{-4}$ (ATM o quasi) e $v$ piccolo. Esempio: $v=0.008$, cioè $\sigma=8\%$ con $T=0.01$ (circa 3,6 giorni).
- **Limite di formulazione (non della libreria):** per $v\lesssim10^{-3}$ vicino all'ATM, anche erfcx ideale perde fino a circa $10^{-8}$ relativo. È il caso delle opzioni "0DTE" negli ultimi minuti prima della scadenza.

## 4. Risultati: ndtri

| Regione di $p$ | n | Errore max (ulp) | Mediana (ulp) | Classi |
|---|---|---|---|---|
| subnormale ($5\times10^{-324}$ … $10^{-310}$) | 4 | 1.05 | 0.35 | arrotondamento |
| $[10^{-308},10^{-100})$ | 207 | 1.68 | 0.40 | arrotondamento |
| $[10^{-100},10^{-10})$ | 90 | 1.66 | 0.43 | arrotondamento |
| $[10^{-10},0.01)$ | 16 | 0.77 | 0.34 | arrotondamento |
| $[0.01,0.99]$ (incl. $0.5\pm10^{-k}$) | 428 | 2.92 | 0.51 | arrotondamento |
| $(0.99,1-10^{-10}]$ | 9 | 1.31 | 0.19 | arrotondamento |
| $(1-10^{-10},1)$, incl. $\mathrm{nextDown}(1)$ | 6 | 0.80 | 0.44 | arrotondamento |
| **Seed L3**: 1256 valori di $p_3$ | 1256 | **2.77** | — | **tutti** arrotondamento |

**Effetto sul seed $v_{\mathrm{L3}}$**
- Errore dovuto a `ndtri`: **≤2.3 eps** relativo.
- Errore dovuto **all'arrotondamento di $p_3$ in double**, prima di chiamare ndtri:
  - **fino a 1.7e7 eps (≈3.8e-9)** quando $p_3\to1$ (ad esempio $c\approx1$, $z_3\approx6.16$): $1-p_3$ ha poche cifre significative. È il problema previsto in P3 I22, punto 2.
  - Con il **calcolo tramite complemento** (DV3: $z_3=-\Phi^{-1}(1-p_3)$, con $1-p_3$ dalla formula di P3 I17) lo stesso errore scende a **≤1.5 eps** per $z_3>1$.
  - Vicino a $p_3\approx1/2$ ($z_3\approx0$, $k$ minuscolo) l'arrotondamento dà fino a 2.2e5 eps (≈5e-11): è condizionamento intrinseco, non migliorabile cambiando libreria.

### 4.1 Verdetto ndtri: **PASS**
- Tutti i 2016 punti sono in classe "arrotondamento" (≤2.92 ulp), compresi i $p$ subnormali e vicinissimi a 1.
- La perdita di precisione vicino a $p_3=1$ è un problema **dell'algoritmo, non della libreria**. Si risolve con DV3, già documentata nelle schede (P3 C15, I22; readiness DV3) e misurata qui.

## 5. Rimedi proposti per erfcx (non implementati)

| Opzione | Fonte | Effetto atteso | Costo / rischio |
|---|---|---|---|
| **A. Tenere SciPy e documentare la limitazione** | — | Errore tipico ≤1.9e-13 relativo su $v$ | Nessuno, se la tolleranza Q4 è ≫1e-12 (quasi certo per dati di mercato) |
| B. Erfcx di **Cody** (Netlib) | LF2026 App. D (p. 19): "nearly as good" come Commons. Table A1, Market: 520 ulp contro 1210 di Johnson | Circa 2× meglio di SciPy sul Market, secondo il paper | Porting di un algoritmo pubblico, da validare con questa stessa suite |
| C. Erfcx di **Apache Commons Numbers** | LF2026 App. D: la migliore (Market: 177 ulp) | Circa 7× meglio di SciPy, secondo il paper | Porting da Java (licenza Apache 2.0), da validare con questa suite |
| D. **Polish** di Jäckel–Newton (ThiopheneIV+) | LF2026 App. D: con polish tutte le erfcx danno risultati simili (Market 29–30 ulp) | Toglie la dipendenza dalla qualità di erfcx per $c\le1/2$ | Serve Jäckel (disponibile) e la decisione Q20 |
| — Near-ATM con $v\lesssim10^{-3}$ | Limite di formulazione (P2 A10) | Nessuna erfcx lo risolve | Polish (Regione II), oppure decisione Q4 sul dominio 0DTE |

**Raccomandazione [AI]:** **A** per il prototipo. La limitazione va registrata come deviazione DV8 nel codice e nei test, con soglie di test **misurate**, non inventate. B o C restano opzioni se il professore chiede accuratezza a livello di ulp (Q4) senza polish (Q20).

## 6. Requisiti di ThiopheneIV: sintesi

| Requisito | erfcx (SciPy) | ndtri (SciPy) |
|---|---|---|
| Accuratezza per chiamata | ≤7.9 ulp; eccesso solo vicino a $z=0$ | ≤2.9 ulp ovunque |
| Effetto sul risultato, regione tipica | ≤1.9e-13 relativo su $v$ (5× la erfcx ideale) | Seed ≤2.3 eps |
| Casi estremi | Near-ATM con $v$ piccolo: limite di formulazione | $p_3\to1$: serve DV3 (misurato) |
| **Verdetto** | **PASS WITH LIMITATIONS** | **PASS** |

## 7. Prossimo passo di implementazione

**Passo 2 della readiness: file di valori di riferimento dal paper.** Si trascrivono, con controllo delle ancore, gli esempi dell'App. A.3 (near-ATM Corners, saturated, $x=-10^{-6}$ / $c=0.9999$), dell'App. B.2 ($x\approx-720$) e dell'App. B.1 (atteso: fuori perimetro).

Poi il **passo 3**: normalizzazione e formule di prezzo, eq. (3), (5), (7), (9)–(13), in un nuovo modulo. Usano `scipy.special.erfcx` con la limitazione DV8 dichiarata e soglie di test basate su questa validazione.

**Decisioni utili, ma non bloccanti per il passo 2:** confermare l'opzione A per erfcx, e la tolleranza Q4.
