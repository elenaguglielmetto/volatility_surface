# Valutazione architetture v1: risultati

*27 domande primarie (dataset v2.1; AS03/AS05 escluse; AM05 a parte). Punteggio primario = frazione dei punti di rubrica a base 'source' o 'tool' assegnati da 4 valutatori ciechi (sottoagenti Claude). IC 95% bootstrap sulle domande (10 000 ricampionamenti). Punteggi assegnati da valutatori automatici e poi controllati dalla studentessa.*

| Architettura | Primario | IC 95% | Diff. dalla migliore (IC 95%) | Con deduzioni | Errori gravi | Errori di citazione (valutatori) | Pagine inesistenti / frasi non trovate (auto) | Strumento corretto | AM05 (sensibilità) |
|---|---|---|---|---|---|---|---|---|---|
| direct | 0.977 | [0.949, 1.000] | 0.000 [0.000, 0.000] | 0.978 | 0 | 0 | 0 / 39 | 5/5 | 1.00 |
| cag | 0.956 | [0.915, 0.988] | 0.022 [0.000, 0.056] | 0.960 | 0 | 5 | 0 / 44 | 5/5 | 1.00 |
| rag | 0.936 | [0.875, 0.983] | 0.041 [-0.009, 0.106] | 0.943 | 0 | 4 | 0 / 81 | 5/5 | 1.00 |
| kag | 0.873 | [0.780, 0.950] | 0.104 [0.026, 0.198] | 0.874 | 0 | 3 | 0 / 53 | 5/5 | 1.00 |

## Per categoria (punteggio primario medio)

| Architettura | XP | AS | CI | AM | AB | TL |
|---|---|---|---|---|---|---|
| direct | 0.94 | 1.00 | 1.00 | 1.00 | 1.00 | 0.95 |
| rag | 0.94 | 1.00 | 0.82 | 1.00 | 0.92 | 0.96 |
| cag | 0.94 | 1.00 | 0.93 | 1.00 | 0.92 | 0.95 |
| kag | 0.91 | 0.94 | 0.65 | 1.00 | 0.92 | 0.88 |

## Risorse (dai metadati dei sottoagenti; somma delle due metà)

| Architettura | Token | Chiamate a strumenti | Durata (s) |
|---|---|---|---|
| direct | 453314 | 61 | 1186 |
| rag | 363040 | 53 | 694 |
| cag | 340766 | 21 | 616 |
| kag | 418612 | 64 | 838 |
