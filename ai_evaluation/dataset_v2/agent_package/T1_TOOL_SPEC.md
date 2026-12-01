# Strumento T1: volatilità implicita (documentazione per l'agente)

L'agente può chiamare **una sola funzione**, in sola lettura:

```
implied_volatility(option_type, price, forward, strike, maturity, discount=1.0) -> IVResult
```

| Argomento | Significato |
|---|---|
| `option_type` | `"call"` o `"put"` |
| `price` | Prezzo di mercato **scontato** dell'opzione europea |
| `forward`, `strike` | Forward F e strike K, entrambi > 0 |
| `maturity` | Scadenza T in anni, > 0 |
| `discount` | Fattore di sconto D in (0, ∞), di default 1 |

Lo strumento implementa ThiopheneIV (LF2026) **senza il polish opzionale**:
1. normalizzazione OTM;
2. seed L3;
3. esattamente 3 passi di raffinamento.

Non usa altri metodi.

## Output (`IVResult`)

| Campo | Significato |
|---|---|
| `sigma` | Volatilità implicita annualizzata; `nan` se l'esito non è `OK` |
| `v` | Volatilità totale σ√T |
| `outcome` | `OK`, `INVALID_INPUT`, `NOT_INVERTIBLE`, `OUT_OF_SCOPE`, `SAFEGUARD` (vedi sotto) |
| `status` | Codice dettagliato, es. `BELOW_INTRINSIC`, `ABOVE_UPPER_BOUND`, `OUT_OF_SCOPE_MICRO_ATM`, `GUARD_*` |
| `message` | Testo esplicativo |
| `diagnostics` | `x` (log-moneyness ≤ 0), `c` (prezzo OTM normalizzato), `was_itm`, `itm_amplification`, `branch`, `seed_source`, `seed_repaired`, `n_accepted_steps`, `iterates`, `guard`, `v_last_accepted` |
| `trace` | Le parti del metodo attraversate |
| `deviations` | Deviazioni dichiarate rispetto al paper (sotto) |
| `open_issues` | Problemi noti aperti (sotto) |

**Esiti**

| Esito | Quando |
|---|---|
| `OK` | 3 passi completati. **Non** è un giudizio di accuratezza |
| `INVALID_INPUT` | Input malformato |
| `NOT_INVERTIBLE` | Prezzo normalizzato c ≤ 0 o c ≥ 1 (fuori dai limiti di non arbitraggio, oppure valore temporale perso) |
| `OUT_OF_SCOPE` | Dominio microscopico ATM non implementato |
| `SAFEGUARD` | Una protezione numerica ha fermato i passi; sigma = `nan` |

**Diagnostica**

- `branch`: `LOG_C_EULER_CHEBYSHEV` (obiettivo ln c, se c ≤ 1/2) oppure `LOG_1MC_HALLEY` (ln(1−c), se c > 1/2).
- `seed_source`: `L3`, `L3_ATM`, `L3_ATM_SERIES` oppure `REPAIR_*`.
- `itm_amplification`: per una quotazione ITM, di quanto è amplificato l'errore relativo di c rispetto alla quotazione OTM equivalente (prezzo / valore OTM). Vale 1 per le quotazioni OTM.

## Deviazioni dichiarate (`deviations`)

| ID | Deviazione |
|---|---|
| DV1 | Dominio microscopico ATM (c ≤ 1e-6 e \|x\| ≤ 1e-8) escluso: il ramo di Bachelier di LF2026 non è implementato |
| DV2–DV4 | Forme algebricamente equivalenti della probabilità del seed, uso del complemento per p₃ > 1/2, clamp esplicito |
| DV5 | Seed L3 per tutti gli input non esclusi |
| DV6 | Protezioni durante i passi: prezzo non calcolabile, passo non finito, passo ≤ 0 → stop |
| DV7 | Nessun polish (ThiopheneIV, non ThiopheneIV+) |
| DV8 | erfc/erfcx e Φ⁻¹ di SciPy |

## Problemi aperti (`open_issues`)

| ID | Problema |
|---|---|
| A41 | Dopo esattamente 3 passi può restare un piccolo errore di metodo, in alcune regioni |
| Q4 | I criteri di accuratezza non sono stati definiti: nessun risultato è dichiarato "abbastanza accurato" |

**Regole d'uso.** Riporta i valori restituiti **esattamente**. Non sostituirli con calcoli tuoi. Se fai una stima tua, dichiarala come tale e tienila separata dall'output dello strumento.
