# T1 con OptionMetrics IvyDB US (WRDS)

*Aggiornato il 2026-11-17.*

- **Configurazione di ricerca iniziale**: SPX, SPXW con regolamento PM, **agosto 2025 (1–29)**, scadenze da 7 a 90 giorni.
- **Test**: eseguiti solo su dati sintetici. Nessun dato reale è stato richiesto, letto o usato.

## 0. Regola d'uso dei dati

I dati WRDS/OptionMetrics sono in licenza. Finché le regole non sono confermate per iscritto:

- **Non condividere** i file né output con righe di dati con assistenti AI cloud.
- **Tieni tutto in `~/WRDS_T1/`**, fuori dalla cartella del progetto.
- **Esegui il comando** del §2 nel **Terminale di macOS**.
- Il comando stampa **solo aggregati**. Anche questi vanno condivisi solo se la licenza lo permette.

## 1. Download WRDS: istruzioni esatte (SPX, agosto 2025)

Tre interrogazioni, tutte con **formato di uscita CSV** (testo delimitato da virgole; `.csv.gz` va bene). Se il modulo chiede il formato delle date, scegli **YYYY-MM-DD**; sono accettati anche YYYYMMDD e DDMONYYYY.

**Non aggiungere filtri oltre a quelli indicati.** La selezione del campione la fa l'adapter: conta ogni esclusione per motivo e usa le righe escluse per i controlli di coerenza. Per esempio, le SPX mensili AM servono a verificare la codifica di `am_settlement`.

### 1.1 Option Prices → `~/WRDS_T1/raw/option_prices.csv`

| Impostazione | Valore |
|---|---|
| Tabella | OptionMetrics → IvyDB US → **Option Prices** |
| Date | **2025-08-01 → 2025-08-29** |
| Codice | **SECID = 108105** |
| Filtri aggiuntivi | Nessuno: tutte le scadenze, call e put, AM e PM, SPX e SPXW |
| Campi (tutti i 20) | secid, date, optionid, symbol, exdate, cp_flag, strike_price, best_bid, best_offer, volume, open_interest, impl_volatility, exercise_style, index_flag, am_set_flag, am_settlement, forward_price, contract_size, expiry_indicator, div_convention |
| Formato | CSV (eventualmente gzip) |

### 1.2 Forward Price → `~/WRDS_T1/raw/forward_price.csv`

| Impostazione | Valore |
|---|---|
| Tabella | OptionMetrics → IvyDB US → **Forward Price** |
| Date | **2025-08-01 → 2025-08-29** |
| Codice | **SECID = 108105** |
| Filtri aggiuntivi | Nessuno |
| Campi (tutti i 10) | secid, date, expiration, amsettlement, forwardprice, div_convention, exercise_style, am_set_flag, ticker, index_flag |
| Formato | CSV |

### 1.3 Zero Coupon Yield Curve → `~/WRDS_T1/raw/zero_curve.csv`

| Impostazione | Valore |
|---|---|
| Tabella | OptionMetrics → IvyDB US → **Zero Coupon Yield Curve** |
| Date | **2025-08-01 → 2025-08-29** |
| Codice | Nessuno |
| Filtri aggiuntivi | Nessuno: tutte le scadenze (`days`). Servono nodi fino ad almeno 91 giorni |
| Campi (tutti e 3) | date, days, rate |
| Formato | CSV |

Se WRDS divide l'estrazione in più file, uniscili mantenendo una sola riga di intestazione, oppure chiedi una sola estrazione per tabella.

## 2. Comando unico (in locale, nel Terminale)

```bash
cd AI_Derivatives_Assistant_GitHub   # repository root
```

```bash
python t1.py optionmetrics --config t1_system/configs/spx_aug2025_research.toml --options ~/WRDS_T1/raw/option_prices.csv --forward ~/WRDS_T1/raw/forward_price.csv --zero ~/WRDS_T1/raw/zero_curve.csv --out ~/WRDS_T1/t1_output_aug2025
```

**Esito OK** (codice 0). Il comando stampa solo aggregati: esclusioni per motivo, conteggi di stati e flag, unità del tasso usata, esito di ogni controllo, accordo dei solver di controllo. In `~/WRDS_T1/t1_output_aug2025/` trovi:

