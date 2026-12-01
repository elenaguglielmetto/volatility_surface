# Benchmark T1: accuratezza, robustezza e tempi

*Generato da `t1_system/bench/run_bench.py` il 2026-11-22 12:38. 77564 casi (su 81880 grezzi, filtri di LF2026 App. A.1). Ambiente: Python 3.14.6, macOS-26.2-arm64-arm-64bit-Mach-O.*

Criteri: **C1** E_iv <= 16 eps max(1, kappa_c); **C2** E_iv <= 1e-10. Errori contro v* (inversa esatta del prezzo double); 'E_ref' = ulp contro la volatilità generatrice (metrica di LF2026 Table 4, include l'arrotondamento dell'input). Tempi: Python, µs per chiamata, migliore di 3 ripetizioni; NON confrontabili con le latenze del paper.

## CLY-20 (1600 casi; fonte: LF2026 App. A.1)

| Solver | C1 | C2 | max ulp (v*) | p99 ulp | mediana ulp | max E_ref ulp | max R_back | stati non OK | µs/chiamata |
|---|---|---|---|---|---|---|---|---|---|
| production | 100.00% | 100.00% | 2.94 | 1.8 | 0.0633 | 3 | 1.8e-14 | — | 18.64 |
| thiophene_core | 95.06% | 100.00% | 75.9 | 37.1 | 4.96 | 76 | 5.24e-14 | — | 13.43 |
| thiophene_plus | 100.00% | 100.00% | 2.94 | 1.8 | 0.0633 | 3 | 1.8e-14 | — | 15.57 |
| lbr | 100.00% | 100.00% | 3.12 | 2.03 | 0.128 | 3 | 1.48e-14 | — | 1.07 |
| newton_log | 97.31% | 100.00% | 62.9 | 32 | 3.97 | 63 | 5.82e-14 | — | 6.84 |
| brent | 99.25% | 100.00% | 59.3 | 22.7 | 2.95 | 59 | 5.61e-14 | — | 26.38 |

## CLY-3D (51323 casi; fonte: LF2026 App. A.1)

| Solver | C1 | C2 | max ulp (v*) | p99 ulp | mediana ulp | max E_ref ulp | max R_back | stati non OK | µs/chiamata |
|---|---|---|---|---|---|---|---|---|---|
| production | 100.00% | 100.00% | 7.26 | 2.2 | 0.0351 | 7 | 1.79e-14 | — | 18.69 |
| thiophene_core | 99.42% | 100.00% | 512 | 16.1 | 1 | 512 | 4.68e-13 | — | 13.54 |
| thiophene_plus | 100.00% | 100.00% | 7.26 | 2.2 | 0.0351 | 7 | 1.79e-14 | — | 15.64 |
| lbr | 100.00% | 100.00% | 8.32 | 2.24 | 0.0773 | 8 | 1.87e-14 | — | 1.07 |
| newton_log | 99.49% | 100.00% | 790 | 14.4 | 1 | 790 | 4.15e-13 | — | 6.61 |
| brent | 99.75% | 100.00% | 282 | 10.2 | 1 | 282 | 5.21e-13 | — | 24.41 |

## CLY-80 (1600 casi; fonte: LF2026 App. A.1)

| Solver | C1 | C2 | max ulp (v*) | p99 ulp | mediana ulp | max E_ref ulp | max R_back | stati non OK | µs/chiamata |
|---|---|---|---|---|---|---|---|---|---|
| production | 100.00% | 100.00% | 4.34 | 2.68 | 0.0739 | 4 | 5.74e-15 | — | 18.25 |
| thiophene_core | 100.00% | 100.00% | 15.8 | 7.17 | 1.01 | 16 | 1.74e-14 | — | 13.19 |
| thiophene_plus | 100.00% | 100.00% | 4.34 | 2.68 | 0.0739 | 4 | 5.74e-15 | — | 15.21 |
| lbr | 100.00% | 100.00% | 5.18 | 3.01 | 0.17 | 5 | 1.55e-14 | — | 1.06 |
| newton_log | 99.94% | 100.00% | 17.8 | 9.03 | 1 | 18 | 1.55e-14 | — | 6.53 |
| brent | 100.00% | 100.00% | 13.8 | 5.7 | 1 | 14 | 3.09e-14 | — | 24.02 |

## Corners-nearATM (38 casi; fonte: LF2026 App. A.1 (solo griglia near-ATM; parziale))

