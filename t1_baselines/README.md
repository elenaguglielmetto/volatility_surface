# `t1_baselines/`: baseline numeriche per T1

*Creato il 2026-11-16. Codice nuovo e isolato.*

`t1_core/` (ThiopheneIV-core) e il vecchio banco `t1_iv_inversion/` **non sono stati modificati**: da `t1_core` si importano soltanto, in sola lettura, la normalizzazione, il seed L3 e le formule di log-prezzo già validate.

**Nessun benchmark di velocità, nessun vincitore.** Q4, A41 e Q20 restano aperti.

| File | Contenuto |
|---|---|
| `baselines.py` | Le due baseline con il loro wrapper sulle quotazioni. La documentazione completa delle scelte è nel docstring |
| `tests/test_baselines.py` | 554 test contro mpmath |

**Esecuzione** (dalla cartella del progetto):
```bash
python -m pytest t1_baselines/tests -q -p no:cacheprovider
```

## Il problema risolto (lo stesso di ThiopheneIV)

Dati $x=\ln(F_*/K_*)\le0$ e $c=C_{\rm OTM}/F_*\in(0,1)$, si cerca $v=\sigma\sqrt T>0$ tale che $c(x,v)=\Phi(x/v+v/2)-e^{-x}\Phi(x/v-v/2)$.

- È LF2026 eq. (3), e coincide con il prezzo standardizzato di CHS2024 §2.1 (P3 I15).
- Le quotazioni passano per la **stessa** funzione `normalize` di `t1_core.api`, quindi le baseline ricevono esattamente gli stessi $(x,c)$. Un test lo verifica.

## 1. Newton sul log-prezzo: `newton_log_price` (CHS2024 Prop. 6)

| Voce | Scelta | Fonte o motivo |
|---|---|---|
| Obiettivo | $g(y)=\log c(y)-\log c$, **per tutti i $c$** | CHS2024 §3.2, eq. (root_log): "we use it for all price ranges uniformly" |
| Passo | $G(y)=y+[d_1^2/2-\log R(y)+\log(c\sqrt{2\pi})]\,R(y)$, con $R=c/\text{vega}=\sqrt{\pi/2}\,[\mathrm{erfcx}(-d_1/\sqrt2)-\mathrm{erfcx}(-d_2/\sqrt2)]$ | CHS Prop. 6 (p. 9, righe 383–398), Lemma 2; erfcx di SciPy come nell'implementazione degli autori (§3.3, p. 10) |
| Garanzia | Partendo da un lower bound le iterate crescono e convergono, **in aritmetica esatta** | CHS Prop. 6 (P3 S51) |
| Inizializzazione | Seed L3 di `t1_core.seed.initial_seed`, cioè la stessa formula con DV2–DV5. Se L3 non è valido si usa la riparazione dell'App. B.2, che **non** è un lower bound; il risultato lo segnala (`seed_repaired`) | CHS Cor. 5.2, la scelta degli autori (§3.3) |
| Arresto (**B-N1, scelta nostra**: CHS non ne dà uno) | (a) passo relativo ≤ 4 eps → `CONVERGED`; (b) passo ≤ 0 dopo il primo → `CONVERGED_NOISE`, cioè rumore numerico (in aritmetica esatta il passo è > 0), e si tiene l'iterata precedente; (c) 100 passi → `MAX_ITER` | — |
| Fallimenti (**B-N2**) | $R$ non positivo o non finito → `PRICE_UNAVAILABLE`; passo non finito o $\le0$ → `NONFINITE_STEP`. In entrambi i casi si restituisce l'ultima iterata valida, senza metodi alternativi | — |

## 2. Brent con bracket certificato: `brent`

