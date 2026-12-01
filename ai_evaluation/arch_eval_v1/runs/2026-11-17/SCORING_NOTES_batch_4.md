# Note di valutazione (batch 4)

Verifica: i PDF non erano renderizzabili (manca poppler; manca Python nell'ambiente), quindi le citazioni sono state controllate sui sorgenti .tex (BSIV-Bounds.tex = CHS2024, thiophene_iv_mdpi.tex = LF2026). Le pagine sono state accettate se coerenti con le fonti di riferimento (+-1). La validazione JSON è stata fatta con JSON.parse (JavaScript for Automation), perché `python` non è disponibile.

- **D04**: tutti i sistemi identificano Newton sul log-prezzo, la condizione sigma0 <= sigma, l'argomento Lemma 2 -> concavità e l'imprecisione della sintesi di LF; tutti dicono che ThiopheneIV non usa Newton. Punteggio pieno a tutti.
- **D08**: tutti corretti su Remark CHS, (A5), (A6) e soglia, e sul fatto che (A6) non è derivata né provata come lower bound. Nessun sistema commenta la soglia 1e-4 come non giustificata (criterio 4 assegnato a tutti in modo uniforme). B e D aggiungono una deduzione propria, marcata, che la serie troncata resta sotto il valore esatto. A usa la numerazione (E5)/(E6) invece di (A5)/(A6).
- **D12**: A, C, D riportano 29/177/29 (verificati nel sorgente), la definizione nextUp e i prezzi multiprecisione arrotondati. B dichiara erroneamente che la tabella principale non è disponibile e si astiene: 0 punti.
- **D17**: tutti corretti. Riserva sul riferimento: il paper menziona un "near-ATM small-price seed branch" (c <= 5e-4, |x| < 0.01) senza formula. A, C, D lo segnalano. B e D citano documentazione di uno "strumento T1" estranea ai paper (annotata come non supportata).
- **D21**: tutti completi e corretti (probabilità, radice, forma razionalizzata come stessa radice, corrispondenza dei simboli).
- **D25**: A, C, D completi. B afferma che CHS2024 non ha una dichiarazione di disponibilità del codice, mentre p. 11 riporta github.com/PyFE/PyfengForPapers (criteri 1 e 4 a 0).
- **D30**: tutti completi (Remark dopo il Theorem A1, scelta di condizionamento, Theorem A2 per Halley da qualsiasi v0 < v*).
