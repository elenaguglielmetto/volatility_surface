# Benchmark sintetico T2

*Generato da `t2_grid/bench/run_bench.py` il 2026-12-03T20:23:34+00:00; t2_grid 1.0.0 (2026-12-02); motore T1 t1_system 1.2.0 (2026-11-22); semi [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]; 50.0 s. Solo dati sintetici: superfici SSVI di GJ2014 con condizioni di non arbitraggio verificate sull'intervallo usato (`surface_conditions`).*

## E1 — Forward dalla put–call parity: errore |F/F_vero - 1| in punti base (mediana / p95 / max)

**base (semi-spread 0.5%, tick 0.05)**

| Metodo | coppie | mediana | p95 | max |
|---|---|---|---|---|
| median_near_atm | 6 | 0.007 | 0.018 | 0.024 |
| median_near_atm | 12 | 0.006 | 0.015 | 0.018 |
| median_near_atm | tutte | 0.001 | 0.003 | 0.003 |
| wls_spread | 6 | 0.008 | 0.018 | 0.023 |
| wls_spread | 12 | 0.005 | 0.010 | 0.018 |
| wls_spread | tutte | 0.001 | 0.003 | 0.004 |
| ols_regression | 6 | 0.008 | 0.016 | 0.026 |
| ols_regression | 12 | 0.004 | 0.010 | 0.018 |
| ols_regression | tutte | 0.002 | 0.003 | 0.004 |
| interval | tutte (intervalli) | 0.007 | 0.013 | 0.020 |
| interval_consensus | tutte (intervalli) | 0.007 | 0.013 | 0.020 |
| interval_trimmed | tutte (intervalli) | 0.004 | 0.010 | 0.011 |

**spread larghi (2%)**

| Metodo | coppie | mediana | p95 | max |
|---|---|---|---|---|
| median_near_atm | 6 | 0.009 | 0.018 | 0.022 |
| median_near_atm | 12 | 0.005 | 0.014 | 0.016 |
| median_near_atm | tutte | 0.001 | 0.003 | 0.004 |
| wls_spread | 6 | 0.009 | 0.017 | 0.018 |
| wls_spread | 12 | 0.004 | 0.012 | 0.014 |
| wls_spread | tutte | 0.001 | 0.003 | 0.004 |
| ols_regression | 6 | 0.009 | 0.017 | 0.020 |
| ols_regression | 12 | 0.004 | 0.012 | 0.013 |
| ols_regression | tutte | 0.001 | 0.004 | 0.005 |
| interval | tutte (intervalli) | 0.008 | 0.019 | 0.019 |
| interval_consensus | tutte (intervalli) | 0.008 | 0.019 | 0.019 |
| interval_trimmed | tutte (intervalli) | 0.010 | 0.019 | 0.020 |

**20% quotazioni mancanti**

| Metodo | coppie | mediana | p95 | max |
|---|---|---|---|---|
| median_near_atm | 6 | 0.006 | 0.020 | 0.029 |
| median_near_atm | 12 | 0.006 | 0.016 | 0.025 |
| median_near_atm | tutte | 0.001 | 0.004 | 0.005 |
| wls_spread | 6 | 0.007 | 0.018 | 0.025 |
| wls_spread | 12 | 0.005 | 0.014 | 0.021 |
| wls_spread | tutte | 0.002 | 0.004 | 0.007 |
| ols_regression | 6 | 0.006 | 0.018 | 0.029 |
| ols_regression | 12 | 0.005 | 0.014 | 0.020 |
| ols_regression | tutte | 0.002 | 0.004 | 0.009 |
| interval | tutte (intervalli) | 0.008 | 0.020 | 0.031 |
| interval_consensus | tutte (intervalli) | 0.008 | 0.020 | 0.031 |
| interval_trimmed | tutte (intervalli) | 0.005 | 0.015 | 0.025 |

**medie non centrate (vero uniforme nello spread)**

| Metodo | coppie | mediana | p95 | max |
|---|---|---|---|---|
| median_near_atm | 6 | 0.191 | 0.932 | 1.496 |
| median_near_atm | 12 | 0.141 | 0.684 | 1.020 |
| median_near_atm | tutte | 0.098 | 0.278 | 0.460 |
| wls_spread | 6 | 0.178 | 0.816 | 1.137 |
| wls_spread | 12 | 0.114 | 0.515 | 0.795 |
| wls_spread | tutte | 0.051 | 0.153 | 0.244 |
| ols_regression | 6 | 0.194 | 0.835 | 1.251 |
| ols_regression | 12 | 0.127 | 0.521 | 0.817 |
| ols_regression | tutte | 0.090 | 0.204 | 0.289 |
| interval | tutte (intervalli) | 0.027 | 0.076 | 0.150 |
| interval_consensus | tutte (intervalli) | 0.027 | 0.076 | 0.150 |
| interval_trimmed | tutte (intervalli) | 0.041 | 0.121 | 0.189 |

**medie non centrate + spread 2%**

