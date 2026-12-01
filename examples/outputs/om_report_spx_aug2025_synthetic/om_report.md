# T1: valutazione empirica su OptionMetrics (solo aggregati)

*Generato 2026-11-17T20:12:51+00:00. solo aggregati; celle con n < 5 soppresse; nessun dato di singole opzioni.*

## A. Provenienza

- Motore: t1_system 1.0.0 (2026-11-16); unità dei tassi: percent
- Controlli: 15/15 superati
- Righe in ingresso: options 304, forward 19, zero 32

## B. Campione

- Record 160, selezionati (OTM) 80, IV media valida 80, bloccati 0

## C. Accordo con impl_volatility di OptionMetrics

- Confrontabili: 80 (senza IV OM: 0)
- sigma_mid − IV OM: mediana 0, MAD 2.78e-17, media -8.33e-18
- |diff|: p50 2.78e-17, p90 5.55e-17, p99 6.72e-17, p99.9 1.07e-16
- Quota con |diff| ≤ soglia: 0.0001: 1, 0.001: 1, 0.005: 1, 0.01: 1
- Quota di IV OM dentro [σ_bid, σ_ask]: 1
- Con T = dte/365: mediana |diff| 3.36e-06 (con T all'istante: 2.78e-17)

## D. Per gruppi (mediana |diff|, quota IV OM nell'intervallo, n)

**moneyness_k_ln_K_over_F**

| gruppo | n | mediana diff | mediana \|diff\| | p90 \|diff\| | IV OM in [bid, ask] | σ mediana |
|---|---|---|---|---|---|---|
| (-0.2, -0.1] | 20 | 0 | 4.16e-17 | 5.55e-17 | 1 | 0.235 |
| (-0.1, -0.05] | 10 | 0 | 2.78e-17 | 2.78e-17 | 1 | 0.178 |
| (-0.05, -0.02] | 10 | 0 | 0 | 2.78e-17 | 1 | 0.164 |
| (-0.02, 0.02] | 14 | -2.78e-17 | 2.78e-17 | 2.78e-17 | 1 | 0.151 |
| (0.02, 0.05] | 16 | 0 | 2.78e-17 | 5.55e-17 | 1 | 0.133 |
| (0.05, 0.1] | 10 | -3.47e-17 | 3.47e-17 | 5.55e-17 | 1 | 0.119 |

**dte_days**

| gruppo | n | mediana diff | mediana \|diff\| | p90 \|diff\| | IV OM in [bid, ask] | σ mediana |
|---|---|---|---|---|---|---|
| 7-14 | 24 | 0 | 2.78e-17 | 5.55e-17 | 1 | 0.157 |
| 15-30 | 16 | 0 | 1.39e-17 | 4.16e-17 | 1 | 0.157 |
| 31-60 | 8 | -1.39e-17 | 2.78e-17 | 4.58e-17 | 1 | 0.158 |
| 61-90 | 32 | 0 | 2.78e-17 | 5.27e-17 | 1 | 0.159 |

**option_type**

| gruppo | n | mediana diff | mediana \|diff\| | p90 \|diff\| | IV OM in [bid, ask] | σ mediana |
|---|---|---|---|---|---|---|
| call | 30 | 0 | 2.78e-17 | 5.55e-17 | 1 | 0.132 |
| put | 50 | 0 | 2.78e-17 | 5.55e-17 | 1 | 0.178 |

**volume**

| gruppo | n | mediana diff | mediana \|diff\| | p90 \|diff\| | IV OM in [bid, ask] | σ mediana |
|---|---|---|---|---|---|---|
| volume>0 | 80 | 0 | 2.78e-17 | 5.55e-17 | 1 | 0.158 |

**relative_spread**

| gruppo | n | mediana diff | mediana \|diff\| | p90 \|diff\| | IV OM in [bid, ask] | σ mediana |
|---|---|---|---|---|---|---|
| (0, 0.02] | 42 | -2.78e-17 | 2.78e-17 | 5.41e-17 | 1 | 0.151 |
| (0.02, 0.05] | 38 | 0 | 2.78e-17 | 5.55e-17 | 1 | 0.164 |

**bid**

| gruppo | n | mediana diff | mediana \|diff\| | p90 \|diff\| | IV OM in [bid, ask] | σ mediana |
|---|---|---|---|---|---|---|
| bid>0 | 80 | 0 | 2.78e-17 | 5.55e-17 | 1 | 0.158 |

**Mediana |diff| per moneyness × DTE**

| k \ DTE | 7-14 | 15-30 | 31-60 | 61-90 |
|---|---|---|---|---|
| (-inf, -0.2] | <5 | <5 | <5 | <5 |
| (-0.2, -0.1] | 5.55e-17 | <5 | <5 | 2.78e-17 |
| (-0.1, -0.05] | <5 | <5 | <5 | <5 |
| (-0.05, -0.02] | <5 | <5 | <5 | <5 |
| (-0.02, 0.02] | <5 | <5 | <5 | 2.78e-17 |
| (0.02, 0.05] | 4.16e-17 | <5 | <5 | <5 |
| (0.05, 0.1] | <5 | <5 | <5 | <5 |
| (0.1, inf] | <5 | <5 | <5 | <5 |

## F. Accuratezza contro l'inversione esatta (mpmath), campione di 80

| solver | C1 | C2 | E_iv mediana | E_iv p99 | E_iv max | ulp p99 |
|---|---|---|---|---|---|---|
| production | 1 | 1 | 8.83e-17 | 5.34e-16 | 5.63e-16 | 3.82 |
| thiophene_core | 0.425 | 1 | 4.34e-15 | 2.24e-14 | 2.48e-14 | 134 |
| thiophene_plus | 1 | 1 | 8.83e-17 | 5.34e-16 | 5.63e-16 | 3.82 |
| lbr | 1 | 1 | 1.14e-16 | 4.02e-16 | 4.97e-16 | 3.39 |
| newton_log | 0.475 | 1 | 3.65e-15 | 1.9e-14 | 2.03e-14 | 121 |
| brent | 0.75 | 1 | 1.84e-15 | 8.73e-15 | 9.63e-15 | 55.6 |

## G. Tempi (µs per chiamata)

*Python, chiamata completa (normalizzazione inclusa), migliore di 3 ripetizioni; dipende dalla macchina; NON confrontabile con le latenze in C/C++ del paper. 3.14.6 macOS-26.2-arm64-arm-64bit-Mach-O.*

| solver | µs/chiamata | n |
|---|---|---|
| production | 25.1 | 80 |
| thiophene_core | 16.1 | 80 |
| thiophene_plus | 21.0 | 80 |
| lbr | 14.7 | 80 |
| newton_log | 9.7 | 80 |
| brent | 32.8 | 80 |

## E. Diagnostica numerica

```json
{
 "status_mid": {
  "NOT_COMPUTED": 80,
  "OK": 80
 },
 "solver_path_mid": {
  "thiophene_core+polish_jaeckel_newton": 78,
  "thiophene_core": 2
 },
 "controls_from_manifest": {
  "brent": {
   "n": 80,
   "n_not_finite": 0,
   "max_abs_diff": 1.4710455076283324e-15,
   "p99_abs_diff": 1.4155343563970746e-15
  },
  "thiophene_core": {
   "n": 80,
   "n_not_finite": 0,
   "max_abs_diff": 3.497202527569243e-15,
   "p99_abs_diff": 3.2751579226442118e-15
  }
 },
 "kappa": {
  "p50": 0.30743100910736343,
  "p90": 0.8915639237716884,
  "p99": 0.9652485965519179,
  "p99.9": 0.9652485965519179,
  "max": 0.9652485965519179
 },
 "est_rel_iv_error": {
  "p50": 3.283734577742669e-17,
  "p90": 2.0275679412192701e-16,
  "p99": 3.1974395433982215e-16,
  "p99.9": 3.262139587008901e-16,
  "max": 3.26932848074342e-16
 },
 "residual": {
  "p50": 1.2633542991769398e-16,
  "p90": 1.3020982977384051e-15,
  "p99": 6.015169757877126e-15,
  "p99.9": 6.015169757877126e-15,
  "max": 6.015169757877126e-15
 }
}
```
