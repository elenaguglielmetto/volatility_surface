# Valutazione architetture T2: risultati

*25 domande (dataset t2-1.0). Punteggio primario = frazione dei punti di rubrica a base 'source', 'tool' o 'abstain' assegnati da 4 valutatori ciechi (sottoagenti Claude), da controllare a cura dell'autore. IC 95% bootstrap sulle domande (10 000 ricampionamenti).*

| Architettura | Primario | IC 95% | Diff. dalla migliore (IC 95%) | Con deduzioni | Errori gravi | Errori di citazione (valutatori) | Pagine inesistenti / citazioni non trovate (auto) | Strumento esatto |
|---|---|---|---|---|---|---|---|---|
| direct | 1.000 | [1.000, 1.000] | 0.000 [0.000, 0.000] | 1.000 | 0 | 0 | 0 / 17 di 46 | 3/3 |
| rag | 1.000 | [1.000, 1.000] | 0.000 [0.000, 0.000] | 1.000 | 0 | 4 | 0 / 17 di 53 | 3/3 |
| cag | 0.992 | [0.976, 1.000] | 0.008 [0.000, 0.024] | 0.992 | 0 | 0 | 0 / 16 di 60 | 3/3 |
| kag | 0.958 | [0.900, 1.000] | 0.042 [0.000, 0.100] | 0.958 | 0 | 1 | 0 / 19 di 57 | 3/3 |

## Per categoria (punteggio primario medio)

| Architettura | XP | TL | CI | AS |
|---|---|---|---|---|
| direct | 1.00 | 1.00 | 1.00 | 1.00 |
| rag | 1.00 | 1.00 | 1.00 | 1.00 |
| cag | 0.99 | 1.00 | 1.00 | 1.00 |
| kag | 0.96 | 1.00 | 1.00 | 0.88 |

## Risorse (metadati dei sottoagenti; somma delle due metà)

| Architettura | Token | Chiamate a strumenti | Durata (s) |
|---|---|---|---|
| direct | 279679 | 62 | 384 |
| rag | 283891 | 29 | 235 |
| cag | 455549 | 32 | 273 |
| kag | 304064 | 38 | 285 |
