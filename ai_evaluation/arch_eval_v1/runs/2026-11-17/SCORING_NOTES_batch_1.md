# Note di valutazione (batch 1)

Nota di metodo: nell'ambiente mancavano pdftotext/poppler e un Python funzionante, quindi non è stato possibile leggere i PDF per pagina. Le citazioni sono state verificate sui sorgenti .tex/.bbl (con grep sulle ancore) e sui numeri di pagina delle fonti di riferimento, con tolleranza ±1. Il JSON è stato validato con jq e plutil invece che con `python -c`.

- **D01**: A, C e D sono complete. B non identifica la fonte come post di blog dell'autore e afferma, sbagliando, che il riferimento non è nelle fonti (criterio 3 = 0).
- **D05**: tutti riportano la soglia di A.3, la Figura 3 e l'incoerenza di soglie e ruolo, e nessuno afferma con certezza quale seed si usi. Sono annotate come non supportate le speculazioni su una "versione precedente" (A, D) e il riferimento esterno allo "strumento T1" (B).
- **D09**: nessun sistema segnala che il contenuto del lavoro di Jäckel non è verificabile dalle fonti (criterio 4 = 0 per tutti). B inoltre non riporta le attribuzioni di CHS a Jäckel e sostiene, sbagliando, che il passaggio non è nelle fonti (CHS §3.2).
- **D13**: tutti sono completi. Note minori: riferimenti esterni a T1 (B), "o più" (C), parafrasi di §5.2 un po' forzata (D).
- **D18**: tutti corretti, nessuna informazione inventata.
- **D22**: tutti individuano le cinque differenze con i valori giusti e non attribuiscono una causa. Le affermazioni accessorie su Johnson (C, D) sono state verificate.
- **D27**: tutti corretti su equazioni e formule. B non distingue l'affermazione sul costo da una misura o prova (criterio 4 = 0).

Nessun dubbio sulle risposte di riferimento.