- `t1_iv_optionmetrics.{csv,json,parquet}`: una riga per opzione del campione, con:
  - σ denaro/medio/lettera;
  - `sigma_mid_brent` e `sigma_mid_thiophene_core`;
  - forward, D, tasso zero, T, flag, `om_iv_diff_mid`.
- `t1_iv_optionmetrics_manifest.json`: impronte dei file, mappatura delle colonne, controlli, tabulazioni, configurazione.

**Errori negli input** (codice 3, `status: INPUT_ERROR`): file non trovato o colonne obbligatorie assenti. Il messaggio nomina il file e la colonna, mai i valori.

**Controlli falliti** (codice 2, `status: CHECKS_FAILED`):

- **nessuna IV viene esportata**;
- si scrive solo `t1_iv_optionmetrics_CHECKS_FAILED.json`, con aggregati e l'elenco dei controlli falliti (§4);
- a schermo, per ogni controllo fallito: valore, soglia e un'indicazione `hint` su cosa verificare.

Prova senza dati reali:

```bash
python t1.py optionmetrics --synthetic spx_aug2025 --config t1_system/configs/spx_aug2025_research.toml --out examples/outputs/spx_aug2025_synthetic
```

## 3. Convenzioni: cosa è verificato e da quale fonte

**Fonti consultate il 2026-11-17:**

- **[M]** *IvyDB US File and Data Reference Manual*, v5.0, rev. 01/12/2021, OptionMetrics LLC.
  - Copia pubblica nella biblioteca della Tsinghua University: `https://lib.tsinghua.edu.cn/PDF/OptionMetricsshiyongzhinan.pdf`, SHA-256 `ccaac249…1c2baf`.
  - Il documento è marcato come proprietario: qui sono citate solo pagine e contenuti in sintesi.
  - Una versione più recente potrebbe esistere su WRDS (*Manuals & Overviews*), ma non è stata consultata.
- **[C]** Cboe, specifiche SPX Weeklys (SPXW): radice SPXW, esercizio europeo, regolamento PM, scadenze dal lunedì al venerdì.
- **[N]** NYSE, *Holidays & Trading Hours*: chiusure anticipate alle 13:00 ET il 3/7, il 28/11 e il 24/12/2025.
  - Con osservazioni dall'1 al 29/8 e scadenze da 7 a 90 giorni, le scadenze possibili vanno dall'8/8 al 27/11/2025: **nessuna** cade in una chiusura anticipata.
  - La regola resta comunque attiva ed è testata.
- **[F]** Federal Reserve, comunicato FOMC del 30/7/2025: fed funds **mantenuti al 4.25–4.50%** per tutto agosto. Il taglio successivo è del 17/9/2025.
  - Da qui l'intervallo plausibile [2%, 7%] per i tassi zero fino a un anno, in cui le letture percentuale (4.x) e decimale (0.04x) sono disgiunte.
- **[W]** Nomi dei campi verificati dalla studentessa nell'interfaccia WRDS.