| Metodo | coppie | mediana | p95 | max |
|---|---|---|---|---|
| median_near_atm | 6 | 0.818 | 3.737 | 6.021 |
| median_near_atm | 12 | 0.584 | 2.646 | 4.075 |
| median_near_atm | tutte | 0.401 | 1.168 | 1.832 |
| wls_spread | 6 | 0.736 | 3.297 | 4.543 |
| wls_spread | 12 | 0.467 | 2.080 | 3.177 |
| wls_spread | tutte | 0.203 | 0.618 | 0.974 |
| ols_regression | 6 | 0.788 | 3.193 | 4.378 |
| ols_regression | 12 | 0.501 | 2.033 | 3.081 |
| ols_regression | tutte | 0.360 | 0.812 | 1.156 |
| interval | tutte (intervalli) | 0.079 | 0.265 | 0.501 |
| interval_consensus | tutte (intervalli) | 0.079 | 0.265 | 0.501 |
| interval_trimmed | tutte (intervalli) | 0.168 | 0.518 | 0.829 |

**coppia anomala vicino ATM**

| Metodo | coppie | mediana | p95 | max |
|---|---|---|---|---|
| median_near_atm | 6 | 0.006 | 0.017 | 0.020 |
| median_near_atm | 12 | 0.007 | 0.011 | 0.020 |
| median_near_atm | tutte | 0.001 | 0.003 | 0.003 |
| wls_spread | 6 | 0.523 | 0.533 | 0.542 |
| wls_spread | 12 | 0.264 | 0.273 | 0.274 |
| wls_spread | tutte | 0.025 | 0.043 | 0.043 |
| ols_regression | 6 | 0.544 | 0.569 | 0.570 |
| ols_regression | 12 | 0.264 | 0.272 | 0.273 |
| ols_regression | tutte | 0.014 | 0.027 | 0.028 |
| interval | tutte (intervalli) | 1.484 | 1.526 | 1.526 |
| interval_consensus | tutte (intervalli) | 1.481 | 1.520 | 1.526 |
| interval_trimmed | tutte (intervalli) | 0.005 | 0.011 | 0.017 |

**Effetto di un errore sul forward sulla IV (ricalcolo con il motore T1)**

| giorni | k | errore forward (bp) | variazione IV |
|---|---|---|---|
| 7 | -0.1 | 0.5 | 1.50e-04 |
| 7 | -0.1 | 1.0 | 3.00e-04 |
| 7 | -0.1 | 5.0 | 1.50e-03 |
| 7 | 0.0 | 0.5 | -4.57e-04 |
| 7 | 0.0 | 1.0 | -9.15e-04 |
| 7 | 0.0 | 5.0 | -4.61e-03 |
| 7 | 0.03 | 0.5 | -1.65e-04 |
| 7 | 0.03 | 1.0 | -3.30e-04 |
| 7 | 0.03 | 5.0 | -1.65e-03 |
| 30 | -0.1 | 0.5 | 9.72e-05 |
| 30 | -0.1 | 1.0 | 1.94e-04 |
| 30 | -0.1 | 5.0 | 9.71e-04 |
| 30 | 0.0 | 0.5 | -2.23e-04 |
| 30 | 0.0 | 1.0 | -4.46e-04 |
| 30 | 0.0 | 5.0 | -2.24e-03 |
| 30 | 0.03 | 0.5 | -1.29e-04 |
| 30 | 0.03 | 1.0 | -2.58e-04 |
| 30 | 0.03 | 5.0 | -1.29e-03 |
| 90 | -0.1 | 0.5 | 6.75e-05 |
| 90 | -0.1 | 1.0 | 1.35e-04 |
| 90 | -0.1 | 5.0 | 6.75e-04 |
| 90 | 0.0 | 0.5 | -1.30e-04 |
| 90 | 0.0 | 1.0 | -2.61e-04 |
| 90 | 0.0 | 5.0 | -1.31e-03 |
| 90 | 0.03 | 0.5 | -9.39e-05 |
| 90 | 0.03 | 1.0 | -1.88e-04 |
| 90 | 0.03 | 5.0 | -9.40e-04 |

## E2 — Interpolazione in k su smile esatte: errore massimo tra i nodi e violazioni butterfly (Cousot) dell'interpolante