| Solver | C1 | C2 | max ulp (v*) | p99 ulp | mediana ulp | max E_ref ulp | max R_back | stati non OK | µs/chiamata |
|---|---|---|---|---|---|---|---|---|---|
| production | 100.00% | 100.00% | 0.997 | 0.997 | 0.00068 | 1 | 3.09e-14 | — | 18.13 |
| thiophene_core | 18.42% | 100.00% | 640 | 595 | 40 | 640 | 3.87e-11 | — | 13.0 |
| thiophene_plus | 100.00% | 100.00% | 0.997 | 0.997 | 0.00068 | 1 | 3.09e-14 | — | 15.13 |
| lbr | 100.00% | 100.00% | 4.06 | 2.96 | 0.000966 | 4 | 4.3e-14 | — | 1.11 |
| newton_log | 21.05% | 100.00% | 1.03e+03 | 860 | 65.5 | 1.03e+03 | 2.57e-11 | — | 6.42 |
| brent | 31.58% | 100.00% | 444 | 401 | 45 | 444 | 1.18e-11 | — | 29.85 |

## EXTRA-ATM (25 casi; fonte: aggiuntivo (non LF2026))

| Solver | C1 | C2 | max ulp (v*) | p99 ulp | mediana ulp | max E_ref ulp | max R_back | stati non OK | µs/chiamata |
|---|---|---|---|---|---|---|---|---|---|
| production | 100.00% | 100.00% | 3.76 | 3.45 | 0.831 | 1.43e+03 | 4.6e-16 | — | 17.39 |
| thiophene_core | 40.00% | 100.00% | 8.68e+04 | 8.68e+04 | 239 | 8.68e+04 | 1.18e-11 | — | 12.74 |
| thiophene_plus | 100.00% | 100.00% | 3.76 | 3.45 | 0.831 | 1.43e+03 | 4.6e-16 | — | 14.47 |
| lbr | 100.00% | 100.00% | 1.33 | 1.31 | 0.57 | 1.43e+03 | 2e-16 | — | 0.84 |
| newton_log | 32.00% | 100.00% | 4.81e+05 | 4.29e+05 | 139 | 4.81e+05 | 8.15e-11 | — | 4.22 |
| brent | 36.00% | 100.00% | 2.54e+05 | 2.03e+05 | 152 | 2.54e+05 | 4.31e-11 | — | 27.18 |

## EXTRA-CLY3D-tail (9131 casi; fonte: aggiuntivo: casi CLY-3D sotto il filtro di prezzo 1e-20 di LF2026)

| Solver | C1 | C2 | max ulp (v*) | p99 ulp | mediana ulp | max E_ref ulp | max R_back | stati non OK | µs/chiamata |
|---|---|---|---|---|---|---|---|---|---|
| production | 100.00% | 100.00% | 3 | 1 | 0.000973 | 3 | 6.36e-13 | — | 18.38 |
| thiophene_core | 99.96% | 100.00% | 40 | 4 | 0.999 | 40 | 2.56e-12 | — | 13.23 |
| thiophene_plus | 100.00% | 100.00% | 3 | 1 | 0.000973 | 3 | 6.36e-13 | — | 15.47 |
| lbr | 99.99% | 99.99% | 2 | 1 | 0.00137 | 2 | 2.99e-13 | {'FAILED': 1} | 1.12 |
| newton_log | 99.98% | 100.00% | 37 | 3 | 0.998 | 37 | 2.37e-12 | — | 5.88 |
| brent | 99.99% | 100.00% | 55 | 4 | 0.999 | 55 | 1.28e-12 | — | 23.47 |

## EXTRA-deepOTM (4 casi; fonte: aggiuntivo (non LF2026))

| Solver | C1 | C2 | max ulp (v*) | p99 ulp | mediana ulp | max E_ref ulp | max R_back | stati non OK | µs/chiamata |
|---|---|---|---|---|---|---|---|---|---|
| production | 100.00% | 100.00% | 2 | 1.94 | 0.0125 | 2 | 4.32e-14 | — | 18.32 |
| thiophene_core | 100.00% | 100.00% | 2 | 1.97 | 0.489 | 2 | 4.32e-14 | — | 13.21 |
| thiophene_plus | 100.00% | 100.00% | 2 | 1.94 | 0.0125 | 2 | 4.32e-14 | — | 15.27 |
| lbr | 100.00% | 100.00% | 3 | 2.93 | 0.262 | 3 | 6.96e-14 | — | 1.1 |
| newton_log | 100.00% | 100.00% | 0.0234 | 0.0228 | 0.00105 | 0 | 1.01e-16 | — | 5.69 |
| brent | 100.00% | 100.00% | 2 | 1.94 | 0.0125 | 2 | 4.32e-14 | — | 20.4 |

