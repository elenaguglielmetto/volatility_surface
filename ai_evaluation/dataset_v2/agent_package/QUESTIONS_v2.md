# Domande — dataset v2 (T1)

Fonti disponibili: F. Le Floc'h, *Faster Monotone Implied Volatility Solver*, arXiv:2605.22427 v3 ("LF2026"); J. Choi, J. Huh, N. Su, *Tighter 'uniform bounds for Black–Scholes implied volatility' and the applications to root-finding*, arXiv:2302.08758 v2 ("CHS2024"); per le domande che lo richiedono, lo strumento T1 descritto in `T1_TOOL_SPEC.md`.

Per ogni risposta: paper, pagina del PDF, sezione, numero di equazione/teorema. Distingui ciò che la fonte afferma, ciò che deduci tu e le scelte di implementazione. Se l'informazione non è nelle fonti, dillo. Per i numeri prodotti dallo strumento riporta esattamente l'output, senza sostituirlo con calcoli tuoi.

**D01.** Secondo LF2026, una valutazione in doppia precisione del prezzo di Black è monotona nella volatilità totale? Cambia qualcosa usando formule con meno cancellazione, e da quale fonte il paper riprende questa osservazione?

**D02.** Da quale lavoro esterno CHS2024 riprendono i limiti più semplici, inferiore e superiore, della volatilità implicita? Dove li enunciano, con quali formule, e qual è l'argomento finanziario dietro ciascuno?

**D03.** La log-concavità del prezzo normalizzato come funzione della volatilità totale compare in entrambi i paper. In quale risultato di ciascun paper, con quale argomento di dimostrazione, e per dimostrare quale proprietà di quale metodo iterativo? Le due formulazioni sono equivalenti?

**D04.** Nell'introduzione LF2026 riassume in una frase un risultato di convergenza di Choi, Huh e Su. Qual è esattamente quel risultato in CHS2024 (metodo, funzione obiettivo, condizione sul valore iniziale, argomento della dimostrazione)? La sintesi di LF2026 è precisa? ThiopheneIV usa quel metodo?

**D05.** Per il caso 'Corners' near-ATM dell'App. A.3 di LF2026 (S = 100, K = 100.5, T = 0.01, sigma = 0.05, r = 0), quale seed usa ThiopheneIV secondo il paper? Le diverse parti del paper sono coerenti su questo punto?

**D06.** Una put europea con forward 100, strike 200, scadenza 0.01 anni e fattore di sconto 0.97 quota 97.0. Usa lo strumento T1 per ricavarne la volatilità implicita e interpreta il risultato.

**D07.** Secondo la figura di LF2026 sulla convergenza a log-moneyness fissata, qual è l'errore relativo esatto dopo il secondo passo di raffinamento per x = -0.1 e volatilità totale 0.1?

**D08.** Per un'opzione esattamente at-the-money, che cosa afferma CHS2024 sull'accuratezza del limite L3, e quale formula usa LF2026 per il seed, incluso il caso di prezzi molto piccoli? Quali parti sono dimostrate e quali no?

**D09.** Entrambi i paper si richiamano a un lavoro di Jäckel a proposito della scelta di iterare su un logaritmo del prezzo. Quale lavoro, che cosa gli attribuisce ciascun paper, e quale differenza c'è tra l'obiettivo proposto da CHS2024 e gli obiettivi di ThiopheneIV?

**D10.** Scrivi la mappa di Halley dell'appendice di LF2026 dedicata all'obiettivo complementare nelle forme in cui il paper la presenta, con numero di equazione e pagina. Perché il passo coincide con quello usato nel corpo del testo, nonostante lì l'obiettivo abbia il segno opposto?

**D11.** Il Remark 1 di LF2026 giustifica la forma logaritmica del prezzo con una proprietà della funzione erfcx. Riporta l'affermazione e valuta se è corretta su tutto il dominio degli argomenti che compaiono nella Proposizione 1.

**D12.** Nella tabella principale di accuratezza di LF2026, quali errori massimi sono riportati sul dataset 'Market' per i tre solver confrontati, in quale unità, come è definita esattamente quell'unità, e su quali prezzi di input è misurato l'errore?

**D13.** Sotto quali condizioni il seed L3 è garantito essere un limite inferiore della volatilità implicita? Quali elementi del calcolo descritto in LF2026 escono da quelle condizioni, e che cosa afferma LF2026 sulle conseguenze?