| superficie | scadenza | passo strike | metodo | strike | errore max | errore mediano | butterfly | spread |
|---|---|---|---|---|---|---|---|---|
| ssvi_power | 7d | 5 | linear_iv | 202 | 9.1e-06 | 9.6e-07 | 0 | 0 |
| ssvi_power | 7d | 5 | pchip_price | 202 | 8.6e-07 | 1.7e-09 | 0 | 0 |
| ssvi_power | 7d | 5 | linear_w | 202 | 1.0e-05 | 1.4e-07 | 0 | 0 |
| ssvi_power | 7d | 5 | cubic_iv | 202 | 7.9e-07 | 4.5e-12 | 0 | 0 |
| ssvi_power | 7d | 5 | linear_iv_delta | 202 | 6.2e-06 | 3.1e-06 | 0 | 0 |
| ssvi_power | 7d | 5 | linear_w_delta | 202 | 9.3e-06 | 3.6e-06 | 0 | 0 |
| ssvi_power | 7d | 25 | linear_iv | 41 | 2.2e-04 | 2.3e-05 | 0 | 0 |
| ssvi_power | 7d | 25 | pchip_price | 41 | 1.3e-04 | 1.3e-06 | 0 | 0 |
| ssvi_power | 7d | 25 | linear_w | 41 | 2.6e-04 | 3.4e-06 | 0 | 0 |
| ssvi_power | 7d | 25 | cubic_iv | 41 | 2.1e-05 | 1.5e-08 | 0 | 0 |
| ssvi_power | 7d | 25 | linear_iv_delta | 41 | 1.5e-04 | 7.7e-05 | 0 | 0 |
| ssvi_power | 7d | 25 | linear_w_delta | 41 | 2.3e-04 | 9.1e-05 | 0 | 0 |
| ssvi_power | 7d | 50 | linear_iv | 21 | 9.0e-04 | 9.7e-05 | 23 | 0 |
| ssvi_power | 7d | 50 | pchip_price | 21 | 1.1e-03 | 2.5e-05 | 0 | 0 |
| ssvi_power | 7d | 50 | linear_w | 21 | 9.9e-04 | 1.4e-05 | 0 | 0 |
| ssvi_power | 7d | 50 | cubic_iv | 21 | 7.9e-05 | 6.2e-07 | 0 | 0 |
| ssvi_power | 7d | 50 | linear_iv_delta | 21 | 6.1e-04 | 3.1e-04 | 0 | 0 |
| ssvi_power | 7d | 50 | linear_w_delta | 21 | 9.2e-04 | 3.6e-04 | 0 | 0 |
| ssvi_power | 7d | 100 | linear_iv | 10 | 3.2e-03 | 4.2e-04 | 187 | 0 |
| ssvi_power | 7d | 100 | pchip_price | 10 | 3.1e-03 | 3.0e-04 | 346 | 0 |
| ssvi_power | 7d | 100 | linear_w | 10 | 3.3e-03 | 5.5e-05 | 0 | 0 |
| ssvi_power | 7d | 100 | cubic_iv | 10 | 1.1e-03 | 1.9e-05 | 0 | 0 |
| ssvi_power | 7d | 100 | linear_iv_delta | 10 | 2.2e-03 | 1.2e-03 | 0 | 0 |
| ssvi_power | 7d | 100 | linear_w_delta | 10 | 3.4e-03 | 1.4e-03 | 0 | 0 |
| ssvi_power | 30d | 5 | linear_iv | 387 | 2.1e-06 | 2.6e-07 | 0 | 0 |
| ssvi_power | 30d | 5 | pchip_price | 387 | 8.7e-08 | 1.3e-10 | 0 | 0 |
| ssvi_power | 30d | 5 | linear_w | 387 | 2.4e-06 | 4.6e-08 | 0 | 0 |
| ssvi_power | 30d | 5 | cubic_iv | 387 | 1.7e-07 | 3.2e-13 | 0 | 0 |
| ssvi_power | 30d | 5 | linear_iv_delta | 387 | 1.5e-06 | 7.9e-07 | 0 | 0 |
| ssvi_power | 30d | 5 | linear_w_delta | 387 | 2.2e-06 | 9.3e-07 | 0 | 0 |
| ssvi_power | 30d | 25 | linear_iv | 78 | 5.2e-05 | 6.5e-06 | 0 | 0 |
| ssvi_power | 30d | 25 | pchip_price | 78 | 1.2e-05 | 9.0e-08 | 0 | 0 |
| ssvi_power | 30d | 25 | linear_w | 78 | 5.9e-05 | 1.1e-06 | 0 | 0 |
| ssvi_power | 30d | 25 | cubic_iv | 78 | 4.4e-06 | 6.4e-10 | 0 | 0 |
| ssvi_power | 30d | 25 | linear_iv_delta | 78 | 3.7e-05 | 2.0e-05 | 0 | 0 |
| ssvi_power | 30d | 25 | linear_w_delta | 78 | 5.6e-05 | 2.3e-05 | 0 | 0 |
| ssvi_power | 30d | 50 | linear_iv | 39 | 2.1e-04 | 2.5e-05 | 1 | 0 |
| ssvi_power | 30d | 50 | pchip_price | 39 | 1.1e-04 | 1.5e-06 | 0 | 0 |
| ssvi_power | 30d | 50 | linear_w | 39 | 2.4e-04 | 4.3e-06 | 0 | 0 |
| ssvi_power | 30d | 50 | cubic_iv | 39 | 2.1e-05 | 2.3e-08 | 0 | 0 |
| ssvi_power | 30d | 50 | linear_iv_delta | 39 | 1.5e-04 | 7.8e-05 | 0 | 0 |
| ssvi_power | 30d | 50 | linear_w_delta | 39 | 2.2e-04 | 9.2e-05 | 0 | 0 |
| ssvi_power | 30d | 100 | linear_iv | 20 | 8.3e-04 | 1.1e-04 | 26 | 0 |
| ssvi_power | 30d | 100 | pchip_price | 20 | 1.1e-03 | 3.0e-05 | 0 | 0 |
| ssvi_power | 30d | 100 | linear_w | 20 | 9.2e-04 | 1.7e-05 | 0 | 0 |
| ssvi_power | 30d | 100 | cubic_iv | 20 | 7.9e-05 | 9.0e-07 | 0 | 0 |
| ssvi_power | 30d | 100 | linear_iv_delta | 20 | 5.9e-04 | 3.1e-04 | 0 | 0 |
| ssvi_power | 30d | 100 | linear_w_delta | 20 | 8.8e-04 | 3.7e-04 | 0 | 0 |
| ssvi_power | 90d | 5 | linear_iv | 605 | 6.9e-07 | 1.1e-07 | 0 | 0 |
| ssvi_power | 90d | 5 | pchip_price | 605 | 1.5e-08 | 2.2e-11 | 0 | 0 |
| ssvi_power | 90d | 5 | linear_w | 605 | 7.9e-07 | 2.4e-08 | 0 | 0 |
| ssvi_power | 90d | 5 | cubic_iv | 605 | 5.2e-08 | 5.5e-14 | 0 | 0 |
| ssvi_power | 90d | 5 | linear_iv_delta | 605 | 5.2e-07 | 3.1e-07 | 0 | 0 |
| ssvi_power | 90d | 5 | linear_w_delta | 605 | 7.8e-07 | 3.8e-07 | 0 | 0 |
| ssvi_power | 90d | 25 | linear_iv | 121 | 1.7e-05 | 2.6e-06 | 0 | 0 |
| ssvi_power | 90d | 25 | pchip_price | 121 | 2.0e-06 | 1.4e-08 | 0 | 0 |
| ssvi_power | 90d | 25 | linear_w | 121 | 2.0e-05 | 6.0e-07 | 0 | 0 |
| ssvi_power | 90d | 25 | cubic_iv | 121 | 1.4e-06 | 1.4e-10 | 0 | 0 |
| ssvi_power | 90d | 25 | linear_iv_delta | 121 | 1.3e-05 | 7.7e-06 | 0 | 0 |
| ssvi_power | 90d | 25 | linear_w_delta | 121 | 1.9e-05 | 9.4e-06 | 0 | 0 |
| ssvi_power | 90d | 50 | linear_iv | 61 | 6.9e-05 | 1.1e-05 | 0 | 0 |
| ssvi_power | 90d | 50 | pchip_price | 61 | 1.7e-05 | 2.6e-07 | 0 | 0 |
| ssvi_power | 90d | 50 | linear_w | 61 | 7.9e-05 | 2.4e-06 | 0 | 0 |
| ssvi_power | 90d | 50 | cubic_iv | 61 | 5.4e-06 | 4.1e-09 | 0 | 0 |
| ssvi_power | 90d | 50 | linear_iv_delta | 61 | 5.2e-05 | 3.1e-05 | 0 | 0 |
| ssvi_power | 90d | 50 | linear_w_delta | 61 | 7.8e-05 | 3.8e-05 | 0 | 0 |
| ssvi_power | 90d | 100 | linear_iv | 31 | 2.7e-04 | 4.1e-05 | 11 | 0 |
| ssvi_power | 90d | 100 | pchip_price | 31 | 1.6e-04 | 4.2e-06 | 0 | 0 |
| ssvi_power | 90d | 100 | linear_w | 31 | 3.1e-04 | 9.7e-06 | 0 | 0 |
| ssvi_power | 90d | 100 | cubic_iv | 31 | 2.1e-05 | 1.1e-07 | 0 | 0 |
| ssvi_power | 90d | 100 | linear_iv_delta | 31 | 2.1e-04 | 1.2e-04 | 0 | 0 |
| ssvi_power | 90d | 100 | linear_w_delta | 31 | 3.1e-04 | 1.5e-04 | 0 | 0 |
| ssvi_heston | 7d | 5 | linear_iv | 139 | 2.3e-10 | 2.2e-10 | 0 | 0 |
| ssvi_heston | 7d | 5 | pchip_price | 139 | 1.0e-06 | 5.3e-09 | 0 | 0 |
| ssvi_heston | 7d | 5 | linear_w | 139 | 5.4e-10 | 5.1e-10 | 0 | 0 |
| ssvi_heston | 7d | 5 | cubic_iv | 139 | 8.4e-11 | 2.8e-17 | 0 | 0 |
| ssvi_heston | 7d | 5 | linear_iv_delta | 139 | 2.1e-07 | 9.5e-08 | 0 | 0 |
| ssvi_heston | 7d | 5 | linear_w_delta | 139 | 2.1e-07 | 9.5e-08 | 0 | 0 |
| ssvi_heston | 7d | 25 | linear_iv | 28 | 5.7e-09 | 5.6e-09 | 0 | 0 |
| ssvi_heston | 7d | 25 | pchip_price | 28 | 1.3e-04 | 3.2e-06 | 0 | 0 |
| ssvi_heston | 7d | 25 | linear_w | 28 | 1.3e-08 | 1.3e-08 | 0 | 0 |
| ssvi_heston | 7d | 25 | cubic_iv | 28 | 2.1e-09 | 7.0e-13 | 0 | 0 |
| ssvi_heston | 7d | 25 | linear_iv_delta | 28 | 4.8e-06 | 2.4e-06 | 0 | 0 |
| ssvi_heston | 7d | 25 | linear_w_delta | 28 | 4.8e-06 | 2.4e-06 | 0 | 0 |
| ssvi_heston | 7d | 50 | linear_iv | 14 | 2.3e-08 | 2.2e-08 | 0 | 0 |
| ssvi_heston | 7d | 50 | pchip_price | 14 | 1.0e-03 | 5.0e-05 | 0 | 0 |
| ssvi_heston | 7d | 50 | linear_w | 14 | 5.3e-08 | 5.1e-08 | 0 | 0 |
| ssvi_heston | 7d | 50 | cubic_iv | 14 | 8.5e-09 | 1.7e-10 | 0 | 0 |
| ssvi_heston | 7d | 50 | linear_iv_delta | 14 | 1.7e-05 | 8.9e-06 | 0 | 0 |
| ssvi_heston | 7d | 50 | linear_w_delta | 14 | 1.7e-05 | 8.9e-06 | 0 | 0 |
| ssvi_heston | 7d | 100 | linear_iv | 7 | 9.1e-08 | 9.0e-08 | 0 | 0 |
| ssvi_heston | 7d | 100 | pchip_price | 7 | 8.5e-03 | 6.5e-04 | 74 | 0 |
| ssvi_heston | 7d | 100 | linear_w | 7 | 2.1e-07 | 2.1e-07 | 0 | 0 |
| ssvi_heston | 7d | 100 | cubic_iv | 7 | 3.4e-08 | 8.6e-09 | 0 | 0 |
| ssvi_heston | 7d | 100 | linear_iv_delta | 7 | 5.8e-05 | 3.3e-05 | 0 | 0 |
| ssvi_heston | 7d | 100 | linear_w_delta | 7 | 5.9e-05 | 3.3e-05 | 0 | 0 |
| ssvi_heston | 30d | 5 | linear_iv | 281 | 2.2e-10 | 2.2e-10 | 0 | 0 |
| ssvi_heston | 30d | 5 | pchip_price | 281 | 1.4e-07 | 2.9e-10 | 0 | 0 |
| ssvi_heston | 30d | 5 | linear_w | 281 | 5.5e-10 | 4.9e-10 | 0 | 0 |
| ssvi_heston | 30d | 5 | cubic_iv | 281 | 8.2e-11 | 2.8e-17 | 0 | 0 |
| ssvi_heston | 30d | 5 | linear_iv_delta | 281 | 1.1e-07 | 4.5e-08 | 0 | 0 |
| ssvi_heston | 30d | 5 | linear_w_delta | 281 | 1.1e-07 | 4.5e-08 | 0 | 0 |
| ssvi_heston | 30d | 25 | linear_iv | 56 | 5.6e-09 | 5.4e-09 | 0 | 0 |
| ssvi_heston | 30d | 25 | pchip_price | 56 | 1.7e-05 | 1.8e-07 | 0 | 0 |
| ssvi_heston | 30d | 25 | linear_w | 56 | 1.4e-08 | 1.2e-08 | 0 | 0 |
| ssvi_heston | 30d | 25 | cubic_iv | 56 | 2.1e-09 | 5.4e-15 | 0 | 0 |
| ssvi_heston | 30d | 25 | linear_iv_delta | 56 | 2.6e-06 | 1.1e-06 | 0 | 0 |
| ssvi_heston | 30d | 25 | linear_w_delta | 56 | 2.6e-06 | 1.1e-06 | 0 | 0 |
| ssvi_heston | 30d | 50 | linear_iv | 28 | 2.2e-08 | 2.2e-08 | 0 | 0 |
| ssvi_heston | 30d | 50 | pchip_price | 28 | 1.4e-04 | 2.8e-06 | 0 | 0 |
| ssvi_heston | 30d | 50 | linear_w | 28 | 5.5e-08 | 4.9e-08 | 0 | 0 |
| ssvi_heston | 30d | 50 | cubic_iv | 28 | 8.3e-09 | 2.4e-12 | 0 | 0 |
| ssvi_heston | 30d | 50 | linear_iv_delta | 28 | 1.0e-05 | 4.2e-06 | 0 | 0 |
| ssvi_heston | 30d | 50 | linear_w_delta | 28 | 1.0e-05 | 4.2e-06 | 0 | 0 |
| ssvi_heston | 30d | 100 | linear_iv | 14 | 9.0e-08 | 8.7e-08 | 0 | 0 |
| ssvi_heston | 30d | 100 | pchip_price | 14 | 1.1e-03 | 4.2e-05 | 0 | 0 |
| ssvi_heston | 30d | 100 | linear_w | 14 | 2.2e-07 | 2.0e-07 | 0 | 0 |
| ssvi_heston | 30d | 100 | cubic_iv | 14 | 3.3e-08 | 6.9e-10 | 0 | 0 |
| ssvi_heston | 30d | 100 | linear_iv_delta | 14 | 3.5e-05 | 1.6e-05 | 0 | 0 |
| ssvi_heston | 30d | 100 | linear_w_delta | 14 | 3.5e-05 | 1.6e-05 | 0 | 0 |
| ssvi_heston | 90d | 5 | linear_iv | 469 | 2.1e-10 | 2.1e-10 | 0 | 0 |
| ssvi_heston | 90d | 5 | pchip_price | 469 | 3.4e-08 | 3.3e-11 | 0 | 0 |
| ssvi_heston | 90d | 5 | linear_w | 469 | 5.6e-10 | 4.6e-10 | 0 | 0 |
| ssvi_heston | 90d | 5 | cubic_iv | 469 | 7.8e-11 | 0.0e+00 | 0 | 0 |
| ssvi_heston | 90d | 5 | linear_iv_delta | 469 | 7.2e-08 | 2.5e-08 | 0 | 0 |
| ssvi_heston | 90d | 5 | linear_w_delta | 469 | 7.2e-08 | 2.5e-08 | 0 | 0 |
| ssvi_heston | 90d | 25 | linear_iv | 94 | 5.3e-09 | 5.1e-09 | 0 | 0 |
| ssvi_heston | 90d | 25 | pchip_price | 94 | 4.4e-06 | 2.0e-08 | 0 | 0 |
| ssvi_heston | 90d | 25 | linear_w | 94 | 1.4e-08 | 1.2e-08 | 0 | 0 |
| ssvi_heston | 90d | 25 | cubic_iv | 94 | 1.9e-09 | 4.9e-15 | 0 | 0 |
| ssvi_heston | 90d | 25 | linear_iv_delta | 94 | 1.8e-06 | 6.2e-07 | 0 | 0 |
| ssvi_heston | 90d | 25 | linear_w_delta | 94 | 1.8e-06 | 6.2e-07 | 0 | 0 |
| ssvi_heston | 90d | 50 | linear_iv | 47 | 2.1e-08 | 2.1e-08 | 0 | 0 |
| ssvi_heston | 90d | 50 | pchip_price | 47 | 3.4e-05 | 3.2e-07 | 0 | 0 |
| ssvi_heston | 90d | 50 | linear_w | 47 | 5.5e-08 | 4.6e-08 | 0 | 0 |
| ssvi_heston | 90d | 50 | cubic_iv | 47 | 7.8e-09 | 8.6e-14 | 0 | 0 |
| ssvi_heston | 90d | 50 | linear_iv_delta | 47 | 6.8e-06 | 2.4e-06 | 0 | 0 |
| ssvi_heston | 90d | 50 | linear_w_delta | 47 | 6.8e-06 | 2.4e-06 | 0 | 0 |
| ssvi_heston | 90d | 100 | linear_iv | 23 | 8.5e-08 | 8.2e-08 | 0 | 0 |
| ssvi_heston | 90d | 100 | pchip_price | 23 | 2.6e-04 | 4.8e-06 | 0 | 0 |
| ssvi_heston | 90d | 100 | linear_w | 23 | 2.2e-07 | 1.8e-07 | 0 | 0 |
| ssvi_heston | 90d | 100 | cubic_iv | 23 | 3.2e-08 | 4.1e-11 | 0 | 0 |
| ssvi_heston | 90d | 100 | linear_iv_delta | 23 | 2.4e-05 | 9.6e-06 | 0 | 0 |
| ssvi_heston | 90d | 100 | linear_w_delta | 23 | 2.5e-05 | 9.6e-06 | 0 | 0 |

