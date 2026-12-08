# Domande — valutazione assistente T2

Fonti: M2023 (Mingone, Smiles in delta, arXiv:2209.00406v1); MM2023 (Martini, Mingone, Initial Margin, arXiv:2306.16346v1); M2022 (Mingone, Global eSSVI, arXiv:2204.00312v1); GJ2014 (Gatheral, Jacquier, Arbitrage-free SVI volatility surfaces, arXiv:1204.0646v4); CRW2020 (Cohen, Reisinger, Wang, Detecting and repairing arbitrage in traded option prices, arXiv:2008.09454v1).

**D01.** Quali condizioni sufficienti garantiscono che una superficie SSVI sia priva di arbitraggio butterfly (Gatheral e Jacquier 2014)?

**D02.** Come stimano Martini e Mingone (2023) forward e fattori di sconto nei loro test empirici, e quali opzioni scartano?

**D03.** Con lo strumento T2 (operazione 'parity_forward', metodo 'interval_trimmed') stima il forward da queste coppie call/put: strike [6350, 6375, 6400, 6425, 6450, 6475]; call bid [143.05, 125.55, 108.9, 93.15, 78.45, 64.9]; call ask [144.3, 126.8, 110.15, 94.4, 79.7, 66.15]; put bid [80.8, 88.3, 96.55, 105.75, 116.0, 127.4]; put ask [82.05, 89.55, 97.8, 107.0, 117.25, 128.65]; sconto 0.997529. Riporta il forward, l'intervallo e se gli intervalli sono compatibili.

**D04.** Com'è fatta la griglia di Martini e Mingone (2023) per i prezzi storici normalizzati (punti, volatilità usata, scadenze)?

**D05.** Come si interpolano i parametri eSSVI tra due scadenze calibrate secondo Mingone (2022), e da dove viene lo schema?

**D06.** Qual è la condizione di Gatheral e Jacquier (2014) per l'assenza di arbitraggio butterfly su una fetta della superficie?

**D07.** Come definisce Mingone (2022) l'arbitraggio di calendario e quale condizione sui prezzi call lo esclude?

**D08.** Mingone (2023) fornisce una parametrizzazione di tutte le smile in delta prive di arbitraggio butterfly?

**D09.** Come interpolano Martini e Mingone (2023) i dati nella direzione della moneyness e in quella del tempo a scadenza?

**D10.** Quali quantità normalizzate usano Cohen, Reisinger e Wang (2020) per controllare l'arbitraggio, e perché aggiungono una call con strike zero per ogni scadenza?

**D11.** Con lo strumento T2 (operazione 'strike_from_delta') trova lo strike con delta 0.25 per volatilità 0.15, scadenza 0.1643835616438356 anni e forward 6400. Riporta k e lo strike esattamente.

**D12.** Perché Martini e Mingone (2023) preferiscono una griglia a delta fissa per i punti della superficie?

**D13.** Come si estrapolano i parametri eSSVI prima della prima scadenza calibrata (Mingone 2022) e perché non si crea arbitraggio?

**D14.** Che cosa garantisce la proposizione di Cousot riportata da Cohen, Reisinger e Wang (2020), e a che cosa servono i vincoli ridotti della loro Tabella 1?

**D15.** Data la coppia (delta, volatilità implicita) di un'opzione, come si ricava la sua log-forward-moneyness secondo Mingone (2023)?

**D16.** Come definisce Mingone (2023) la delta di un'opzione call e quali sono le formule di d1 e d2 in funzione della log-forward-moneyness k?

**D17.** Sotto quale condizione una smile in strike può essere trasformata in modo univoco in una smile in delta e poi riportata esattamente alla smile originale (Mingone 2023)?

**D18.** Con lo strumento T2 (operazione 'coordinates') calcola log-forward-moneyness, varianza totale, d1, d2 e delta di una call con forward 6400, strike 6600, volatilità 0.1245827980015196 e scadenza 0.0821917808219178 anni. Riporta i valori esattamente.

**D19.** Qual è lo schema di interpolazione alternativo usato da Martini e Mingone (2023) per confronto, e che effetto ha sui risultati?

**D20.** Secondo Gatheral e Jacquier (2014), quando una superficie di varianza totale è priva di arbitraggio di calendario, e sotto quale ipotesi?

**D21.** Perché interpolare linearmente la varianza totale nel tempo a log-moneyness fissa (Martini e Mingone 2023) non può creare arbitraggio di calendario tra due scadenze che ne sono prive? Collega le fonti.

**D22.** Con quale spaziatura sono distribuiti i 17 punti di delta della griglia di Martini e Mingone (2023)?

**D23.** Che relazione c'è tra il punto sintetico a scadenza zero di Martini e Mingone (2023) e l'estrapolazione eSSVI prima della prima scadenza di Mingone (2022)?

**D24.** Quali condizioni necessarie per l'assenza di arbitraggio butterfly richiama Mingone (2023) e a chi le attribuisce?

**D25.** Che cos'è la condizione di Durrleman richiamata da Mingone (2023) e che cosa garantisce?