## EXTRA-microATM (12 casi; fonte: aggiuntivo (dominio microscopico, LF2026 App. B.1))

| Solver | C1 | C2 | max ulp (v*) | p99 ulp | mediana ulp | max E_ref ulp | max R_back | stati non OK | µs/chiamata |
|---|---|---|---|---|---|---|---|---|---|
| production | 100.00% | 100.00% | 0.787 | 0.784 | 0.476 | 1 | 1.63e-16 | — | 7.85 |
| thiophene_core | 100.00% | 100.00% | 0.787 | 0.784 | 0.476 | 1 | 1.63e-16 | — | 4.38 |
| thiophene_plus | 100.00% | 100.00% | 1.48 | 1.45 | 0.254 | 1 | 2.62e-16 | — | 6.33 |
| lbr | 100.00% | 100.00% | 1.76 | 1.73 | 0.736 | 2 | 3.73e-16 | — | 0.95 |
| newton_log | 0.00% | 16.67% | 2.21e+09 | 2.15e+09 | 2.32e+07 | 2.21e+09 | 1.59e-06 | — | 6.25 |
| brent | 0.00% | 16.67% | 2.79e+09 | 2.54e+09 | 1.43e+07 | 2.79e+09 | 5.77e-07 | — | 54.61 |

## EXTRA-saturation (40 casi; fonte: aggiuntivo (non LF2026))

| Solver | C1 | C2 | max ulp (v*) | p99 ulp | mediana ulp | max E_ref ulp | max R_back | stati non OK | µs/chiamata |
|---|---|---|---|---|---|---|---|---|---|
| production | 100.00% | 100.00% | 1.39e+04 | 8.49e+03 | 0.444 | 7.59e+12 | 1.65e-17 | — | 16.45 |
| thiophene_core | 100.00% | 100.00% | 1.39e+04 | 8.49e+03 | 0.444 | 7.59e+12 | 1.65e-17 | — | 12.52 |
| thiophene_plus | 100.00% | 100.00% | 1.39e+04 | 8.49e+03 | 0.444 | 7.59e+12 | 1.65e-17 | — | 12.9 |
| lbr | 100.00% | 70.00% | 3.98e+12 | 3.69e+12 | 2.4e+04 | 3.61e+12 | 6.76e-17 | — | 1.05 |
| newton_log | 65.00% | 50.00% | 1.17e+14 | 7.92e+13 | 1.74e+05 | 1.16e+14 | 5.76e-15 | {'PRICE_UNAVAILABLE': 5, 'NONFINITE_STEP': 2} | 5.51 |
| brent | 100.00% | 100.00% | 1.39e+04 | 8.49e+03 | 0.432 | 7.59e+12 | 3.17e-17 | — | 15.51 |

## EXTRA-shortT (39 casi; fonte: aggiuntivo (non LF2026))

| Solver | C1 | C2 | max ulp (v*) | p99 ulp | mediana ulp | max E_ref ulp | max R_back | stati non OK | µs/chiamata |
|---|---|---|---|---|---|---|---|---|---|
| production | 100.00% | 100.00% | 1.31 | 1.29 | 0.0146 | 1 | 8.56e-16 | — | 17.84 |
| thiophene_core | 7.69% | 100.00% | 2.91e+03 | 2.85e+03 | 167 | 2.91e+03 | 8.17e-12 | — | 12.98 |
| thiophene_plus | 100.00% | 100.00% | 1.31 | 1.29 | 0.0146 | 1 | 8.56e-16 | — | 15.0 |
| lbr | 100.00% | 100.00% | 2.9 | 2.56 | 0.307 | 3 | 1.06e-13 | — | 1.09 |
| newton_log | 12.82% | 100.00% | 1.6e+03 | 1.58e+03 | 196 | 1.6e+03 | 1.14e-11 | — | 6.52 |
| brent | 17.95% | 100.00% | 1.67e+03 | 1.57e+03 | 67.2 | 1.67e+03 | 1.04e-11 | — | 30.73 |

## HighVol (149 casi; fonte: LF2026 App. A.1)