**Leave-one-out su IV ricavate dal motore T1 da prezzi rumorosi** (errore contro la verità)

| metodo | n | mediana | p95 | max |
|---|---|---|---|---|
| linear_iv | 699 | 1.34e-04 | 5.66e-04 | 1.58e-03 |
| linear_w | 699 | 1.35e-04 | 5.68e-04 | 1.54e-03 |
| cubic_iv | 699 | 1.91e-04 | 8.19e-04 | 2.54e-03 |
| linear_iv_delta | 699 | 1.41e-04 | 5.85e-04 | 1.71e-03 |
| linear_w_delta | 699 | 1.55e-04 | 6.47e-04 | 1.72e-03 |

## E3 — Interpolazione in tempo sui nodi della griglia in delta (errore |sigma - vero|: mediana / max; decrescite di w a k fisso su 400 tempi)

| superficie | distanza tra scadenze | schema | mediana | max | decrescite di w |
|---|---|---|---|---|---|
| ssvi_power | 1d | w_fixed_k (scelta) | 3.6e-07 | 3.9e-05 | 0 |
| ssvi_power | 1d | sigma_fixed_k | 5.7e-07 | 9.8e-05 | 0 |
| ssvi_power | 1d | w_fixed_k_over_sqrtT | 3.6e-07 | 6.5e-06 | 0 |
| ssvi_power | 7d | w_fixed_k (scelta) | 2.1e-05 | 1.0e-03 | 0 |
| ssvi_power | 7d | sigma_fixed_k | 3.1e-05 | 2.6e-03 | 0 |
| ssvi_power | 7d | w_fixed_k_over_sqrtT | 2.0e-05 | 2.2e-04 | 0 |
| ssvi_power | 14d | w_fixed_k (scelta) | 9.5e-05 | 2.6e-03 | 0 |
| ssvi_power | 14d | sigma_fixed_k | 1.4e-04 | 6.6e-03 | 0 |
| ssvi_power | 14d | w_fixed_k_over_sqrtT | 9.6e-05 | 6.2e-04 | 0 |
| ssvi_power | 30d | w_fixed_k (scelta) | 5.8e-04 | 6.3e-03 | 0 |
| ssvi_power | 30d | sigma_fixed_k | 1.0e-03 | 1.5e-02 | 0 |
| ssvi_power | 30d | w_fixed_k_over_sqrtT | 4.8e-04 | 1.9e-03 | 0 |
| ssvi_heston | 1d | w_fixed_k (scelta) | 3.7e-07 | 6.3e-06 | 0 |
| ssvi_heston | 1d | sigma_fixed_k | 1.5e-07 | 2.8e-07 | 0 |
| ssvi_heston | 1d | w_fixed_k_over_sqrtT | 3.7e-07 | 7.5e-06 | 0 |
| ssvi_heston | 7d | w_fixed_k (scelta) | 2.0e-05 | 2.1e-04 | 0 |
| ssvi_heston | 7d | sigma_fixed_k | 7.3e-06 | 1.3e-05 | 0 |
| ssvi_heston | 7d | w_fixed_k_over_sqrtT | 2.0e-05 | 2.4e-04 | 0 |
| ssvi_heston | 14d | w_fixed_k (scelta) | 9.6e-05 | 6.0e-04 | 0 |
| ssvi_heston | 14d | sigma_fixed_k | 3.2e-05 | 5.1e-05 | 0 |
| ssvi_heston | 14d | w_fixed_k_over_sqrtT | 9.7e-05 | 6.9e-04 | 0 |
| ssvi_heston | 30d | w_fixed_k (scelta) | 5.7e-04 | 1.8e-03 | 0 |
| ssvi_heston | 30d | sigma_fixed_k | 1.5e-04 | 2.1e-04 | 0 |
| ssvi_heston | 30d | w_fixed_k_over_sqrtT | 5.4e-04 | 2.0e-03 | 0 |

