# Dataset v2.1-draft: report dei controlli automatici

*Generato da `check_dataset_v2.py`. Impronta di `dataset_v2.json`: `f3d0a402baf6a8c921bba58224a601928d8d89dcc774373c84386de61a275abc`.*

## 1. Fonti

| Fonte | File | SHA-256 | Nelle impronte del progetto |
|---|---|---|---|
| LF2026 | `LF2026_ThiopheneIV__arXiv2605.22427v3.pdf` | `868e062e397c70af…` | sì |
| LF2026 | `thiophene_iv_mdpi.tex` | `400922c26df55f6b…` | sì |
| CHS2024 | `CHS2024_TighterIVBounds__arXiv2302.08758v2.pdf` | `8114dcbe6ccca479…` | sì |
| CHS2024 | `BSIV-Bounds.tex` | `7873274f37874a98…` | sì |

## 2. Struttura

- Versione: v2.1-draft; stato: DRAFT - not human-approved, not validated.
- Punti di rubrica per base: {'source': 113, 'deduction': 12, 'interpretation': 2, 'tool': 11}. Idoneità al pilota: {'include': 27, 'exclude': 2, 'include with caution': 1}.
- Domande: 30; per categoria: {'XP': 6, 'AS': 6, 'CI': 5, 'AM': 5, 'AB': 3, 'TL': 5}; per difficoltà: {'hard': 14, 'medium': 13, 'very hard': 3}.
- Esito: OK.

## 3. Ancore

Controllo principale: l'ancora compare sulla pagina dichiarata del PDF. Controllo secondario: l'ancora compare nelle righe LaTeX dichiarate (dopo aver tolto il markup).

