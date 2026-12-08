# Note di valutazione (batch 4)

Nota di metodo: non c'erano strumenti per estrarre il testo dai PDF (mancano pdftotext/poppler), quindi le verifiche sono state fatte sui file LaTeX corrispondenti. Le pagine PDF sono state stimate dalla posizione nel testo e dalla struttura delle sezioni (tolleranza ±1).

## D04
Tutti e quattro i sistemi riportano esattamente la griglia di §6.3 (p. 26): 17 punti di delta da 0.015 a 0.985, volatilità simbolica 0.1, scadenze da 2 a 252 giorni, griglia non costante in k. Nessuno attribuisce al paper una spaziatura dei punti. I rimandi aggiuntivi (17x8 fattori FHS, fattori G del neural-SDE) sono verificati.

## D08
Tutti rispondono "no" e indicano che si parametrizza l'insieme debole Σ_WA. B non cita la p. 1 richiesta dalla rubrica, quindi perde il punto di citazione. La p. 4 che cita è però corretta e contiene la stessa informazione.

## D12
A, C e D riportano la motivazione di §3.1.1 (p. 5): densità dei dati vicino all'ATM, forma triangolare e alternative. B usa solo il passaggio di p. 26, che riporta la stessa motivazione sulla densità, ma omette la forma triangolare, le alternative e la citazione di p. 5. C colloca erroneamente la sottosezione sotto "Introduction".

## D16
Tutti corretti: δ(k)=N(d1), d_{1,2} = -k/(σ√T) ± σ√T/2 con strike F e^k, p. 2. C indica la sezione sbagliata ("Introduction" invece di Sez. 2) ma la pagina è corretta.

## D20
Tutti riportano correttamente il Lemma 2.1 (p. 3), con l'ipotesi dei dividendi proporzionali e la condizione ∂_t w ≥ 0 a k fisso. A e B non riportano la definizione w = σ² t e perdono quel criterio.

## D24
Tutti corretti e completi: d1 e d2 strettamente decrescenti, condizioni solo necessarie, attribuite a Fukasawa (Thm 2.8), Remark a p. 4. In C c'è un rimando di pagina impreciso, non grave, per la condizione P(S_T=0)<1/2.