## E4 — Copertura della griglia (quota di nodi con valore) per scadenza in giorni

| griglia | 14 | 30 | 45 | 60 | 7 | 90 |
|---|---|---|---|---|---|---|
| delta_ref sigma_ref=0.1 (MM2023) | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| delta_ref sigma_ref=0.2 | 0.88 | 0.88 | 0.88 | 0.88 | 0.88 | 0.88 |
| delta di mercato (17 punti) | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| k fisso [-0.3, 0.1] | 0.53 | 0.76 | 0.88 | 1.00 | 0.35 | 1.00 |
| k fisso [-0.15, 0.05] | 1.00 | 1.00 | 1.00 | 1.00 | 0.76 | 1.00 |

## E5 — Catena rumorosa (spread, tick, 10% mancanti, medie non centrate) -> IV con il motore T1 -> griglia

| superficie | smile | forward | errore mediano | p95 | max | griglie senza arbitraggio | violazioni per griglia |
|---|---|---|---|---|---|---|---|
| ssvi_power | linear_iv | given | 1.5e-04 | 5.1e-04 | 7.4e-04 | 2/3 | [2, 0, 0] |
| ssvi_power | linear_iv | parity/median_near_atm | 1.7e-04 | 6.2e-04 | 9.1e-04 | 1/3 | [2, 0, 1] |
| ssvi_power | linear_iv | parity/interval_trimmed | 1.5e-04 | 5.2e-04 | 7.5e-04 | 2/3 | [2, 0, 0] |
| ssvi_power | linear_w | given | 1.6e-04 | 5.2e-04 | 7.4e-04 | 2/3 | [2, 0, 0] |
| ssvi_power | linear_w | parity/median_near_atm | 1.7e-04 | 6.1e-04 | 9.1e-04 | 2/3 | [2, 0, 0] |
| ssvi_power | linear_w | parity/interval_trimmed | 1.5e-04 | 5.1e-04 | 7.5e-04 | 2/3 | [2, 0, 0] |
| ssvi_power | cubic_iv | given | 1.9e-04 | 6.3e-04 | 9.1e-04 | 0/3 | [3, 1, 2] |
| ssvi_power | cubic_iv | parity/median_near_atm | 2.0e-04 | 6.3e-04 | 9.9e-04 | 0/3 | [3, 1, 3] |
| ssvi_power | cubic_iv | parity/interval_trimmed | 1.8e-04 | 6.3e-04 | 9.4e-04 | 0/3 | [3, 1, 1] |
| ssvi_power | pchip_price | given | 1.8e-04 | 6.0e-04 | 8.0e-04 | 0/3 | [3, 1, 2] |
| ssvi_power | pchip_price | parity/median_near_atm | 1.8e-04 | 6.6e-04 | 9.6e-04 | 1/3 | [3, 0, 3] |
| ssvi_power | pchip_price | parity/interval_trimmed | 1.7e-04 | 5.8e-04 | 8.3e-04 | 0/3 | [3, 1, 1] |
| ssvi_power | linear_iv_delta | given | 1.6e-04 | 5.1e-04 | 7.4e-04 | 2/3 | [2, 0, 0] |
| ssvi_power | linear_iv_delta | parity/median_near_atm | 1.7e-04 | 6.1e-04 | 9.1e-04 | 2/3 | [2, 0, 0] |
| ssvi_power | linear_iv_delta | parity/interval_trimmed | 1.5e-04 | 5.1e-04 | 7.5e-04 | 2/3 | [2, 0, 0] |
| ssvi_power | linear_w_delta | given | 1.6e-04 | 5.1e-04 | 7.4e-04 | 2/3 | [2, 0, 0] |
| ssvi_power | linear_w_delta | parity/median_near_atm | 1.7e-04 | 6.1e-04 | 9.1e-04 | 2/3 | [2, 0, 0] |
| ssvi_power | linear_w_delta | parity/interval_trimmed | 1.5e-04 | 5.2e-04 | 7.5e-04 | 2/3 | [2, 0, 0] |
| ssvi_heston | linear_iv | given | 1.3e-04 | 5.1e-04 | 7.3e-04 | 0/3 | [3, 2, 2] |
| ssvi_heston | linear_iv | parity/median_near_atm | 1.4e-04 | 5.5e-04 | 8.5e-04 | 0/3 | [2, 2, 2] |
| ssvi_heston | linear_iv | parity/interval_trimmed | 1.4e-04 | 5.2e-04 | 7.4e-04 | 0/3 | [3, 2, 2] |
| ssvi_heston | linear_w | given | 1.3e-04 | 5.1e-04 | 7.3e-04 | 0/3 | [3, 2, 2] |
| ssvi_heston | linear_w | parity/median_near_atm | 1.4e-04 | 5.5e-04 | 8.5e-04 | 0/3 | [2, 2, 2] |
| ssvi_heston | linear_w | parity/interval_trimmed | 1.4e-04 | 5.2e-04 | 7.4e-04 | 0/3 | [3, 2, 2] |
| ssvi_heston | cubic_iv | given | 1.6e-04 | 5.9e-04 | 8.5e-04 | 0/3 | [3, 3, 3] |
| ssvi_heston | cubic_iv | parity/median_near_atm | 1.7e-04 | 6.3e-04 | 9.4e-04 | 0/3 | [3, 4, 3] |
| ssvi_heston | cubic_iv | parity/interval_trimmed | 1.7e-04 | 6.1e-04 | 8.3e-04 | 0/3 | [3, 3, 3] |
| ssvi_heston | pchip_price | given | 1.5e-04 | 5.9e-04 | 8.4e-04 | 0/3 | [3, 3, 2] |
| ssvi_heston | pchip_price | parity/median_near_atm | 1.6e-04 | 6.1e-04 | 9.3e-04 | 0/3 | [2, 4, 2] |
| ssvi_heston | pchip_price | parity/interval_trimmed | 1.6e-04 | 6.0e-04 | 8.1e-04 | 0/3 | [3, 3, 2] |
| ssvi_heston | linear_iv_delta | given | 1.3e-04 | 5.1e-04 | 7.3e-04 | 0/3 | [3, 2, 2] |
| ssvi_heston | linear_iv_delta | parity/median_near_atm | 1.4e-04 | 5.5e-04 | 8.5e-04 | 0/3 | [2, 2, 2] |
| ssvi_heston | linear_iv_delta | parity/interval_trimmed | 1.4e-04 | 5.2e-04 | 7.4e-04 | 0/3 | [3, 2, 2] |
| ssvi_heston | linear_w_delta | given | 1.3e-04 | 5.1e-04 | 7.3e-04 | 0/3 | [3, 2, 2] |
| ssvi_heston | linear_w_delta | parity/median_near_atm | 1.4e-04 | 5.5e-04 | 8.5e-04 | 0/3 | [2, 2, 2] |
| ssvi_heston | linear_w_delta | parity/interval_trimmed | 1.4e-04 | 5.2e-04 | 7.4e-04 | 0/3 | [3, 2, 2] |