| Solver | C1 | C2 | max ulp (v*) | p99 ulp | mediana ulp | max E_ref ulp | max R_back | stati non OK | µs/chiamata |
|---|---|---|---|---|---|---|---|---|---|
| production | 100.00% | 100.00% | 1.87 | 1.56 | 0.0677 | 2 | 3.94e-15 | — | 17.67 |
| thiophene_core | 100.00% | 100.00% | 2.08 | 2 | 0.345 | 2 | 1.15e-14 | — | 13.3 |
| thiophene_plus | 100.00% | 100.00% | 1.87 | 1.56 | 0.0677 | 2 | 3.94e-15 | — | 14.92 |
| lbr | 100.00% | 100.00% | 1.62 | 1.36 | 0.0862 | 2 | 7.03e-15 | — | 1.05 |
| newton_log | 100.00% | 100.00% | 7.39 | 4.28 | 0.895 | 7 | 3.99e-15 | — | 6.56 |
| brent | 100.00% | 100.00% | 2.07 | 2.04 | 0.394 | 2 | 7.15e-15 | — | 22.74 |

## Jackel (5182 casi; fonte: LF2026 App. A.1)

| Solver | C1 | C2 | max ulp (v*) | p99 ulp | mediana ulp | max E_ref ulp | max R_back | stati non OK | µs/chiamata |
|---|---|---|---|---|---|---|---|---|---|
| production | 100.00% | 100.00% | 6.44 | 2.35 | 0.122 | 7 | 3.76e-13 | — | 17.92 |
| thiophene_core | 99.59% | 100.00% | 228 | 11 | 0.987 | 228 | 5.32e-13 | — | 13.19 |
| thiophene_plus | 100.00% | 100.00% | 6.44 | 2.35 | 0.122 | 7 | 3.76e-13 | — | 14.81 |
| lbr | 100.00% | 100.00% | 8.45 | 2.95 | 0.263 | 13 | 2.18e-13 | — | 1.05 |
| newton_log | 99.73% | 100.00% | 174 | 46.1 | 1.02 | 174 | 8.24e-13 | — | 6.48 |
| brent | 99.69% | 100.00% | 116 | 8.22 | 0.985 | 116 | 1.76e-12 | — | 22.95 |

## Market (7151 casi; fonte: LF2026 App. A.1)

| Solver | C1 | C2 | max ulp (v*) | p99 ulp | mediana ulp | max E_ref ulp | max R_back | stati non OK | µs/chiamata |
|---|---|---|---|---|---|---|---|---|---|
| production | 100.00% | 100.00% | 6.77 | 3.49 | 0.309 | 7 | 1.07e-12 | — | 18.23 |
| thiophene_core | 93.08% | 100.00% | 786 | 63.8 | 3.49 | 786 | 1.43e-12 | — | 13.33 |
| thiophene_plus | 100.00% | 100.00% | 6.77 | 3.49 | 0.309 | 7 | 1.07e-12 | — | 15.18 |
| lbr | 100.00% | 100.00% | 6.11 | 3.44 | 0.687 | 6 | 2.51e-13 | — | 1.01 |
| newton_log | 95.01% | 100.00% | 1.16e+03 | 54.5 | 3.86 | 1.16e+03 | 1.53e-12 | — | 6.51 |
| brent | 97.61% | 100.00% | 625 | 37.4 | 2.42 | 625 | 1.2e-12 | — | 24.58 |

## Stress (1270 casi; fonte: LF2026 App. A.1)

| Solver | C1 | C2 | max ulp (v*) | p99 ulp | mediana ulp | max E_ref ulp | max R_back | stati non OK | µs/chiamata |
|---|---|---|---|---|---|---|---|---|---|
| production | 100.00% | 100.00% | 17 | 3.12 | 0.0551 | 17 | 3.46e-12 | — | 19.02 |
| thiophene_core | 81.57% | 100.00% | 602 | 204 | 3 | 602 | 1.28e-11 | — | 13.89 |
| thiophene_plus | 100.00% | 100.00% | 17 | 3.12 | 0.0551 | 17 | 3.46e-12 | — | 15.82 |
| lbr | 100.00% | 100.00% | 4.42 | 2.3 | 0.163 | 5 | 2.27e-13 | — | 1.11 |
| newton_log | 82.99% | 100.00% | 909 | 208 | 3.02 | 909 | 3.25e-11 | — | 6.73 |
| brent | 87.72% | 100.00% | 355 | 146 | 2.14 | 355 | 2.4e-11 | — | 26.52 |
