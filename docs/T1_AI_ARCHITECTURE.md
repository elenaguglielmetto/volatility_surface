# T1: architettura dell'assistente AI — valutazione e scelta

*2026-11-17. Punteggi assegnati da quattro valutatori automatici ciechi (sottoagenti Claude) e poi controllati dalla studentessa. Dataset v2.1.*

## Decisione

**Default: CAG** (`DEFAULT_ARCHITECTURE = "cag"` in `t1_system/__main__.py`), cioè il testo stampato completo delle due fonti T1 (LF2026, CHS2024) come contesto fisso, con lo strumento T1 vincolato e le verifiche di citazioni e numeri.

RAG e KAG restano disponibili con `--architecture rag|kag`. KAG in modalità `full` è utile per domande sul progetto (deviazioni, decisioni, test), che non erano oggetto della valutazione.

## Evidenza (`ai_evaluation/arch_eval_v1/RESULTS.md`)

- **Domande**: 27 domande primarie del dataset v2.1. AS03 e AS05 sono escluse (revisione umana aperta); AM05 è a parte, come analisi di sensibilità.
- **Esecuzione**: 4 architetture × 2 metà da 14 domande. Stesso esecutore (`model='opus'`), stesse regole, stesso strumento.
- **Valutazione**: 4 valutatori ciechi, uno per gruppo di 7 domande, senza la chiave delle lettere.

| Architettura | Punteggio primario | IC 95% | Differenza dalla migliore (IC 95%) | Errori gravi | Errori di citazione | Strumento | Token (totale) | Durata (s) |
|---|---|---|---|---|---|---|---|---|
| direct (accesso diretto ai PDF/LaTeX) | 0.977 | [0.949, 1.000] | — | 0 | 0 | 5/5 | 453 314 | 1186 |
| **cag** | 0.956 | [0.915, 0.988] | 0.022 [0.000, 0.056] | 0 | 5 | 5/5 | 340 766 | 616 |
| rag | 0.936 | [0.875, 0.983] | 0.041 [−0.009, 0.106] | 0 | 4 | 5/5 | 363 040 | 694 |
| kag (modalità paper) | 0.873 | [0.780, 0.950] | 0.104 [0.026, 0.198] | 0 | 3 | 5/5 | 418 612 | 838 |

### Lettura dei risultati

- **Nessuna architettura ha errori gravi.** Tutte eseguono correttamente lo strumento e riportano i valori attesi.
- **KAG è la sola peggiore della migliore** in modo statisticamente distinguibile: l'IC della differenza esclude 0.
  - Perde soprattutto nelle domande di citazione (CI 0.65).
  - Esempio, CI03: il recupero non ha trovato la Table 4 di LF2026, quindi KAG si è astenuta dichiarando la tabella assente.
  - Esempio, CI05: ha affermato erroneamente che CHS2024 non dichiara la disponibilità del codice.
- **direct, CAG e RAG non sono separabili** con 27 domande. L'IC della differenza CAG−direct tocca 0; quello di RAG−direct lo include.
- **Perché CAG come default, e non direct.**
  - "direct" nella valutazione era un agente che legge da sé PDF e LaTeX con più chiamate a strumenti. Non è una modalità di produzione di `t1.py ask`, che fa una o due chiamate al modello con un contesto preparato.
  - CAG è l'analogo implementato più vicino: tutto il testo delle fonti nel contesto.
  - Rispetto a direct, CAG usa il 25% di token in meno e circa metà del tempo.
- **Perché non RAG.** RAG ha un punteggio vicino, ma più errori di citazione: sezione o equazione mancanti, citazione delle sole etichette LaTeX. In più il suo recupero dipende dal glossario IT→EN, che ha un possibile bias (vedi sotto).
- **Errori residui di CAG.**
  - Numeri di equazione ricostruiti o sbagliati: (E2) invece di (A2), "(G4)" invece di (A28).
  - Pagine fuori di uno, cioè dentro la tolleranza.
  - Una figura citata a p. 9 invece che a p. 11.
  - Causa: il contesto è il LaTeX, non il PDF impaginato; le pagine sono assegnate per corrispondenza testuale.
  - Per questo l'orchestratore controlla le pagine e le frasi citate (`verify.check_citations`). Le verifiche non sostituiscono una lettura umana.

## Limiti (da leggere prima di citare questi risultati)

1. **Valutatori automatici.** Esecutore e valutatori sono sottoagenti dello stesso modello; i punteggi sono stati poi controllati dalla studentessa. Le risposte di riferimento sono quelle del dataset v2.1 (`ai_evaluation/dataset_v2/`).
2. **Un solo run per architettura.** L'incertezza è stimata solo per bootstrap sulle domande, non sulla variabilità del modello. Il pilota (`ai_evaluation/pilot_arch_v1/`, 10 domande) aveva dato direct = RAG = 44/46.
3. **Effetto soffitto.** Punteggi da 0.87 a 0.98 su un dataset di 27 domande: le differenze piccole non sono risolvibili.
4. **I valutatori non hanno potuto leggere i PDF per pagina.** Nel loro ambiente non c'erano estrattori PDF, quindi hanno verificato le citazioni sui sorgenti LaTeX e sulle pagine delle fonti di riferimento.
   - Il controllo automatico sui PDF (`verify.check_citations`) trova 0 pagine inesistenti per tutte le architetture.
   - Il conteggio delle "frasi non trovate" (39–81) **non è affidabile come metrica**: include parafrasi italiane tra virgolette, stati dello strumento, testo con markup LaTeX.
5. **Cache del provider per CAG non verificabile.** I sottoagenti non espongono i contatori di cache. Il codice per verificarla esiste (`backends.verify_cache_usage`), ma richiede un backend autenticato.
6. **Grafo KAG riscritto durante il run.** Il file del grafo è stato rigenerato (correzione dell'ordinamento deterministico) mentre gli agenti KAG erano in esecuzione. Le fonti e il codice di costruzione erano gli stessi, ma non è verificato che nessuna interrogazione abbia letto il file durante la riscrittura.
7. **Glossario RAG scritto conoscendo le domande.** Possibile bias ottimistico per RAG; non ne cambia la posizione.
8. **Vantaggi non uguagliabili.**
   - direct poteva vedere le figure dei PDF.
   - KAG ha una struttura derivata dalle schede curate.
   - L'isolamento degli agenti è per istruzione, verificato a posteriori sui log: nessun accesso sospetto.
9. **Modello esatto non verificabile** (alias `opus` dei sottoagenti).

## Riproduzione

- Spazi di lavoro: `t1_system/assistant/eval_harness.py` (`make`, `verify`).
- Prompt esatti: `ai_evaluation/arch_eval_v1/PROMPTS.md`.
- Raccolta, controlli e pacchetti ciechi: `collect_and_score.py collect WORK SCORER`.
- Analisi: `collect_and_score.py analyze SCORER usage.json`.
- Risposte, log, punteggi e note dei valutatori: `ai_evaluation/arch_eval_v1/runs/2026-11-17/`. Chiave delle lettere: `BLIND_KEY.json`.

## Con un modello reale

Senza backend, `t1.py ask` restituisce le prove e le esecuzioni dello strumento, senza generare testo. Per ottenere risposte generate:

- **CLI**: autenticare la CLI di Claude Code (`--backend cli`);
- **API**: installare `anthropic` e impostare `ANTHROPIC_API_KEY` (`--backend api`; codice non ancora eseguito).

Dopo l'attivazione conviene ripetere la valutazione con il backend reale, per verificare la cache CAG e la variabilità tra run.