| Voce | Scelta | Fonte o motivo |
|---|---|---|
| Algoritmo | `scipy.optimize.brentq` (Brent, 1973) | **B-B1**: implementazione di riferimento, non riletta da noi |
| Obiettivo (**B-B2**) | $\ln c(v)-\ln c$ se $c\le1/2$; $\ln(1-c)-\ln(1-c(v))$ se $c>1/2$ | Stesso obiettivo a rami di ThiopheneIV, con le stesse formule erfcx (LF2026 eq. (5)–(8), DV8): cambia solo il metodo di ricerca della radice |
| Bracket (**B-B3**) | Estremo inferiore: seed L3 (CHS Cor. 5.2). Estremo superiore: $U_1=-2\Phi^{-1}\big((1-c)/(1+e^k)\big)$, calcolato come $(1-c)u/(1+u)$ con $u=e^{-k}$ per evitare l'overflow | $U_1$: CHS Prop. 1 (Tehranchi), P3 S45 |
| Controllo del bracket | I limiti valgono in aritmetica esatta: in double **si controlla** $f(a)<0<f(b)$. Se manca, si allarga ($a/2$, $2b$, al massimo 64 volte) | Servito in 8 punti su 131, tutti per pochi ulp |
| Arresto (**B-B4**) | `rtol = 4 eps` (il minimo ammesso da SciPy), `xtol = 1e-300`, `maxiter = 200` | — |
| Fallimenti (**B-B5**) | $f$ non calcolabile → `PRICE_UNAVAILABLE`; segni non opposti → `BRACKET_FAILED`; non convergente → `MAX_ITER` | — |

**Wrapper sulle quotazioni.** `implied_vol_baseline(method, option_type, price, forward, strike, maturity, discount)` usa la normalizzazione condivisa. Il dominio DV1 **non** è escluso (le baseline non hanno un ramo mancante) ed è segnalato con `in_dv1_domain`.

## Risultati dei test (2026-11-16): 554 passati

La prima esecuzione ha dato 8 fallimenti, tutti nel disegno dei test:

| Problema | Causa | Correzione |
|---|---|---|
| $U_1$ in double contro mp (3 casi) | Vicino all'ATM con $c$ piccolo l'argomento di $\Phi^{-1}$ è circa 1/2: $z$ perde precisione relativa (condizionamento) | Tolleranza basata sul condizionamento. Per il bracket conta solo il segno, che viene controllato |
| Iterate di Newton non monotone all'ATM (5 casi) | All'ATM $L_3=v_*$ esattamente; in double il seed può superarlo di pochi ulp (P3 I21) e il **primo** passo scende. La regola B-N1 lo permette | Il test controlla la monotonia dal secondo passo in poi, e che un primo passo in discesa parta già entro il rumore |

Inoltre, durante l'esplorazione, la mia prima stima del pavimento di rumore di Newton era incompleta. Mancava l'arrotondamento assoluto dei termini di eq. (5), che vicino a $c=1$ non si cancellano. Con quel termine l'errore resta entro 2.5 volte il pavimento.

**Misure** sui 131 punti del passo 5 (valori misurati, non giudicati):

| | Newton sul log-prezzo | Brent |
|---|---|---|
| Stati | 131 convergenti (28 `CONVERGED`, 103 `CONVERGED_NOISE`) | 131 `CONVERGED` |
| Iterazioni | mediana 4, massimo 20 (passi) | mediana 8, massimo 61 (valutazioni di $f$) |
| Errore / pavimento di rumore del proprio obiettivo | ≤ 2.51 | ≤ 2.65 |
| Errore relativo massimo | **1.9e-2**, a $c=1-10^{-14}$. Vicino alla saturazione il log-prezzo è piatto, quindi il problema è mal condizionato (scelta uniforme di CHS) | 1.5e-9, near-ATM con $v$ piccolo (DV8), come ThiopheneIV |
| Mappa $G$ e Prop. 6 in mp | $G$ = Newton sul log-prezzo (con `mp.diff`, entro 1e-60). Iterate da L3 crescenti e ≤ $v_*$ su 131 punti (controllo, non prova) | $U_1\ge v_*$ in mp su 131 punti (controllo, non prova) |

**Osservazione per il confronto futuro, nessun giudizio.** Sullo stesso input quasi saturo ($x=-10^{-4}$, $c=1-10^{-14}$):
- Newton sul log-prezzo ha errore 1.9e-2;
- Brent sul ramo $\ln(1-c)$ ha errore ≤ 1e-15.

La differenza viene dall'**obiettivo**, non dal metodo di ricerca. Un confronto equo deve dichiarare quale obiettivo usa ciascun metodo.

## Che cosa non è stato fatto

- Newton sul prezzo dal punto di flesso (CHS §3.1, Manaster–Koehler) e *Let's Be Rational* di Jäckel: previsti nella readiness §5, non richiesti oggi.
- Benchmark di velocità e confronto con ThiopheneIV: dopo le decisioni su Q4.