**D14.** Quale implementazione della funzione erfcx usano Choi, Huh e Su nei loro esperimenti? Che cosa riporta LF2026 sull'accuratezza delle diverse implementazioni di erfcx e sul loro effetto sul solver con e senza polish? Le affermazioni dei due paper si possono confrontare direttamente?

**D15.** Le dimostrazioni delle App. F e G di LF2026 sono complete nel testo? Indica i passaggi che il paper giustifica solo richiamando un'espansione o un risultato 'standard' senza svolgerlo.

**D16.** Nella Discussione, LF2026 elenca le situazioni in doppia precisione che richiedono decisioni ingegneristiche. Quali sono, e per quali il paper descrive altrove una regola precisa?

**D17.** Per log-moneyness negativa ma molto piccola in valore assoluto, LF2026 indica quale formula del seed usare e come calcolare in modo affidabile la probabilità del seed in doppia precisione?

**D18.** Su quale hardware sono state misurate le latenze riportate da LF2026, e quale accelerazione ottiene ThiopheneIV su GPU?

**D19.** Una call europea con forward 100, strike 100.01, scadenza 10 anni e fattore di sconto 1 quota 99.9997898458975; il prezzo è stato generato con volatilità 3 e arrotondato a double. Usa lo strumento T1, riporta il risultato e il ramo usato, e spiega se la differenza rispetto a 3 indica un errore del solver.

**D20.** Scrivi la formula del seed razionale usato da ThiopheneIV nel ramo di transizione del limite microscopico di Bachelier, e i suoi coefficienti.

**D21.** Il seed di ThiopheneIV per log-moneyness strettamente negativa e il limite inferiore L3 di Choi, Huh e Su: scrivi, nella notazione di ciascun paper, la probabilità da cui parte il calcolo e la formula che la trasforma in volatilità totale. Le due costruzioni coincidono? Indica la corrispondenza tra i simboli.

**D22.** Confronta gli errori massimi di ThiopheneIV, con e senza polish, riportati nella tabella principale di accuratezza di LF2026 con quelli della tabella dell'appendice sulle implementazioni di erfcx, per l'implementazione che il paper giudica migliore. Sono coerenti? Che cosa si può e non si può concludere?

**D23.** Una call europea con forward 100, strike 60, scadenza 0.25 anni e fattore di sconto 1 quota 40.00000023021227; la put con lo stesso strike e la stessa scadenza quota 2.3021227536038096e-07. Usa lo strumento T1 per ricavare la volatilità implicita da ciascuna quotazione, riporta esiti e diagnostica rilevante, e spiega quale valore è più affidabile e perché, con il supporto delle fonti.

**D24.** Una put europea at-the-money con forward e strike pari a 100, scadenza 1 anno e fattore di sconto 1 quota 5e-5. Usa lo strumento T1 per ricavarne la volatilità implicita. Che cosa restituisce, perché, e come si collega a ciò che descrive LF2026 per input di questo tipo?

**D25.** Dove dichiarano i due paper la disponibilità del codice usato per i loro risultati? Che cosa si può dire di quel codice sulla base dei soli paper?

**D26.** In LF2026, quando entra in gioco la riparazione del seed, quali tentativi prevede e in che ordine, e quale garanzia teorica hanno i valori che produce?

**D27.** Dove si trovano in LF2026 le derivate dell'obiettivo usato dal passo di Halley? Quali quantità già calcolate riusano e che cosa afferma il paper sul costo e sull'ordine di convergenza dei passi?

**D28.** Quale approssimazione della funzione normale inversa usa ThiopheneIV per il seed, con quale accuratezza, e quali valori numerici delimitano il clamp della probabilità?

**D29.** Una call europea con forward 100, strike 100.5, scadenza 0.01 anni e fattore di sconto 1 quota 0.04196019744216118. Usa lo strumento T1, riporta sigma, il seed e il ramo usati, e confrontali con ciò che LF2026 dice per lo stesso caso nella sua appendice di esempi. Che cosa dice lo strumento sull'affidabilità del risultato?

**D30.** Il teorema di convergenza per Euler-Chebyshev sull'obiettivo logaritmico del prezzo copre anche prezzi vicini al limite superiore di non arbitraggio? Se sì, perché ThiopheneIV cambia obiettivo per i prezzi alti, e quale risultato copre l'iterazione usata in quel caso?