## E6 — Forward dato sbagliato di +2 bp: cambiare solo la coordinata o ricalcolare le IV

| caso | mediana | p95 | max |
|---|---|---|---|
| IV con forward sbagliato | 3.2e-04 | 9.8e-04 | 1.8e-03 |
| (a) solo coordinata | 3.2e-04 | 9.8e-04 | 1.8e-03 |
| (b) IV ricalcolate | 6.1e-15 | 2.1e-14 | 3.9e-14 |

## E7/E8 — Coordinata: interpolazione in delta (metodi *_delta in E2, E5) e nodi della griglia

| nodi | nodi pieni | errore mediano | p95 | max | griglie senza arbitraggio |
|---|---|---|---|---|---|
| delta_ref | 1.00 | 1.6e-04 | 5.2e-04 | 7.4e-04 | 2/3 |
| delta_market | 1.00 | 1.4e-04 | 5.1e-04 | 1.7e-03 | 3/3 |
| k | 0.75 | 1.3e-04 | 4.0e-04 | 8.2e-04 | 3/3 |

**Spostamento dei nodi in k se il livello della volatilità aumenta del 20%**

| nodi | mediana | max |
|---|---|---|
| delta_ref | 0.00e+00 | 0.00e+00 |
| delta_market | 6.21e-03 | 6.54e-02 |