| Domanda | Fonte | Pagina | Righe | Ancora | PDF | LaTeX |
|---|---|---|---|---|---|---|
| V2-XP01 | LF2026 | 20 | 1529–1533 | `the L3 seed first maps the observed price to` | ✅ | ✅ |
| V2-XP01 | LF2026 | 20 | 1539–1559 | `The final step is purely algebraic` | ✅ | ✅ |
| V2-XP01 | CHS2024 | 7 | 297–310 | `Second tighter lower bound` | ✅ | ✅ |
| V2-XP01 | CHS2024 | 2 | 106–109 | `the inverse is well-defined by` | ✅ | ✅ |
| V2-XP02 | LF2026 | 1 | 134–138 | `prove monotone convergence of Newton's method from their lower` | ✅ | ✅ |
| V2-XP02 | CHS2024 | 9 | 383–389 | `The iteration converges to the root` | ✅ | ✅ |
| V2-XP02 | CHS2024 | 10 | 390–398 | `strictly increasing and concave` | ✅ | ✅ |
| V2-XP02 | LF2026 | 6 | 582–588 | `On the lower-tail log-price branch` | ✅ | ✅ |
| V2-XP03 | LF2026 | 21 | 1631–1661 | `is log-concave in` | ✅ | ✅ |
| V2-XP03 | LF2026 | 21 | 1654–1657 | `standard Mills expansion` | ✅ | ✅ |
| V2-XP03 | LF2026 | 21 | 1629–1630 | `The proof requires two lemmas` | ✅ | ✅ |
| V2-XP03 | LF2026 | 23 | 1760–1772 | `The left inequality` | ✅ | ✅ |
| V2-XP03 | LF2026 | 21 | 1614–1617 | `prove the lower-bound property` | ✅ | ✅ |
| V2-XP03 | CHS2024 | 9 | 369–381 | `is a monotonically increasing function of` | ✅ | ✅ |
| V2-XP03 | CHS2024 | 10 | 390–398 | `strictly increasing and concave` | ✅ | ✅ |
| V2-XP04 | CHS2024 | 10 | 405–411 | `fast evaluation algorithm` | ✅ | ✅ |
| V2-XP04 | LF2026 | 4 | 357–362 | `is less accurate, but may still be satisfactory` | ✅ | ✅ |
| V2-XP04 | LF2026 | 19 | 1492–1514 | `The unpolished fast solver is where Apache Commons implementation is clearly better` | ✅ | ✅ |
| V2-XP05 | CHS2024 | 7 | 312–315 | `becomes exact when k = 0` | ✅ | ✅ |
| V2-XP05 | LF2026 | 20 | 1560–1576 | `At the ATM limit` | ✅ | ✅ |
| V2-XP06 | CHS2024 | 9 | 360–366 | `used the reciprocal log price` | ✅ | ✅ |
| V2-XP06 | CHS2024 | 9 | 360–366 | `we use it for all price ranges uniformly` | ✅ | ✅ |
| V2-XP06 | LF2026 | 2 | 239–243 | `the iteration is performed in logarithmic price` | ✅ | ✅ |
| V2-XP06 | LF2026 | 2 | 243–254 | `ThiopheneIV uses the smaller tail` | ✅ | ✅ |
| V2-XP06 | CHS2024 | 12 | 49–54 | `Let's be rational. Wilmott 2015` | ✅ | ✅ |
| V2-XP06 | LF2026 | 26 | 1999–2003 | `Let's Be Rational. Wilmott 2017, 2015, 40` | ✅ | ✅ |
| V2-AS01 | LF2026 | 23 | 1780–1793 | `The proof is entirely real-analytic` | ✅ | ✅ |
| V2-AS01 | LF2026 | 23 | 1780–1793 | `separate conditioning choice` | ✅ | ✅ |
| V2-AS01 | LF2026 | 23 | 1799–1844 | `This appendix records the complementary analogue` | ✅ | ✅ |
| V2-AS02 | LF2026 | 5 | 473–480 | `The real Black price is monotone in total` | ✅ | ✅ |
| V2-AS02 | LF2026 | 4 | 421–428 | `need not be monotone under` | ✅ | ✅ |
| V2-AS03 | LF2026 | 21 | 1654–1657 | `standard Mills expansion` | ✅ | ✅ |
| V2-AS03 | LF2026 | 24 | 1879–1883 | `The Mills expansion of the two complementary normal tails gives` | ✅ | ✅ |
| V2-AS03 | LF2026 | 23 | 1718–1778 | `standard Chebyshev error expansion` | ✅ | ✅ |
| V2-AS03 | LF2026 | 24 | 1898–1910 | `The bracket is positive` | ✅ | ✅ |
| V2-AS04 | CHS2024 | 7 | 297–310 | `Second tighter lower bound` | ✅ | ✅ |
| V2-AS04 | LF2026 | 6 | 568–571 | `The inverse normal CDF is evaluated by a` | ✅ | ✅ |
| V2-AS04 | LF2026 | 20 | 1534–1537 | `The denominator is positive on the admissible` | ✅ | ✅ |
| V2-AS04 | LF2026 | 16 | 1297–1323 | `outside the real-arithmetic convergence proof` | ✅ | ✅ |
| V2-AS05 | LF2026 | 16 | 1297–1306 | `The seed-repair fallback` | ✅ | ✅ |
| V2-AS05 | LF2026 | 16 | 1308–1323 | `The repair hierarchy is deliberately conservative` | ✅ | ✅ |
| V2-AS05 | LF2026 | 7 | 636–646 | `The tiny near-ATM guard is tested first` | ✅ | ✅ |
| V2-AS06 | LF2026 | 12 | 970–978 | `The engineering story is less clean` | ✅ | ✅ |
| V2-AS06 | LF2026 | 12 | 970–978 | `a candidate update is non-finite` | ✅ | ✅ |
| V2-AS06 | LF2026 | 15 | 1177–1185 | `The microscopic branch is deliberately narrower` | ✅ | ✅ |
| V2-AS06 | LF2026 | 20 | 1534–1537 | `The denominator is positive on the admissible` | ✅ | ✅ |
| V2-CI01 | LF2026 | 6 | 528–538 | `The common exponential factor` | ✅ | ✅ |
| V2-CI01 | LF2026 | 6 | 539–547 | `cost little more than a Newton` | ✅ | ✅ |
| V2-CI02 | CHS2024 | 3 | 130–151 | `is bounded between` | ✅ | ✅ |
| V2-CI03 | LF2026 | 9 | 763–790 | `Accuracy against rounded multiprecision Black reference prices and latency` | ✅ | ✅ |
| V2-CI03 | LF2026 | 9 | 744–758 | `Errors are measured in ulps of the reference total volatility` | ✅ | ✅ |
| V2-CI04 | LF2026 | 23 | 1799–1844 | `This appendix records the complementary analogue` | ✅ | ✅ |
| V2-CI04 | LF2026 | 7 | 595–607 | `records the corresponding` | ✅ | ✅ |
| V2-CI05 | CHS2024 | 11 | 438–439 | `openly available at` | ✅ | ✅ |
| V2-CI05 | LF2026 | 25 | 1970–1973 | `source code used to generate the benchmark` | ✅ | ✅ |
| V2-AM01 | LF2026 | 14 | 1114–1127 | `near-ATM small-price seed branch` | ✅ | ✅ |
| V2-AM01 | LF2026 | 7 | 636–646 | `The tiny near-ATM guard is tested first` | ✅ | ✅ |
| V2-AM01 | LF2026 | 15 | 1177–1179 | `ordinary near-ATM small-price seed` | ✅ | ✅ |
| V2-AM01 | LF2026 | 16 | 1308–1312 | `For a very small near-ATM` | ✅ | ✅ |
| V2-AM02 | LF2026 | 9 | 763–790 | `Accuracy against rounded multiprecision Black reference prices and latency` | ✅ | ✅ |
| V2-AM02 | LF2026 | 19 | 1492–1512 | `using different implementations of` | ✅ | ✅ |
| V2-AM03 | LF2026 | 20 | 1529–1533 | `the L3 seed first maps the observed price to` | ✅ | ✅ |
| V2-AM03 | LF2026 | 20 | 1560–1576 | `At the ATM limit` | ✅ | ✅ |
| V2-AM03 | LF2026 | 20 | 1534–1537 | `The denominator is positive on the admissible` | ✅ | ✅ |
| V2-AM04 | LF2026 | 6 | 568–571 | `The inverse normal CDF is evaluated by a` | ✅ | ✅ |
| V2-AM04 | LF2026 | 20 | 1534–1537 | `The denominator is positive on the admissible` | ✅ | ✅ |
| V2-AM05 | LF2026 | 3 | 324–332 | `is bounded and positive for all` | ✅ | ✅ |
| V2-AM05 | LF2026 | 3 | 257–268 | `the log-price admits the representation` | ✅ | ✅ |
| V2-AM05 | CHS2024 | 2 | 106–106 | `unique inflection point` | ✅ | ✅ |
| V2-AB01 | LF2026 | 11 | 839–846 | `Fixed-x convergence slices` | ✅ | ✅ |
| V2-AB01 | LF2026 | 11 | figura | `x=−0.5` | ✅ | n.a. (testo della figura) |
| V2-AB01 | LF2026 | 11 | figura | `x=−8` | ✅ | n.a. (testo della figura) |
| V2-AB01 | LF2026 | 11 | figura | `Euler–Chebyshev 3` | ✅ | n.a. (testo della figura) |
| V2-AB02 | LF2026 | 9 | 763–790 | `Accuracy against rounded multiprecision Black reference prices and latency` | ✅ | ✅ |
| V2-AB03 | LF2026 | 15 | 1214–1232 | `There are three exits` | ✅ | ✅ |
| V2-TL01 | LF2026 | 1 | 127–128 | `in-the-money prices can lose time value before the solver is called` | ✅ | ✅ |
| V2-TL01 | LF2026 | 2 | 223–226 | `This normalisation removes intrinsic value before inversion` | ✅ | ✅ |
| V2-TL02 | LF2026 | 1 | 127–128 | `in-the-money prices can lose time value before the solver is called` | ✅ | ✅ |
| V2-TL02 | LF2026 | 2 | 191–201 | `The corresponding OTM value is obtained by put` | ✅ | ✅ |
| V2-TL03 | LF2026 | 15 | 1177–1185 | `The microscopic branch is deliberately narrower` | ✅ | ✅ |
| V2-TL04 | LF2026 | 14 | 1128–1145 | `the normalised vega is only` | ✅ | ✅ |
| V2-TL04 | LF2026 | 14 | 1140–1145 | `unavoidable conditioning` | ✅ | ✅ |
| V2-TL04 | LF2026 | 2 | 244–254 | `ThiopheneIV uses the smaller tail` | ✅ | ✅ |
| V2-TL05 | LF2026 | 14 | 1114–1127 | `near-ATM small-price seed branch` | ✅ | ✅ |
| V2-TL05 | LF2026 | 7 | 636–646 | `The tiny near-ATM guard is tested first` | ✅ | ✅ |

