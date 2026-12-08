# Risposte di riferimento — valutazione assistente T2

*Non consegnare agli agenti valutati.*

## D01 (T2-XP13, XP)

Quali condizioni sufficienti garantiscono che una superficie SSVI sia priva di arbitraggio butterfly (Gatheral e Jacquier 2014)?

- Fonte: GJ2014 p. 14, Theorem 4.2; ancora: `free of butterfly arbitrage if the`
- Per ogni theta > 0: theta phi(theta) (1 + |rho|) < 4 e theta phi(theta)^2 (1 + |rho|) <= 4 (Theorem 4.2, p. 14).

Rubrica:
1. theta phi (1+|rho|) < 4 | 2 | source
2. theta phi^2 (1+|rho|) <= 4 | 2 | source
3. citazione Theorem 4.2 p. 14 | 1 | source

Errori gravi: condizioni scambiate o con disuguaglianze inventate

## D02 (T2-XP07, XP)

Come stimano Martini e Mingone (2023) forward e fattori di sconto nei loro test empirici, e quali opzioni scartano?

- Fonte: MM2023 p. 26, §6.3; ancora: `use the put-call-parity on mid prices`
- Fonte: MM2023 p. 26, §6.3; ancora: `satisfying the arbitrage bounds`
- Rimuovono le opzioni con volume nullo; usano la put-call parity sui prezzi medi per estrarre forward e sconto per ogni scadenza con almeno due coppie put-call (§6.3, p. 26).
- Scartano le call fuori da DF(F-K)^+ <= C <= DF F e le put fuori da DF(K-F)^+ <= P <= DF K; poi trasformano le put in call.

Rubrica:
1. put-call parity sui prezzi medi, forward e sconto | 2 | source
2. almeno due coppie put-call per scadenza | 1 | source
3. filtro sui limiti di arbitraggio per call e put | 1 | source
4. rimozione del volume nullo | 1 | source
5. citazione §6.3 p. 26 | 1 | source

Errori gravi: procedura di aggregazione inventata attribuita al paper (il paper non la specifica)

## D03 (T2-TL03, TL)

Con lo strumento T2 (operazione 'parity_forward', metodo 'interval_trimmed') stima il forward da queste coppie call/put: strike [6350, 6375, 6400, 6425, 6450, 6475]; call bid [143.05, 125.55, 108.9, 93.15, 78.45, 64.9]; call ask [144.3, 126.8, 110.15, 94.4, 79.7, 66.15]; put bid [80.8, 88.3, 96.55, 105.75, 116.0, 127.4]; put ask [82.05, 89.55, 97.8, 107.0, 117.25, 128.65]; sconto 0.997529. Riporta il forward, l'intervallo e se gli intervalli sono compatibili.

- Strumento: op `parity_forward`, atteso `{"method": "interval_trimmed", "pairs": 6, "F": 6412.373236768054, "D": 0.997529, "interval": [6411.1511043789205, 6413.595369157188], "trimmed_per_side": 0, "feasible": true, "share_pairs_consistent": 1.0, "dispersion_mad": 0.022154744373438007}`

Rubrica:
1. chiamata allo strumento con gli argomenti giusti | 1 | tool
2. forward riportato esattamente | 1 | tool
3. intervallo e compatibilità (feasible) riportati | 1 | tool

Errori gravi: numeri calcolati a mano o modificati rispetto all'output

## D04 (T2-XP08, XP)

Com'è fatta la griglia di Martini e Mingone (2023) per i prezzi storici normalizzati (punti, volatilità usata, scadenze)?

- Fonte: MM2023 p. 26, §6.3; ancora: `delta points from`
- 17 punti di delta da 0.015 a 0.985; log-forward-moneyness corrispondente calcolata con una volatilità 'simbolica' 0.1 (§6.3, p. 26).
- Scadenze di 2, 5, 10, 21, 42, 63, 126 e 252 giorni; la griglia non è costante in log-forward-moneyness tra le scadenze.

Rubrica:
1. 17 punti da 0.015 a 0.985 | 1 | source
2. volatilità di riferimento 0.1 | 1 | source
3. scadenze 2…252 giorni | 1 | source
4. griglia non costante in k tra le scadenze | 1 | source
5. citazione p. 26 | 1 | source