| Convenzione | Regola applicata | Stato | Fonte |
|---|---|---|---|
| Nomi dei campi | Come nel §1 | VERIFICATO | [W] |
| Strike | strike_price / 1000 | VERIFICATO | [W]; [M] p. 19 |
| cp_flag | C = call, P = put | VERIFICATO | [M] p. 19 |
| Istante delle quotazioni | best bid/offer delle **15:59 ET** (dal 30/7/2009) | VERIFICATO | [M] pp. 4, 19, 38 |
| Prezzo per unità di sottostante | Il mid entra direttamente in Black-Scholes con S e K per unità | Verificato indirettamente; controllo P1 | [M] p. 35 |
| `am_settlement` / `amsettlement` | **1** = scadenza all'apertura (AM), **0** = alla chiusura (PM) dell'ultimo giorno di negoziazione | VERIFICATO; codifica controllata sui dati (C2, C3, C5) | [M] pp. 20, 22 |
| `am_set_flag` | Non usato: solo tabulato nel manifest | **NON VERIFICATO**: campo non descritto | — |
| SPXW | Europee, regolamento PM, scadenze giornaliere | VERIFICATO | [C] |
| Radice del contratto | Letta dal `symbol` in formato OSI, accettata **solo** se data, C/P e strike del simbolo coincidono con exdate, cp_flag e strike_price | Formato **NON documentato**; controllo C4 bloccante | — |
| `exercise_style` | E europeo, A americano, ? sconosciuto | VERIFICATO; controllo C7 | [M] p. 17 |
| `expiry_indicator` | vuoto = terzo venerdì (o sconosciuto), w = settimanale, d = giornaliera, m = fine mese | VERIFICATO; solo informativo | [M] p. 21 |
| `index_flag` | 1 = indice | VERIFICATO; controllo C8 | [M] p. 6 |
| `div_convention` | I = rendimento implicito continuo (atteso per SPX) | VERIFICATO; solo tabulato | [M] pp. 17, 34 |
| `contract_size` | Standard 100 (moltiplicatore SPX 100) | VERIFICATO | [M] p. 20; [C] |
| `impl_volatility` | −99.99 = non calcolata → `OM_IV_MISSING` | VERIFICATO | [M] p. 39 |
| `forwardprice` | Uno per (security, expiration, AMSettlement): close + interesse − dividendi proiettati | VERIFICATO | [M] p. 22 |
| Forward della tabella opzioni | Solo controllo incrociato (il manuale v5.0 lo dichiara rimosso da Option_Price; WRDS lo espone) | **NON VERIFICATO** | [M] p. 3 |
| Curva zero: tasso | Continuo; **base Actual/365**; interpolazione **lineare** tra i due nodi più vicini | VERIFICATO | [M] pp. 23, 33 |
| Curva zero: `days` | Giorni a scadenza; t = T·365 | VERIFICATO | [M] pp. 23, 33 |
| Curva zero: **unità di `rate`** | `rate_unit = "verify"`: si sceglie percentuale o decimale **solo** se una sola lettura della mediana cade in [2%, 7%], altrimenti l'elaborazione si ferma (C1) | **NON VERIFICATO** dal manuale; determinata dai dati con un criterio dichiarato | [M] p. 23; [F] |
| Metodo della curva nel 2025 | Usata così com'è fornita | **NON VERIFICATO**: [M] descrive LIBOR + Eurodollar (pre-2021); nel 2022 OptionMetrics ha annunciato curve basate su tassi overnight e implicite. Non è chiaro come sia costruita la tabella Zero_Curve nel 2025 | [M] p. 33 |
| Istante di scadenza PM | Exdate alle **16:00 ET** ("market close"); nelle chiusure anticipate NYSE alle 13:00 | "Alla chiusura" VERIFICATO; l'orario 16:00 **NON documentato** da [M] | [M] p. 20; [N] |
| Osservazioni in giorni di chiusura anticipata | Bloccate (`EARLY_CLOSE_OBSERVATION`): l'orario di rilevazione OM non è documentato | — | [N] |
| Tempo a scadenza | ACT/365F tra istanti UTC (15:59 ET → scadenza) | Scelta del modello T1 | — |
| Fattore di sconto | D = exp(−r(T)·T) | Coerente con [M] p. 35 (r continuo) | [M] |