- Ancore: 85; fallite sul PDF: **0**; avvisi sul LaTeX: 0.

## 4. La risposta compare nella domanda?

- Chiavi controllate: 66; trovate nella domanda: nessuna.

## 5. Riuso delle domande del run 1

Domande del run 1 lette: 15. Somiglianza testuale (difflib) di ogni domanda v2 con la più vicina del run 1; soglia di segnalazione 0.60.

| Domanda v2 | Più vicina (run 1) | Somiglianza |
|---|---|---|
| V2-XP01 | Q12 | 0.28 |
| V2-XP02 | Q5 | 0.31 |
| V2-XP03 | Q5 | 0.32 |
| V2-XP04 | Q3 | 0.29 |
| V2-XP05 | Q5 | 0.30 |
| V2-XP06 | Q15 | 0.28 |
| V2-AS01 | Q9 | 0.43 |
| V2-AS02 | Q10 | 0.36 |
| V2-AS03 | Q9 | 0.41 |
| V2-AS04 | Q10 | 0.49 |
| V2-AS05 | Q10 | 0.38 |
| V2-AS06 | Q13 | 0.33 |
| V2-CI01 | Q15 | 0.33 |
| V2-CI02 | Q10 | 0.48 |
| V2-CI03 | Q4 | 0.32 |
| V2-CI04 | Q9 | 0.41 |
| V2-CI05 | Q15 | 0.38 |
| V2-AM01 | Q1 | 0.36 |
| V2-AM02 | Q9 | 0.32 |
| V2-AM03 | Q6 | 0.38 |
| V2-AM04 | Q13 | 0.42 |
| V2-AM05 | Q2 | 0.33 |
| V2-AB01 | Q9 | 0.35 |
| V2-AB02 | Q8 | 0.39 |
| V2-AB03 | Q12 | 0.51 |
| V2-TL01 | Q2 | 0.25 |
| V2-TL02 | Q10 | 0.39 |
| V2-TL03 | Q12 | 0.30 |
| V2-TL04 | Q12 | 0.26 |
| V2-TL05 | Q12 | 0.28 |