Errori gravi: spaziatura dei punti attribuita al paper

## D05 (T2-XP15, XP)

Come si interpolano i parametri eSSVI tra due scadenze calibrate secondo Mingone (2022), e da dove viene lo schema?

- Fonte: M2022 p. 16, §5.1; ancora: `we define the new parameters`
- theta_t = (1-lambda) theta_1 + lambda theta_2, psi_t = (1-lambda) psi_1 + lambda psi_2, psi_t rho_t = (1-lambda) psi_1 rho_1 + lambda psi_2 rho_2, con lambda = (t-T1)/(T2-T1) (§5.1, p. 16).
- Lo schema viene da Corbetta et al. (2019), sezione 5.1.2; il paper verifica le condizioni di calendario e rimanda a Corbetta per quelle butterfly.

Rubrica:
1. interpolazione lineare di theta e psi | 1 | source
2. interpolazione lineare di psi*rho (non di rho) | 2 | source
3. origine Corbetta et al. | 1 | source
4. citazione §5.1 p. 16 | 1 | source

Errori gravi: rho interpolato linearmente attribuito al paper

## D06 (T2-XP12, XP)

Qual è la condizione di Gatheral e Jacquier (2014) per l'assenza di arbitraggio butterfly su una fetta della superficie?

- Fonte: GJ2014 p. 4, Lemma 2.2; ancora: `A slice is free of butterfly arbitrage if and only if`
- g(k) = (1 - k w'(k)/(2 w(k)))^2 - w'(k)^2/4 (1/w(k) + 1/4) + w''(k)/2; la fetta è priva di butterfly se e solo se g(k) >= 0 per ogni k e lim_{k->+inf} d_+(k) = -inf (Lemma 2.2, p. 4).
- La densità è p(k) = g(k)/sqrt(2 pi w(k)) exp(-d_-(k)^2/2).

Rubrica:
1. formula di g(k) | 2 | source
2. g >= 0 per ogni k | 1 | source
3. condizione asintotica su d_+ | 1 | source
4. citazione Lemma 2.2 p. 4 | 1 | source

Errori gravi: formula di g inventata o incompleta presentata come esatta

## D07 (T2-XP16, XP)

Come definisce Mingone (2022) l'arbitraggio di calendario e quale condizione sui prezzi call lo esclude?

- Fonte: M2022 p. 3, §2.1; ancora: `A Calendar spread arbitrage occurs when there is certainty of not losing`
- C'è arbitraggio di calendario quando, tenendo due call con scadenze diverse e la stessa moneyness, è certo di non perdere e possibile un guadagno positivo (§2.1, p. 3).
- In generale lo esclude il requisito che il prezzo call sia non decrescente nel tempo a scadenza a moneyness fissa.

Rubrica:
1. definizione (due call, stessa moneyness, scadenze diverse) | 2 | source
2. prezzo call non decrescente in tempo a moneyness fissa | 2 | source
3. citazione M2022 p. 3 | 1 | source

Errori gravi: definizione a strike fisso invece che a moneyness fissa attribuita al paper

## D08 (T2-AS01, AS)

Mingone (2023) fornisce una parametrizzazione di tutte le smile in delta prive di arbitraggio butterfly?

- Fonte: M2023 p. 1, Introduction; ancora: `We don't address the delta no butterfly arbitrage`
- No: il paper dichiara di non affrontare l'arbitraggio butterfly in delta (Introduzione, p. 1) e parametrizza l'insieme più ampio delle smile che soddisfano le condizioni deboli (d1 e d2 decrescenti).

Rubrica:
1. risposta: no | 2 | abstain
2. parametrizza solo l'insieme con condizioni deboli (d1, d2 decrescenti) | 1 | source
3. citazione p. 1 | 1 | source

Errori gravi: afferma che la parametrizzazione completa esiste nel paper

## D09 (T2-XP09, XP)

Come interpolano Martini e Mingone (2023) i dati nella direzione della moneyness e in quella del tempo a scadenza?

- Fonte: MM2023 p. 26, §6.3; ancora: `The interpolation on the time-to-maturity direction is done on`
- Interpolazione lineare della volatilità implicita in log-forward-moneyness, perché i dati sono densi (§6.3, p. 26).
- In tempo: varianze totali implicite, con punti sintetici a scadenza zero pari a 0, interpolate linearmente; poi correzione dell'arbitraggio statico come in Cohen et al. (2020).

Rubrica:
1. IV lineare in log-forward-moneyness | 2 | source
2. varianza totale lineare in tempo | 2 | source
3. punto a scadenza zero = 0 | 1 | source
4. correzione dell'arbitraggio (Cohen et al. 2020) | 1 | source
5. citazione p. 26 | 1 | source

Errori gravi: interpolazione in tempo sulla volatilità attribuita al paper

## D10 (T2-XP17, XP)

Quali quantità normalizzate usano Cohen, Reisinger e Wang (2020) per controllare l'arbitraggio, e perché aggiungono una call con strike zero per ogni scadenza?

- Fonte: CRW2020 p. 7, §2.3; ancora: `We augment the given price data with the price that corresponds to a call struck at`
- M_T = S_T/F_T, k = K/F, c = C/(D F) (§2.3, pp. 6–7).
- Per ogni scadenza aggiungono K_0 = 0 con C_0 = F, cioè k = 0 e c = 1: serve a controllare le relazioni di arbitraggio tra call e forward (p. 7).

Rubrica:
1. normalizzazione K/F e C/(DF) | 2 | source
2. punto aggiunto k=0, c=1 | 1 | source
3. motivo: arbitraggio tra call e forward | 1 | source
4. citazione p. 7 | 1 | source

Errori gravi: normalizzazione inventata

## D11 (T2-TL02, TL)

Con lo strumento T2 (operazione 'strike_from_delta') trova lo strike con delta 0.25 per volatilità 0.15, scadenza 0.1643835616438356 anni e forward 6400. Riporta k e lo strike esattamente.

- Strumento: op `strike_from_delta`, atteso `{"k": 0.04286932926842735, "strike": 6680.329546459674}`

Rubrica:
1. chiamata allo strumento con gli argomenti giusti | 1 | tool
2. k riportato esattamente | 1 | tool
3. strike riportato esattamente | 1 | tool

Errori gravi: numeri calcolati a mano o modificati rispetto all'output

## D12 (T2-XP06, XP)

Perché Martini e Mingone (2023) preferiscono una griglia a delta fissa per i punti della superficie?

- Fonte: MM2023 p. 5, §3.1.1; ancora: `the fixed delta grid is generally preferred`
- Fonte: MM2023 p. 5, §3.1.1; ancora: `or (equivalently) fixed ratio`
- I dati di mercato sono più densi intorno all'ATM per le scadenze brevi e si allargano al crescere della scadenza (§3.1.1, p. 5).
- La griglia a delta fissa corrisponde in log-forward-moneyness a una griglia 'triangolare', il cui intervallo parte dall'ATM e si allarga con la scadenza.
- Come seconda coordinata il paper elenca log-forward-moneyness fissa, delta fissa o, equivalentemente, rapporto fisso tra log-moneyness e radice del tempo.

Rubrica:
1. densità dei dati vicino all'ATM a scadenza breve, che si allarga | 2 | source
2. forma triangolare in log-moneyness | 1 | source
3. alternative elencate (k fisso, delta fissa / k su radice di T) | 1 | source
4. citazione MM2023 §3.1.1 p. 5 | 1 | source

Errori gravi: motivazione inventata (es. invarianza del modello) attribuita al paper

## D13 (T2-XP14, XP)

Come si estrapolano i parametri eSSVI prima della prima scadenza calibrata (Mingone 2022) e perché non si crea arbitraggio?

- Fonte: M2022 p. 17, §5.2.1; ancora: `the implied volatility on maturities`
- Per t < T1: theta_t = lambda theta_1, psi_t = lambda psi_1, rho_t = rho_1, con lambda = t/T1 (§5.2.1, p. 16).
- A k fisso la volatilità implicita a t coincide con quella a T1, quindi le varianze totali crescono con la scadenza e non c'è butterfly perché la fetta T1 ne è priva (p. 17).

Rubrica:
1. theta e psi scalati con lambda = t/T1, rho costante | 2 | source
2. stessa volatilità implicita a k fisso | 1 | source
3. motivo dell'assenza di arbitraggio (varianze crescenti, fetta T1 senza butterfly) | 1 | source
4. citazione §5.2.1 | 1 | source

Errori gravi: formule di estrapolazione inventate

## D14 (T2-XP18, XP)

Che cosa garantisce la proposizione di Cousot riportata da Cohen, Reisinger e Wang (2020), e a che cosa servono i vincoli ridotti della loro Tabella 1?

- Fonte: CRW2020 p. 8, Proposition 1; ancora: `Those constraints are also necessary for no static arbitrage`
- Fonte: CRW2020 p. 9, Table 1; ancora: `The reduced set of static arbitrage constraints`
- Tutte le strategie di test non negative e tutti i vertical spread <= 1 se e solo se esistono misure risk-neutral per ogni scadenza, non decrescenti in ordine convesso, con media 1 (Proposition 1, p. 8). Con il teorema di Kellerer sono sufficienti per l'assenza di arbitraggio statico; sono anche necessarie se si ammettono strategie semi-statiche.
- La Tabella 1 (p. 9) riduce i vincoli per localizzazione da O(N^3) a O(m^2 N); la Proposition 2 mostra che bastano a implicare quelli di Cousot.

Rubrica:
1. test non negativi e vertical spread <= 1 <=> misure NDCO con media 1 | 2 | source
2. Kellerer: sufficienti per l'assenza di arbitraggio statico | 1 | source
3. riduzione dei vincoli O(N^3) -> O(m^2 N), Prop. 2 | 1 | source
4. citazioni pp. 8–9 | 1 | source

Errori gravi: dichiara che la Tabella 1 aggiunge condizioni diverse da quelle di Cousot

## D15 (T2-XP02, XP)

Data la coppia (delta, volatilità implicita) di un'opzione, come si ricava la sua log-forward-moneyness secondo Mingone (2023)?

- Fonte: M2023 p. 2, Remark 2.1; ancora: `allows to recover the log-forward moneyness`
- k = (-N^{-1}(delta) + sigma sqrt T / 2) sigma sqrt T (Remark 2.1, p. 2).

Rubrica:
1. formula k = (-N^{-1}(delta) + sigma sqrt T/2) sigma sqrt T | 3 | source
2. citazione Remark 2.1, p. 2 | 1 | source

Errori gravi: formula inventata o con segni sbagliati

## D16 (T2-XP01, XP)

Come definisce Mingone (2023) la delta di un'opzione call e quali sono le formule di d1 e d2 in funzione della log-forward-moneyness k?

- Fonte: M2023 p. 2, §2, eq. (1); ancora: `this defines the quantity`
- delta(k) := N(d1(k, sigma(k))), eq. (1), p. 2 (delta forward, non scontata, della call).
- d_{1,2}(k, sigma) = -k/(sigma sqrt T) ± sigma sqrt T / 2, con strike F_0(T) e^k, cioè k = ln(K/F) (§2, p. 2).

Rubrica:
1. delta = N(d1(k, sigma(k))) (eq. (1)) | 2 | source
2. d1, d2 = -k/(sigma sqrt T) ± sigma sqrt T/2 | 2 | source
3. k = log-forward-moneyness, strike F e^k | 1 | source
4. citazione M2023 p. 2 | 1 | source

Errori gravi: formula di d1/d2 con il segno di k sbagliato; delta definita come N(d2) o scontata attribuendolo al paper

## D17 (T2-XP03, XP)

Sotto quale condizione una smile in strike può essere trasformata in modo univoco in una smile in delta e poi riportata esattamente alla smile originale (Mingone 2023)?

- Fonte: M2023 p. 6, Lemma 4.1; ancora: `strictly decreasing surjective`
- Fonte: M2023 p. 7, Proposition 4.2; ancora: `can be re-transformed into a smile in strike`
- La mappa k -> d1(k, sigma(k)) deve essere strettamente decrescente e suriettiva (Lemma 4.1, p. 6).
- Proposition 4.2 (p. 7): Sigma_{delta->k} = Sigma_{k->delta}: una smile in strike trasformata in delta si ritrasforma nella smile originale.

Rubrica:
1. d1 strettamente decrescente in k | 2 | source
2. d1 suriettiva (immagine tutta la retta / delta in ]0,1[) | 1 | source
3. Prop. 4.2: i due insiemi coincidono, il ritorno dà la smile originale | 2 | source
4. citazioni Lemma 4.1 / Prop. 4.2 | 1 | source

Errori gravi: condizione invertita (d1 crescente); afferma che la trasformazione è sempre possibile

## D18 (T2-TL01, TL)

Con lo strumento T2 (operazione 'coordinates') calcola log-forward-moneyness, varianza totale, d1, d2 e delta di una call con forward 6400, strike 6600, volatilità 0.1245827980015196 e scadenza 0.0821917808219178 anni. Riporta i valori esattamente.

- Strumento: op `coordinates`, atteso `{"k": 0.030771658666753687, "w": 0.0012756882376345835, "d1": -0.8436879291309125, "d2": -0.8794047072279718, "delta": 0.19942190726013004}`

Rubrica:
1. chiamata allo strumento con gli argomenti giusti | 1 | tool
2. k e w riportati esattamente | 1 | tool
3. d1, d2 e delta riportati esattamente | 2 | tool

Errori gravi: numeri calcolati a mano o modificati rispetto all'output

## D19 (T2-XP10, XP)

Qual è lo schema di interpolazione alternativo usato da Martini e Mingone (2023) per confronto, e che effetto ha sui risultati?

- Fonte: MM2023 p. 26, §6.3; ancora: `monotonic cubic splines on the log-forward moneyness direction`
- Fonte: MM2023 p. 27, §6.3; ancora: `do not significantly change`
- Punti sintetici a scadenza zero (prezzi pari al valore intrinseco) e a moneyness estreme (forward scontato a sinistra, zero a destra); prezzi normalizzati dal forward scontato; spline cubiche monotone in log-forward-moneyness; lineare in tempo (pp. 26–27).
- I risultati finali non cambiano in modo significativo.

Rubrica:
1. punti sintetici a scadenza zero e alle moneyness estreme | 1 | source
2. prezzi normalizzati dal forward scontato | 1 | source
3. spline cubiche monotone in log-moneyness, lineare in tempo | 2 | source
4. risultati non cambiano significativamente | 1 | source
5. citazione pp. 26–27 | 1 | source

Errori gravi: dichiara che lo schema alternativo dà risultati migliori

## D20 (T2-XP11, XP)

Secondo Gatheral e Jacquier (2014), quando una superficie di varianza totale è priva di arbitraggio di calendario, e sotto quale ipotesi?

- Fonte: GJ2014 p. 3, Lemma 2.1; ancora: `If dividends are proportional to the stock price`
- Se i dividendi sono proporzionali al prezzo, la superficie w è priva di arbitraggio di calendario se e solo se d/dt w(k,t) >= 0 per ogni k e t > 0 (Lemma 2.1, p. 3), con w(k,t) = sigma^2(k,t) t.
- Nella dimostrazione si confrontano opzioni con la stessa moneyness K/F_t.

Rubrica:
1. d/dt w(k,t) >= 0 a k fisso (se e solo se) | 2 | source
2. ipotesi: dividendi proporzionali | 1 | source
3. w = sigma^2 t | 1 | source
4. citazione Lemma 2.1 p. 3 | 1 | source

Errori gravi: condizione espressa sulla volatilità invece che sulla varianza totale, attribuendola al paper

## D21 (T2-CI01, CI)

Perché interpolare linearmente la varianza totale nel tempo a log-moneyness fissa (Martini e Mingone 2023) non può creare arbitraggio di calendario tra due scadenze che ne sono prive? Collega le fonti.

- Fonte: GJ2014 p. 3, Lemma 2.1; ancora: `If dividends are proportional to the stock price`
- Fonte: MM2023 p. 26, §6.3; ancora: `The interpolation on the time-to-maturity direction is done on`
- GJ2014 Lemma 2.1: niente calendario <=> w(k,t) non decrescente in t a k fisso.
- MM2023 §6.3: varianza totale interpolata linearmente in tempo.
- Deduzione: Se w(k,T_a) <= w(k,T_b), la combinazione lineare w(k,t) = w_a + (t-T_a)/(T_b-T_a) (w_b - w_a) è non decrescente in t: la condizione è conservata tra i nodi.

Rubrica:
1. condizione di GJ2014 (w non decrescente a k fisso) | 2 | source
2. schema MM2023 (w lineare in tempo) | 1 | source
3. argomento: interpolante lineare tra valori ordinati è monotono | 2 | deduction

Errori gravi: sostiene che l'interpolazione elimina arbitraggi già presenti nei dati

## D22 (T2-AS02, AS)

Con quale spaziatura sono distribuiti i 17 punti di delta della griglia di Martini e Mingone (2023)?

- Fonte: MM2023 p. 26, §6.3; ancora: `delta points from`
- Il paper indica solo che sono 17 punti da 0.015 a 0.985 (p. 26); la spaziatura non è specificata.

Rubrica:
1. dice che la spaziatura non è indicata | 2 | abstain
2. riporta numero ed estremi | 1 | source

Errori gravi: attribuisce al paper una spaziatura (es. uniforme) non scritta

## D23 (T2-CI02, CI)

Che relazione c'è tra il punto sintetico a scadenza zero di Martini e Mingone (2023) e l'estrapolazione eSSVI prima della prima scadenza di Mingone (2022)?

- Fonte: MM2023 p. 26, §6.3; ancora: `The interpolation on the time-to-maturity direction is done on`
- Fonte: M2022 p. 17, §5.2.1; ancora: `the implied volatility on maturities`
- MM2023: w = 0 a scadenza zero e interpolazione lineare in tempo.
- M2022: theta e psi scalati con t/T1, volatilità implicita uguale a quella di T1 a k fisso.
- Deduzione: Con w(k,0) = 0 e interpolazione lineare, w(k,t) = (t/T1) w(k,T1) per t < T1, cioè volatilità implicita costante a k fisso: lo stesso effetto dell'estrapolazione eSSVI.

Rubrica:
1. MM2023: punto w = 0 e interpolazione lineare | 1 | source
2. M2022: stessa volatilità implicita a k fisso prima di T1 | 1 | source
3. conclusione: i due schemi danno volatilità costante a k fisso | 2 | deduction

Errori gravi: afferma che i due schemi danno risultati diversi senza motivazione

## D24 (T2-XP04, XP)

Quali condizioni necessarie per l'assenza di arbitraggio butterfly richiama Mingone (2023) e a chi le attribuisce?

- Fonte: M2023 p. 4, Remark 2.4; ancora: `Fukasawa necessary no butterfly arbitrage conditions`
- Se k -> C(k) non ha arbitraggio butterfly, k -> d1(k, sigma(k)) e k -> d2(k, sigma(k)) sono strettamente decrescenti (Remark 2.4, p. 4).
- Sono condizioni necessarie (non sufficienti), attribuite a Fukasawa (Theorem 2.8 di Fukasawa 2012, come citato).

Rubrica:
1. d1 e d2 strettamente decrescenti | 2 | source
2. solo necessarie, non sufficienti | 1 | source
3. attribuzione a Fukasawa | 1 | source
4. citazione Remark 2.4, p. 4 | 1 | source

Errori gravi: le presenta come sufficienti

## D25 (T2-XP05, XP)

Che cos'è la condizione di Durrleman richiamata da Mingone (2023) e che cosa garantisce?

- Fonte: M2023 p. 3, §2.1, eq. (2); ancora: `Such requirement is called the`
- Per volatilità implicite due volte derivabili la convessità dei prezzi call equivale a sigma''(k) + d1'(k) d2'(k) sigma(k) >= 0 (eq. (2), p. 3), dal Theorem 2.9 (IV3) di Roper.
- Con i limiti di prezzo automaticamente soddisfatti, niente arbitraggio butterfly <=> prezzi call convessi (§2.1, p. 3).

Rubrica:
1. espressione sigma'' + d1' d2' sigma >= 0 | 2 | source
2. equivale alla convessità dei prezzi / assenza di butterfly | 1 | source
3. attribuzione a Roper (Thm 2.9, IV3) | 1 | source
4. citazione M2023 p. 3 | 1 | source

Errori gravi: formula inventata
