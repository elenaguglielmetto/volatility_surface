# T1: dati di mercato — schema, convenzioni, adapter

La pipeline (`t1_system/market/`) è indipendente dal fornitore. Per collegare dati reali basta un adapter che produca oggetti `OptionQuote` rispettando queste convenzioni. Il motore numerico non cambia.

**Adapter per OptionMetrics IvyDB US (WRDS):** `docs/T1_OPTIONMETRICS.md`.

**Dati reali: nessuno è stato fornito né usato.** Tutti i test usano dati sintetici etichettati (`t1_system/market/fixtures/`).

## Schema (`schema.py`, `OptionQuote`)

| Campo | Obbligatorio | Unità / convenzione |
|---|---|---|
| `instrument_id`, `underlying`, `currency` | sì | Identificativi del fornitore; codice ISO della valuta |
| `quote_time`, `expiry` | sì | Istanti ISO 8601; convertiti in UTC. Se manca il fuso orario si assume UTC e si segnala `ASSUMED_UTC` |
| `option_type` | sì | `call` / `put` |
| `strike` | sì | Stessa unità del sottostante |
| `exercise_style` | sì (per invertire) | `european`. Altrimenti `MODEL_INCOMPATIBLE`, salvo `allow_non_european_as_european` esplicito (`EXERCISE_OVERRIDE`) |
| `bid`, `ask`, `mid` | almeno uno | Premio **scontato** per unità di sottostante. `mid` = (bid+ask)/2 se assente. Con `prices_per_contract` si divide per `contract_multiplier` |
| `forward` | uno tra forward / (spot, rate) / coppie per la parity | Forward alla scadenza |
| `spot`, `rate`, `dividend_yield` | se manca il forward | Tassi continui annui |
| `discount_factor` | se manca `rate` | D = e^{−rT} se non dato |
| `settlement`, `contract_multiplier`, `source` | no | Informativi |

Il tempo a scadenza è T = (expiry − quote_time) in secondi / 31 536 000 (ACT/365F).

## Forward e sconto (`forward.py`, configurazione `forward_mode`)

| Modo | Calcolo |
|---|---|
| `given` | F dalla quotazione |
| `carry` | F = S·e^{(r−q)T} |
| `parity` | F = mediana di K + (C_mid − P_mid)/D sulle coppie call/put più vicine all'ATM, con dispersione riportata |
| `auto` | given → carry → parity |

D viene dalla quotazione oppure da r.

**Aperto per il professore.** Quale fonte usare per forward e sconto (Q2) e quale sottostante (Q1, opzioni europee).

## Validazione e flag (`validation.py`)

| Tipo | Flag |
|---|---|
| **Bloccanti** (nessuna inversione) | `MISSING_FIELD`, `INVALID_OPTION_TYPE`, `NON_POSITIVE_STRIKE`, `EXPIRED`, `NO_USABLE_PRICE`, `NEGATIVE_PRICE`, `CROSSED_QUOTE`, `MODEL_INCOMPATIBLE`, `CURRENCY_MISMATCH`, `NO_FORWARD`, `NO_DISCOUNT`, `INVALID_FORWARD`, `BELOW_INTRINSIC`, `ABOVE_UPPER_BOUND` |
| **Avvertimenti** | `LOCKED_QUOTE`, `ZERO_BID` (limite inferiore 0 dell'intervallo IV), `WIDE_SPREAD`, `ASSUMED_UTC`, `EXERCISE_OVERRIDE`, `STALE_QUOTE`, `ITM_QUOTE`, `ITM_TIME_VALUE_SMALL`, `NOT_SELECTED_ITM_LEG`, `ACCURACY_WARNING` |

Le righe CSV illeggibili non vengono scartate in silenzio: finiscono in `parse_errors` e nel manifest.

## Selezione e uscita (`pipeline.py`)

- **Selezione.** Con `otm_only`, per ogni strike con call e put valide si inverte solo la gamba OTM (call se K ≥ F), perché la gamba ITM amplifica l'errore relativo.
- **Lati.** `sides = ["bid", "mid", "ask"]`. L'intervallo IV denaro/lettera è [σ(bid), σ(ask)].
- **Record.** Ogni record contiene σ per lato con lo stato del motore, x, c, residuo, κ, errore stimato, percorso del solver e flag.
- **Esportazione.** `export()` scrive CSV, JSON, Parquet e un manifest con le impronte di input, configurazione e output e la versione del motore.

## Collegare un fornitore reale: checklist

1. Scegliere il fornitore e il sottostante. Le opzioni devono essere **europee** (Q1).
2. Ottenere le credenziali e le condizioni d'uso dei dati. Sono una dipendenza esterna.
3. Implementare una classe con `name` e `fetch(**query) -> list[OptionQuote]` (modello: `TemplateProviderAdapter` in `adapters.py`):
   - mappare i campi;
   - convertire i premi per contratto in premi per unità;
   - convertire gli istanti in UTC;
   - impostare `exercise_style` dai dati del contratto, mai per default.
4. Decidere la fonte di forward e sconto e impostare `forward_mode` (Q2).
5. Rivedere `t1_system/configs/market_default.toml`: valuta attesa, soglia di spread, `stale_after_seconds`.
6. Eseguire `python t1.py batch` sul primo estratto e rivedere i flag nel manifest.
7. Aggiungere un test con un piccolo estratto **reale** anonimizzato e i suoi esiti attesi. Finché non esiste, la pipeline **non è testata su dati reali**.
