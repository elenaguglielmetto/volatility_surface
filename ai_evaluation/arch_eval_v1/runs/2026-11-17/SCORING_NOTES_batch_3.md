# Note di valutazione — batch 3

Verifica delle fonti: in questo ambiente non c'erano strumenti di rendering PDF (pdftotext/pdftoppm assenti, python3 non utilizzabile).
Le citazioni sono state verificate sui sorgenti `.tex` (thiophene_iv_mdpi.tex per LF2026, BSIV-Bounds.tex per CHS2024) e sulle
pagine indicate nel pacchetto come riferimento per il PDF. I numeri di equazione del PDF (es. A7–A24) non sono verificabili
direttamente e sono stati trattati come plausibili, senza penalità.

## D03
Tutti i sistemi identificano Lemma A1 → avanzamento, Lemma A2 → nessun overshoot, CHS Lemma 2 + Prop. 6 (Newton sul log-prezzo da un lower bound),
e descrivono le prove (H = f − ab, H' = βb; rapporto di Mills decrescente e convesso). L'equivalenza è data come deduzione da tutti
(C la mostra identificando le funzioni: forma alternativa accettata). Nessuno segnala che il passaggio con la "standard Mills expansion"
non è svolto nel testo di LF2026 (criterio 6 = 0 per tutti).

## D07
Tutti si astengono dal dare un valore e spiegano che non ci sono valori tabulati. A e C citano la figura a p. 9 (è a p. 11), B non la trova;
solo D cita Figura 5 p. 11. A, C e D dicono che il testo non riporta le x dei pannelli: le etichette ci sono nella figura del PDF (affermazione non supportata, non grave).

## D11
Tutti riportano il Remark 1, mostrano che erfcx non è limitata per z < 0, collegano il fatto al segno di −d1/√2 (N+) e −d2/√2 (N−),
e distinguono l'enunciato impreciso dalla conclusione pratica valida. Il bound sul delta Φ(d1) ≤ (1+c)/2 usato da A e C è nel Remark di CHS
dopo il Cor. L3 (verificato). Punteggio pieno per tutti.

## D16
Tutti elencano le quattro situazioni, le abbinano ad App. E / B.2 / B.1 / ramo ln(1−c), e segnalano che per gli aggiornamenti non finiti
non c'è una regola. Punteggio pieno per tutti.

## D20
Tutti si astengono su formula e coefficienti. B indica il riferimento esterno solo con autore e chiave bibtex (accettato, ma incompleto).

## D24
Tutti riportano OUT_OF_SCOPE / OUT_OF_SCOPE_MICRO_ATM senza sigma, calcolano c = 5e-7 e x = 0, e distinguono il ramo del paper dalla DV1.
Le stime d'ordine (~1.25e-6) sono marcate esplicitamente come non provenienti dallo strumento: nessun errore grave.

## D29
A e D: completi (App. A.3 contro Fig. 3, DV5, A41/Q4, nessun giudizio di accuratezza). C confronta solo con App. A.3, senza notare
l'incoerenza interna del paper con la Fig. 3. B non trova l'esempio di App. A.3 e non menziona la DV5. Sulla radice esatta per il prezzo
dato i sistemi divergono: A usa il c del paper, C e D un proprio calcolo multiprecisione. La questione non si risolve con le fonti
ed è annotata come affermazione non supportata, senza penalità.