**Impatto delle incertezze residue sull'istante di scadenza.** Se la scadenza effettiva fosse alle 16:15 invece che alle 16:00, con 7 giorni ΔT/T ≈ 0.15%. Poiché σ ∝ 1/√T a prezzo fisso, ne segue Δσ/σ ≈ 0.07%. L'effetto decresce con la scadenza. Il controllo P3 (accordo con l'IV di OptionMetrics) segnalerebbe differenze sistematiche più grandi.

**Asincronia.** Le quotazioni sono delle 15:59, mentre il forward di OptionMetrics si basa sulla chiusura ufficiale del sottostante ([M] pp. 22, 38). È una caratteristica dei dati: è documentata e non viene corretta.

## 4. Controlli che fanno fallire l'elaborazione in modo sicuro

Si applicano con `strict.enabled = true`, come nella configurazione di ricerca. Prima dell'inversione (C) e dopo (P):

| Controllo | Che cosa verifica | Soglia |
|---|---|---|
| C1_rate_unit | Unità di `rate` determinata in modo univoco dall'intervallo atteso | Una sola lettura plausibile |
| C2_settlement_codes | Codici `am_settlement` delle opzioni candidate (SECID e date) solo 0/1 | 0 codici ignoti |
| C3_forward_settlement_codes | Codici `amsettlement` della tabella forward solo 0/1 | 0 |
| C4_symbol_root | Radice verificabile dal simbolo | ≥ 99% dei candidati |
| C5_cboe_consistency | Le SPXW risultano PM e le SPX mensili (indicatore vuoto) AM: verifica empirica della codifica | 0 incoerenze |
| C6_sample_nonempty | Campione non vuoto | > 0 |
| C7_european | Tutte le opzioni del campione hanno esercizio E | 0 eccezioni |
| C8_index_flag | index_flag = 1 | 0 eccezioni |
| C9_curve_coverage | Curva valida per ogni data e fino a dte_max | Nessuna data scoperta |
| C10_forward_match | Forward PM abbinato con chiave completa | ≥ 95% |
| P1_prices_per_unit | Quotazioni oltre il limite di non arbitraggio (prezzi per contratto?) | ≤ 0.5% |
| P2_sigma_plausible | Mediana di σ_mid | in [3%, 150%] |
| P3_om_iv_agreement | Mediana di \|σ_mid − impl_volatility OM\| | ≤ 0.02 |
| P4_control_brent / _thiophene_core | Accordo dei solver di controllo con production | ≤ 1e-8 |

## 5. Campione e scelte di ricerca (configurazione `spx_aug2025_research.toml`)

- **Sottostante**: SPX (SECID 108105), solo opzioni europee.
- **Campione omogeneo**: radice **SPXW** verificata dal simbolo e **regolamento PM** (`am_settlement = 0`).
- **Periodo**: date di osservazione dal 2025-08-01 al 2025-08-29, cioè fino al venerdì 29/8, prima della festività del Labor Day.
- **Scadenze**: 7 ≤ exdate − date ≤ 90 giorni di calendario.
- **Righe escluse**: contate per motivo (`secid`, `date`, `settlement_not_PM`, `settlement_unknown`, `root_not_in_sample`, `root_unverified`, `dte_below_min`, `dte_above_max`).
- **Quotazioni**: call e put; per ogni strike si tiene la gamba **OTM rispetto al forward abbinato** (call se K ≥ F).
- **Prezzo**: il **mid** è il prezzo primario; σ(bid) e σ(ask) danno l'intervallo.
- **Forward**: OptionMetrics Forward Price (PM). **Sconto**: curva zero OptionMetrics.
- **Solver**: `production`. Controlli numerici con `brent` e `thiophene_core` sullo stesso mid.

## 6. Cosa è testato e cosa resta da verificare

**Testato** su fixture sintetiche:
- `t1_system/tests/test_optionmetrics.py`: adapter generico.
- `t1_system/tests/test_spx_research.py`: configurazione di ricerca e fallimenti sicuri.

Copertura:
- esclusioni contate esattamente per motivo;
- campione SPXW PM con 7–90 giorni;
- forward PM, mai AM, sulla stessa exdate;
- selezione OTM rispetto al forward;
- σ ricostruita a 1e-12 con intervallo denaro/lettera;
- Brent e ThiopheneIV-core entro 1e-14;
- estremi della finestra (6 e 91 giorni esclusi, 7 e 90 inclusi);
- date fuori periodo (31/7 e 2/9);
- SPX AM e SPXW PM sulla stessa exdate (15/8 e 19/9);
- cambio dell'ora legale (2/11/2025);
- regola delle chiusure anticipate;
- nessun identificativo di contratto nell'output del comando;
- errori negli input (codice 3);
- **test di fallimento sicuro**: unità del tasso sbagliata o ambigua, codici di regolamento ignoti o invertiti, simboli non verificabili, curva mancante o corta, opzioni non europee, forward mancanti, prezzi per contratto, disaccordo con l'IV di OptionMetrics, campione vuoto, uscita del comando con codice 2.

**Da verificare sul primo estratto reale** (in locale; i controlli si fermano se qualcosa non torna):

1. Formato effettivo del `symbol` (C4).
2. Unità di `rate` (C1: il rapporto riporta la mediana e la lettura scelta).
3. Significato di `am_set_flag`: tabulato contro `am_settlement` nel manifest (`report_only_crosstab_options`).
4. Metodo della curva zero nel 2025 e accordo con l'IV di OptionMetrics (P3: guarda la distribuzione di `om_iv_diff_mid`, non solo la mediana).
5. Orario di scadenza PM: 16:00 assunto. Effetto stimato al massimo intorno allo 0.07% relativo su σ a 7 giorni.
6. Prestazioni sull'intero mese: la stima è di circa 5·10⁵ righe al minuto su dati sintetici.

## 7. Valutazione empirica finale di T1 (`t1.py om-report`, in locale)

Il comando legge i risultati di `t1.py optionmetrics` **in sola lettura** e scrive in un'**altra** cartella `om_report.md` e `om_report.json`. Rifiuta di scrivere dentro la cartella dei risultati.

```bash
python t1.py om-report --results ~/Desktop/WRDS_T1_results --out ~/Desktop/WRDS_T1_report_aug2025
```

La cartella `--results` deve contenere `t1_iv_optionmetrics.parquet` (oppure `.csv`) e `t1_iv_optionmetrics_manifest.json`. Codici di uscita: 0 OK; 3 input errati, cioè cartella o file mancanti o colonne assenti.

| Sezione | Contenuto |
|---|---|
| A | Provenienza: versione del motore, impronte dei file, esito dei 15 controlli |
| B | Conteggi del campione e dei flag |
| C | Accordo con `impl_volatility` di OptionMetrics, con diagnostica della convenzione di tempo (T = dte/365, come OM per le PM) |
| D | Accordo per gruppi: moneyness ln(K/F), DTE, call/put, volume, spread relativo, bid nullo, tabella moneyness × DTE |
| E | Diagnostica numerica: stati, percorsi del solver, κ, errore stimato, residuo, solver di controllo |
| F | Accuratezza contro l'inversione esatta (mpmath, 40 cifre) su un campione casuale: C1, C2, E_iv, ulp per i 6 solver |
| G | Tempi per chiamata dei 6 solver (Python, stessa macchina) |

Dettagli della sezione C:
- distribuzione di σ_mid − IV OM: media, mediana, MAD, quantili, |diff| fino a p99.9, quote sotto le soglie 1e-4, 1e-3, 5e-3 e 1e-2;
- quota di IV OM dentro l'intervallo [σ_bid, σ_ask].

**Riservatezza.**
- Nessuna riga, identificativo, simbolo, data, strike o prezzo di singole opzioni.
- Celle con meno di `--min-cell` osservazioni (default 10) soppresse.
- Sono riportate statistiche derivate (differenze di volatilità, quote, quantili, tempi). **Decidi tu**, secondo la licenza, cosa condividere.

**Opzioni.**
- `--reference-sample` (default 2000; 0 = tutte): il confronto con mpmath richiede circa 1 ms per opzione e per solver.
- `--timing-sample` (default 20000; 0 = tutte).
- `--min-cell`, `--seed`.

**Durata stimata** su circa 110 000 opzioni con i default: circa un minuto.

**Come leggere i risultati.**
- **Accordo con OptionMetrics (C, D).** Valuta la coerenza delle convenzioni, non l'accuratezza del solver. OptionMetrics inverte lo stesso mid, ma con convenzioni proprie: T in giorni, S e q, quotazioni delle 15:59. La diagnostica con T = dte/365 mostra quanta parte della differenza viene dalla convenzione di tempo.
- **Accuratezza numerica (F).** Si misura solo contro mpmath.
- **Accordo fra solver** (P4 e controlli). Mostra coerenza numerica fra implementazioni che condividono la normalizzazione: non è una prova indipendente.
- **Tempi (G).** Sono in Python e non sono confrontabili con le latenze del paper.
