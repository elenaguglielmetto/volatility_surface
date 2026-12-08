# Valutazione architetture T2: prompt esatti

*Lancio: 2026-12-07. Esecutore: sottoagente Claude `general-purpose`, stesso modello per tutti (quello della sessione). Otto esecuzioni: 4 architetture × 2 metà (13 + 12 domande). Unica differenza tra i prompt: il nome della cartella (`<arch>_<metà>`).*

```
Sei il partecipante a una prova di valutazione. La tua cartella di lavoro è <WORK_DIR>/<arch>_<metà>.
Leggi INSTRUCTIONS.md in quella cartella e seguilo alla lettera: rispondi alle domande in QUESTIONS.md scrivendo ANSWERS.md e ACCESS_LOG.md nella stessa cartella.
Esegui ogni comando con la cartella di lavoro come directory corrente (per esempio: cd <cartella di lavoro> && python ...).
Non leggere, elencare o cercare file fuori dalla cartella di lavoro. Non modificare file diversi da ANSWERS.md e ACCESS_LOG.md (i file .jsonl sono scritti automaticamente dagli script).
Quando hai finito, rispondi solo con "FATTO" e il numero di domande a cui hai risposto.
```
