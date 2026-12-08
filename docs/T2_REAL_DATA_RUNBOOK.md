# T2 sui dati reali: comandi da eseguire in locale

*I dati WRDS/OptionMetrics sono soggetti a licenza e non sono nel repository. Questi comandi si eseguono in locale; a schermo stampano solo aggregati. I file per scadenza restano nella cartella `--out`, in locale, e non vanno pubblicati.*

## Che cosa serve

Basta la cartella dei risultati T1 prodotta da `python t1.py optionmetrics` (vedi `docs/T1_OPTIONMETRICS.md`): non servono nuovi download.
- **Entrambe le gambe di ogni strike.** La cartella contiene la gamba OTM con la IV e la gamba ITM con i prezzi bid/ask (`selected = False`, flag `NOT_SELECTED_ITM_LEG`). Per la parità servono proprio le coppie call/put.
- **Forward e sconto.** Contiene anche il forward OptionMetrics e lo sconto della curva zero per ogni scadenza.
- **Prova senza dati reali.** Lo stesso formato si ottiene dall'uscita sintetica di T1 in `examples/outputs/spx_aug2025_synthetic`.

## Comandi

Si eseguono dalla cartella del repository. `<T1_RESULTS>` è la cartella dei risultati T1.

1. Confronto dei forward e conseguenze su IV e griglia:

```bash
python -m t2_grid forward-compare --results <T1_RESULTS> --out <OUT_DIR>/T2_forward_compare
```

2. Griglia con il forward dalla parità (default; IV ricalcolate dagli stessi prezzi):

```bash
python -m t2_grid grid --results <T1_RESULTS> --out <OUT_DIR>/T2_grid_parity
```

3. Griglia con il forward OptionMetrics (percorso T1, per confronto):

```bash
python -m t2_grid grid --results <T1_RESULTS> --out <OUT_DIR>/T2_grid_om --forward given
```

4. Confronto tra k e delta:
   - interpolazione della smile (leave-one-out);
   - delta di riferimento contro delta di mercato.

```bash
python -m t2_grid compare-coordinates --results <T1_RESULTS> --out <OUT_DIR>/T2_compare_coordinates
```

## Che cosa si può condividere

- **Sì:** solo il testo stampato a schermo (JSON di aggregati: conteggi, quantili, quote di nodi pieni, conteggi di violazioni).
- **No:** i file CSV/Parquet della cartella `--out`. Contengono valori per scadenza derivati dai dati in licenza.

## Esito

Eseguiti in locale il 2026-12-03 sul campione di agosto 2025. I risultati derivano dai dati in licenza e non sono inclusi in questo repository; le decisioni che ne sono seguite sono in `docs/T2_DECISIONS.md` (T2-D2, T2-D3, T2-D9, T2-D10).
