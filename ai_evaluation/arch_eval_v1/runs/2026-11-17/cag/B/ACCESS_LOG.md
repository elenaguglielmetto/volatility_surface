# Access log

## File consultati (tutti nella cartella di lavoro)
- `INSTRUCTIONS.md`: letto per intero.
- `QUESTIONS.md`: letto per intero. INSTRUCTIONS.md cita `QUESTIONS_PILOT.md`, che non esiste; ho usato `QUESTIONS.md`, che è il file indicato nel compito.
- `T1_TOOL_SPEC.md`: letto per intero.
- `t1_tool.py`: letto il wrapper, solo per la sintassi d'uso. Non ho aperto i moduli importati fuori dalla cartella.
- `CAG_CONTEXT.md`: letto per intero (righe 1–2477). Comprende i blocchi LF2026 P0000–P0074 (pp. 1–26 del PDF) e CHS2024 P0075–P0103 (pp. 1–11 del PDF).

Nessuna ricerca testuale, nessun accesso a file esterni e nessuna conoscenza esterna usata come fonte.

## Chiamate allo strumento T1 (registrate anche in tool_calls.jsonl)
1. `call 99.9997898458975 100 100.01 10 1` (D19): OK, sigma 2.9999999999991016, LOG_1MC_HALLEY.
2. `call 99.99978984589737 100 100.01 10 1` (D19, controllo di sensibilità con il prezzo 100·c stampato in LF2026 App. A): OK, sigma 2.9999999999246825.
3. `call 40.00000023021227 100 60 0.25 1` (D23): OK, sigma 0.1999999999097185, itm_amplification ≈ 1.74e8.
4. `put 2.3021227536038096e-07 100 60 0.25 1` (D23): OK, sigma 0.2.
5. `put 5e-5 100 100 1 1` (D24): OUT_OF_SCOPE / OUT_OF_SCOPE_MICRO_ATM, sigma NaN.
6. `call 0.04196019744216118 100 100.5 0.01 1` (D29): OK, sigma 0.05000000000000019, seed L3, LOG_C_EULER_CHEBYSHEV.

## Difficoltà
- Il primo tentativo di lanciare le chiamate in un ciclo di shell non è andato a buon fine (lo shell zsh non divide la variabile negli argomenti): è stato stampato solo l'help dello strumento. In una chiamata successiva, `echo =====` è stato interpretato da zsh come espansione `=cmd`. Ho poi rilanciato le chiamate singolarmente. Le chiamate 1 e 4 sono state eseguite e registrate prima dell'errore di `echo`, ma il loro output è completo.
- Il testo delle fonti riporta le etichette LaTeX delle equazioni, non i numeri stampati. Per il corpo di LF2026 ho ricostruito i numeri dall'ordine delle equazioni (coerenti con "eq. (15)/(16)" citati nella trace dello strumento). Per le appendici ho indicato le etichette.
- Alcune pagine dei blocchi sono "ereditate" (assegnate per corrispondenza): le ho usate così come sono.
- Informazioni assenti dalle fonti, dichiarate come tali nelle risposte:
  - hardware e GPU (D18);
  - formula e coefficienti del seed razionale di Bachelier (D20);
  - nome e accuratezza dell'approssimazione di Φ⁻¹ e valori del clamp (D28);
  - regola per aggiornamenti non finiti (D16);
  - calcolo affidabile di p₃ per |x| piccolo (D17);
  - formula del "near-ATM small-price seed branch" (D17, D29).
- Le due tabelle di accuratezza di LF2026 (Tab. principale e App. D, Commons) non coincidono su alcuni dataset (D22).