## 6. Strumento T1: le chiamate attese riproducono gli output attesi?

| Domanda | Argomenti | Esito | Stato | sigma attesa | sigma ottenuta | Altri campi |
|---|---|---|---|---|---|---|
| V2-TL01 | `['call', 40.00000023021227, 100.0, 60.0, 0.25, 1.0]` | OK ✅ | OK | 0.1999999999097185 | 0.1999999999097185 ✅ | ✅ |
| V2-TL01 | `['put', 2.3021227536038096e-07, 100.0, 60.0, 0.25, 1.0]` | OK ✅ | OK | 0.2 | 0.2 ✅ | ✅ |
| V2-TL02 | `['put', 97.0, 100.0, 200.0, 0.01, 0.97]` | NOT_INVERTIBLE ✅ | BELOW_INTRINSIC | None | nan ✅ | ✅ |
| V2-TL03 | `['put', 5e-05, 100.0, 100.0, 1.0, 1.0]` | OUT_OF_SCOPE ✅ | OUT_OF_SCOPE_MICRO_ATM | None | nan ✅ | ✅ |
| V2-TL04 | `['call', 99.9997898458975, 100.0, 100.01, 10.0, 1.0]` | OK ✅ | OK | 2.9999999999991016 | 2.9999999999991016 ✅ | ✅ |
| V2-TL05 | `['call', 0.04196019744216118, 100.0, 100.5, 0.01, 1.0]` | OK ✅ | OK | 0.05000000000000019 | 0.05000000000000019 ✅ | ✅ |

- Chiamate fallite: **0**.

## 7. Separazione del pacchetto per gli agenti

- Esito: OK, nessun frammento delle risposte, nessuna sigma attesa, nessun ID interno nel pacchetto.
- Solo informazione (suggerimenti incrociati tra domande): chiave 'log-concav' di V2-XP02 compare nella domanda V2-XP03; chiave 'clamp' di V2-AS04 compare nella domanda V2-AM04; chiave 'Bachelier' di V2-AS06 compare nella domanda V2-AB03.
- I nomi degli esiti dello strumento (es. `BELOW_INTRINSIC`) sono volutamente nella documentazione dello strumento.

## 8. Domande che richiedono verifica umana

Tutte le risposte di riferimento sono DRAFT e vanno riviste sul PDF. Questa tabella elenca le verifiche **mirate**: problemi trovati dai controlli e punti segnalati nel dataset come deduzioni o interpretazioni AI.

| Domanda | ID agente | Motivi |
|---|---|---|
| V2-AM05 | D11 | Confermare le deduzioni su erfcx e sul segno degli argomenti (algebra elementare). |
| V2-AS03 | D15 | Decidere la caratterizzazione (incomplete / complete a meno di risultati standard); confermare la derivazione AI delle due espansioni. |
| V2-AS05 | D26 | Decidere se il testo di App. B.2 sia ambiguo o univoco (analisi di raggiungibilità nella scheda). |
| V2-TL04 | D19 | Confermare la stima d'ordine (non più necessaria per il punteggio pieno). |
| V2-XP03 | D03 | Confermare le due deduzioni (equivalenza; ruoli diversi della concavità per Newton e Chebyshev). |

- Domande con verifica mirata: **5** su 30.

