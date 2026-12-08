# Risposte — valutazione assistente T2

Nota sui riferimenti: le pagine sono quelle del PDF. I numeri di equazione, lemma o proposizione indicati come "presumibilmente" sono ricavati dall'ordine di apparizione nel testo, perché la fonte riporta solo l'etichetta LaTeX (per esempio `PropEqualSets`) e non il numero stampato.

## D14

**Dalla fonte**
- CRW2020, p. 8, Sez. 2 "Arbitrage constraints", sottosezione "Shape constraints of the call price surface", Proposizione di Cousot (etichetta `prop:cousot`, citata da Cousot 2004 e 2007). Tutte le "test strategies" (spread verticali, calendar spread, calendar vertical spread, butterfly verticali e calendar butterfly, definite a p. 7–8 sui prezzi normalizzati $c^i_j = C^i_j/(D_iF_i)$) sono non negative, e tutti gli spread verticali di test sono $\le 1$, **se e solo se** esistono $m$ misure risk-neutral $\{\mathbb Q_{T_i}\}$, una per ciascuna scadenza, non decrescenti in ordine convesso (NDCO). Tutte queste misure hanno media $M_0=1$.
- CRW2020, p. 8: insieme al teorema di Kellerer, la proposizione dà condizioni **sufficienti** per l'esistenza di una $\mathbb Q$-martingala, quindi per l'assenza di arbitraggio statico, espresse come vincoli sui prezzi delle test strategies. Questi vincoli sono anche **necessari** se si ammettono strategie semi-statiche per sfruttare l'arbitraggio (dimostrazione di Cousot, Appendice A di cousot2007).
- CRW2020, p. 7: prima di applicarla, i dati vengono "aumentati" con una call di strike 0 per ogni scadenza ($k^i_0=0$, $c^i_0=1$). Serve a verificare le relazioni di arbitraggio tra call e forward.
- CRW2020, p. 8, sottosezione "Constraints reduction", Tabella 1 (`tab:reduced_constraints`). I vincoli di Cousot contengono ridondanze. Per esempio, se $VS^i_{j_2,j_1}\ge0$ e $VS^i_{j_3,j_2}\ge0$, allora $VS^i_{j_3,j_1}\ge0$ vale automaticamente. Con una localizzazione sulla superficie il numero di vincoli scende da $\mathcal O(N^3)$ a $\mathcal O(m^2N)$. La localizzazione funziona perché i vincoli di forma (limitatezza, positività, monotonia, convessità) sono tutti proprietà locali.
- La Tabella 1 elenca queste categorie:

  | Categoria | Vincolo | Numero |
  |---|---|---|
  | C1 Outright | $c^i_{n_i}\ge0$ | $m$ |
  | C2 Vertical spread | $VS^i_{j,j-1}\ge0$ e $VS^i_{1,0}\le1$ | $N+m$ |
  | C3 Vertical butterfly | — | $N-m$ |
  | C4 Calendar spread | — | $\mathcal O(mN)$ |
  | C5 Calendar vertical spread | — | $\mathcal O(mN)$ |
  | C6.1 Calendar butterfly I (convessità di posizione assoluta) | — | $\mathcal O(m^2N)$ |
  | C6.2 Calendar butterfly II (convessità di posizione relativa) | — | $\mathcal O(m^2N)$ |

- CRW2020, p. 8, Proposizione `prop:reducedConstraint`. Se i vincoli C1–C6 sono soddisfatti, tutte le test strategies sono non negative e tutti gli spread verticali di test sono $\le 1$. I vincoli ridotti quindi implicano quelli di Cousot e sono "sufficient and necessary to guarantee no-arbitrage". La dimostrazione è in appendice (p. 26).
- CRW2020, p. 8–9, Sez. 3 "Arbitrage repair". I vincoli della Tabella 1 sono disuguaglianze lineari in al più tre prezzi call. Si scrivono come $A\mathbf c\ge\mathbf b$, con $R\sim\mathcal O(m^2N)$ righe, e diventano i vincoli del problema di riparazione $\min f(\varepsilon)$ s.t. $A\varepsilon\ge\mathbf b-A\mathbf c$ (eq. `eq:repair`). Con obiettivo $\ell^1$ il problema è un LP.

**Deduzione mia**
La proposizione di Cousot traduce l'assenza di arbitraggio statico su un insieme finito di quotazioni, anche non disposte su griglia rettangolare, in disuguaglianze verificabili sui soli prezzi. La Tabella 1 serve a rendere la verifica e la riparazione (LP) computazionalmente trattabili: elimina i vincoli ridondanti senza perdere equivalenza con le condizioni di Cousot.

## D15

**Dalla fonte**
- M2023, p. 2, Sez. 2 "Notations and preliminaries", Remark `remarkFromDeltaToK`, subito dopo la definizione della delta (eq. `eqDefDelta`, presumibilmente eq. (1)). La coppia $(\delta(k),\hat\sigma(k))$ permette di recuperare la log-forward-moneyness:
  $$k=\Bigl(-N^{-1}(\delta(k))+\frac{\hat\sigma(k)\sqrt T}{2}\Bigr)\hat\sigma(k)\sqrt T .$$
- M2023, p. 5, Sez. 3 "From a smile in δ to a smile in k", eq. `eqDefL` (presumibilmente eq. (7)). La stessa relazione si scrive con la funzione
  $$l(\delta):=\Bigl(N^{-1}(\delta)-\frac{\sigma(\delta)\sqrt T}{2}\Bigr)\sigma(\delta)\sqrt T .$$
  Per le smile ammissibili vale $l(\delta(k))=-k$ (p. 7, eq. `eqllog`). Il remark è usato (p. 5) per dimostrare che la coppia (delta, vol) è associata a un'unica log-forward-moneyness.

**Deduzione mia**
La formula si ottiene invertendo $\delta=N(d_1)$ con $d_1=-k/(\hat\sigma\sqrt T)+\hat\sigma\sqrt T/2$. Si ha $N^{-1}(\delta)=d_1$, da cui $k=(\hat\sigma\sqrt T/2-N^{-1}(\delta))\,\hat\sigma\sqrt T$. Con $T$ fissata, la coppia determina $k$ in modo esplicito e univoco.

## D16

**Dalla fonte**
- M2023, p. 2, Sez. 2. Per una scadenza $T$ fissata, il prezzo Black-Scholes della call con strike $F_0(T)e^k$, forward $F_0(T)$, fattore di sconto $D_0(T)$ e volatilità implicita $\hat\sigma(k)$ è
  $$C_{BS}(k,\hat\sigma(k))=D_0(T)F_0(T)\bigl(N(d_1(k,\hat\sigma(k)))-e^kN(d_2(k,\hat\sigma(k)))\bigr),$$
  con
  $$d_{1,2}(k,\hat\sigma(k))=-\frac{k}{\hat\sigma(k)\sqrt T}\pm\frac{\hat\sigma(k)\sqrt T}{2}.$$
- La volatilità implicita è ben definita se $C(k)$ è strettamente compreso tra $D_0(T)(F_0(T)-K)^+$ e $D_0(T)F_0(T)$. Questo definisce la **delta** (eq. `eqDefDelta`, presumibilmente eq. (1)):
  $$\delta(k):=N(d_1(k,\hat\sigma(k))),$$
  dove $N$ è la funzione di ripartizione gaussiana e $k$ la log-forward-moneyness. La stessa definizione compare anche nell'introduzione, p. 1.

**Deduzione mia**
Si tratta di una delta "forward", non scontata: manca il fattore $D_0(T)$. Inoltre dalle formule segue $d_2=d_1-\hat\sigma\sqrt T$.

## D17

**Dalla fonte**
- M2023, p. 6, Sez. 4 "From a smile in k to a smile in δ", Lemma `LemmaSigmaKToDelta`. Una smile in delta si ottiene da una smile in strike $k\to\hat\sigma(k)$ (continua, positiva, con derivate destra e sinistra) esattamente quando la mappa $k\to d_1(k,\hat\sigma(k))$ è **strettamente decrescente e suriettiva**. In questo caso $\delta(k)=N(d_1(k,\hat\sigma(k)))$ è biiettiva, con inversa $k(\delta)=d_1^{-1}(N^{-1}(\delta))$.
- M2023, p. 6, Sez. 3, Lemma (senza etichetta). Lato delta, $\Sigma_{\delta\to k}$ è l'insieme delle smile in delta in $\mathcal D(]0,1[,\mathbb R^+)$ con $l$ (eq. `eqDefL`) **strettamente crescente e suriettiva**.
- M2023, p. 7, Proposizione `PropEqualSets`: $\Sigma_{\delta\to k}=\Sigma_{k\to\delta}$ e $\delta_{\delta\to k}=\delta_{k\to\delta}$. Il testo (p. 7) commenta che una smile in delta ottenuta da una smile in strike può essere ri-trasformata nella smile in strike originale, e che una smile in strike trasformata in delta e poi riportata in strike "necessarily coincides with the initial one". Le smile convertibili soddisfano la prima condizione necessaria di Fukasawa ($d_1$ decrescente e suriettiva).
- M2023, p. 1 (Introduzione): la trasformazione strike→delta è ben definita sotto l'ipotesi che $k\to\delta(k)=N(d_1(k,\hat\sigma(k)))$ sia decrescente, proprietà soddisfatta dalle smile senza arbitraggio butterfly (Fukasawa).
- Ipotesi di contesto: M2023, p. 3–4, Remark `remarkHypothesis`, eq. `eqLimitD1` e `eqLimitD2`, cioè $\lim_{k\to\infty}d_1=-\infty$ e $\lim_{k\to-\infty}d_2=\infty$. Sotto queste ipotesi l'immagine di $\delta$ è tutto $]0,1[$ (p. 5).

**Deduzione mia**
La condizione chiave è che $k\mapsto d_1(k,\hat\sigma(k))$ sia strettamente decrescente e suriettiva su $\mathbb R$. In modo equivalente, lato delta, $l$ deve essere strettamente crescente e suriettiva da $]0,1[$ su $\mathbb R$. Sotto questa condizione l'andata e il ritorno strike→delta→strike sono esatti.

## D18

**Dalla fonte**
Questa domanda si basa sullo strumento T2, non su un paper. Output dello strumento T2, operazione `coordinates`, con argomenti `{"strike": 6600, "forward": 6400, "sigma": 0.1245827980015196, "maturity": 0.0821917808219178}` (execution_id `a7de64782f8d2d54`):

- k = 0.030771658666753687
- w = 0.0012756882376345835
- d1 = -0.8436879291309125
- d2 = -0.8794047072279718
- delta = 0.19942190726013004

Le definizioni corrispondono a M2023, p. 2, Sez. 2:
- $k=\ln(K/F)$;
- $d_{1,2}=-k/(\sigma\sqrt T)\pm\sigma\sqrt T/2$;
- $\delta=N(d_1)$ (eq. `eqDefDelta`).

La varianza totale $w=\sigma^2T$ corrisponde alla definizione di GJ2014, p. 2, "Notations".

**Deduzione mia**
La call è OTM, con strike sopra il forward ($k>0$), e la sua delta forward è circa 0.20. Per coerenza $d_1-d_2$ dovrebbe valere $\sqrt w$, e i valori riportati sono compatibili con questo. È solo un controllo qualitativo: i numeri riportati sono quelli dello strumento.

## D19

**Dalla fonte**
- MM2023, p. 26, Sez. "Numerical experiments", sottosezione "Coverage performances of the short-term model-free VaR". Lo schema principale funziona così:
  - volatilità implicite dai prezzi reali;
  - interpolazione **lineare** nella direzione della log-forward-moneyness;
  - interpolazione nel tempo sulle **varianze totali implicite**, con punti sintetici a scadenza zero pari a 0, poi interpolazione lineare;
  - correzione dei prezzi interpolati per eliminare l'arbitraggio statico secondo CRW2020.
- MM2023, p. 26. "For comparison", gli autori implementano un secondo schema in tre passi:
  1. aggiungono punti sintetici a **scadenza zero**, con prezzi uguali ai valori intrinseci, e a **moneyness estrema**, con prezzo uguale al forward scontato a sinistra e prezzo nullo a destra;
  2. normalizzano tutti i prezzi per il forward scontato;
  3. usano **spline cubiche monotone** nella direzione della log-forward-moneyness e **interpolazione lineare** nella direzione del tempo a scadenza.
- Effetto (stessa pagina): "The final results reported in this section do not significantly change". I risultati finali (VaR del modello short-term model-free contro FHS sui due portafogli di test) non cambiano in modo significativo.

**Deduzione mia**
Lo schema alternativo lavora sui prezzi normalizzati invece che su vol e varianza totale. La fonte non dice esplicitamente se l'interpolazione lineare nel tempo dello schema alternativo sia sui prezzi normalizzati; dal contesto sembra di sì. Il fatto che i risultati non cambino suggerisce che le conclusioni non dipendono dalla scelta dell'interpolazione. La fonte non dà numeri per lo schema alternativo.

## D20

**Dalla fonte**
- GJ2014, p. 3, Sez. 2.1 "Calendar spread arbitrage", Lemma `lem:noCalendarArb` (presumibilmente Lemma 2.1). **Se i dividendi sono proporzionali al prezzo del sottostante**, la superficie di varianza totale $w$ è priva di arbitraggio di calendario se e solo se
  $$\partial_t w(k,t)\ge0\quad\text{per ogni }k\in\mathbb R,\ t>0.$$
- La dimostrazione (p. 3) procede così:
  - con dividendi proporzionali, $X_t:=S_t/F_t$ è una martingala;
  - quindi, a moneyness $k$ fissata ($K_1/F_{t_1}=K_2/F_{t_2}=e^k$), $C_2/K_2\ge C_1/K_1$, cioè i prezzi sono non decrescenti nella scadenza;
  - poiché $C_{BS}(k,w)$ è strettamente crescente in $w$, $w(k,\cdot)$ deve essere non decrescente.
- GJ2014, p. 3, Definizione `def:CalendarArb`: una superficie è libera da arbitraggio di calendario se $\partial_t w(k,t)\ge0$ per ogni $k$ e $t>0$. Il risultato è attribuito anche a Fengler e a Gatheral (2004) (p. 3). In introduzione (p. 2) si legge che l'assenza di arbitraggio statico implica che la varianza totale sia crescente nella scadenza (rinvio a Fengler).

**Deduzione mia**
L'ipotesi dei dividendi proporzionali serve a rendere $S_t/F_t$ una martingala. Per questo la monotonia va letta a log-forward-moneyness fissata, non a strike fisso.

## D21

**Dalla fonte**
- MM2023, p. 26. L'interpolazione nel tempo è fatta "on the implied total variances (squared implied volatilities times the time-to-maturity)", con punti sintetici a scadenza zero pari a 0 e interpolazione lineare. A p. 28 si ribadisce: "total variances' linear interpolation in the time direction". Il tutto avviene su una griglia di log-forward-moneyness e tempo a scadenza (p. 26).
- GJ2014, p. 3, Lemma `lem:noCalendarArb`: con dividendi proporzionali, assenza di arbitraggio di calendario $\iff \partial_t w(k,t)\ge0$ per ogni $k$ e $t>0$.
- GJ2014, p. 21–22, Lemma `lem:interpolation`. Date due smile senza arbitraggio butterfly con $w(k,t_2)\ge w(k,t_1)$ per ogni $k$, esiste un'interpolazione libera da arbitraggio statico. Gli autori la costruiscono però sui prezzi normalizzati $C_t/K_t$, con pesi $\alpha_t$ basati su $\sqrt{\theta_t}$, non sulla varianza totale.
- MM2023, p. 26: dopo l'interpolazione, i prezzi vengono comunque "corrected to avoid static arbitrage as described in" CRW2020.

**Deduzione mia**
Due scadenze $T_1<T_2$ prive di arbitraggio di calendario tra loro, alla stessa $k$, hanno per GJ2014 $w(k,T_1)\le w(k,T_2)$. L'interpolazione lineare a $k$ fissata, per $t\in[T_1,T_2]$, è
$$w(k,t)=(1-\lambda)w(k,T_1)+\lambda w(k,T_2),\qquad \lambda=\frac{t-T_1}{T_2-T_1}.$$
Ne segue:
- $\partial_t w(k,t)=\frac{w(k,T_2)-w(k,T_1)}{T_2-T_1}\ge0$, quindi la superficie interpolata è non decrescente in $t$ per ogni $k$;
- per il Lemma di GJ2014 (sotto l'ipotesi di dividendi proporzionali), questo vuol dire assenza di arbitraggio di calendario;
- lo stesso vale tra $t=0$ ($w=0$) e la prima scadenza, perché $w\ge0$;
- ai nodi la funzione è solo continua e lineare a tratti, ma resta monotona.

Due limiti di questo argomento:
1. Riguarda solo il calendario. L'interpolazione lineare in $w$ non garantisce di per sé l'assenza di arbitraggio butterfly sulle fette intermedie. GJ2014 ottiene entrambe le cose interpolando i prezzi, e MM2023 applica la riparazione di CRW2020 a valle.
2. Vale se il confronto è fatto a log-forward-moneyness fissata, la stessa variabile del lemma di GJ2014.

## D22

**Dalla fonte**
- MM2023, p. 26, sottosezione "Coverage performances of the short-term model-free VaR". Gli autori identificano "17 delta points from 0.015 to 0.985". Per ciascuno calcolano la log-forward-moneyness corrispondente con una volatilità simbolica di 0.1, sulla griglia di scadenze 2, 5, 10, 21, 42, 63, 126, 252 giorni. Ne risulta una griglia non costante in log-forward-moneyness al variare della scadenza. A p. 27 la griglia FHS è indicata come $17\times8$ punti.
- La fonte **non specifica la spaziatura** dei 17 punti: non dice né "equispaziati" né elenca i valori intermedi.

**Deduzione mia**
Se i punti fossero equispaziati, il passo sarebbe $(0.985-0.015)/16=0.060625$. È solo un'ipotesi: non è affermato nella fonte.

## D23

**Dalla fonte**
- MM2023, p. 26. Nell'interpolazione temporale sulle varianze totali si aggiungono punti sintetici a scadenza zero con varianza totale pari a 0, poi si interpola linearmente. Nello schema alternativo (p. 26) il punto a scadenza zero è invece espresso in prezzi, uguali ai valori intrinseci.
- M2022, p. 17, Sez. "Interpolation and extrapolation", sottosezione "Before the 1st maturity". Per $t<T_1$ si pone $\theta_t=\lambda\theta_1$, $\psi_t=\lambda\psi_1$, $\rho_t=\rho_1$, con $\lambda=t/T_1<1$. A $k$ fissata si ottiene
  $$\text{eSSVI}(\tilde K,t)=\lambda\,\text{eSSVI}(K,T_1)=\frac{t}{T_1}\text{eSSVI}(K,T_1),$$
  dove $\tilde K=K\,F_0(t)/F_0(T_1)$, cioè stessa $k$. Quindi la volatilità implicita a $t$ e a $T_1$ è la stessa per $k$ fissata, la varianza totale è crescente nella scadenza e non c'è arbitraggio. La procedura viene da Corbetta et al. 2019, sez. 5.2–5.3.
- GJ2014, p. 23: per estrapolare prima della prima scadenza si usa il valore intrinseco della call a $t_0=0$ e si interpola tra $t_0$ e $t_1$ con l'algoritmo del Lemma `lem:interpolation`.

**Deduzione mia**
Le due costruzioni coincidono nella sostanza. L'interpolazione lineare in varianza totale tra il punto sintetico $w(k,0)=0$ e la prima scadenza dà
$$w(k,t)=\frac{t}{T_1}w(k,T_1),$$
cioè proprio la regola di M2022. In entrambi i casi la volatilità implicita resta costante a $k$ fissata per $t<T_1$, e la varianza totale cresce linearmente da 0.

Le differenze sono due:
- M2022 la ottiene a livello di parametri eSSVI ($\theta$ e $\psi$ scalati di $\lambda$, $\rho$ costante) e ne dimostra l'assenza di arbitraggio;
- MM2023 la applica in modo non parametrico punto per punto sulla griglia, poi corregge l'eventuale arbitraggio con CRW2020.

Lo schema alternativo di MM2023 (valori intrinseci a $T=0$) è invece più vicino alla proposta di GJ2014.

## D24

**Dalla fonte**
- M2023, p. 4, Sez. 2.2 "Assumptions", Remark "Weak no butterfly arbitrage conditions/Fukasawa necessary no butterfly arbitrage conditions". Se $k\to C(k)$ non ha arbitraggio butterfly, allora $k\to d_1(k,\hat\sigma(k))$ e $k\to d_2(k,\hat\sigma(k))$ sono **strettamente decrescenti**. Le condizioni sono attribuite a **Fukasawa**, Theorem 2.8 di Fukasawa (Math. Finance, 2012); si veda anche l'abstract a p. 1. L'autrice le chiama condizioni "weak" di non arbitraggio, più deboli dell'assenza di arbitraggio butterfly vera e propria (p. 1).
- M2023, p. 3, Sez. 2.1 "No butterfly arbitrage". Una funzione prezzo call è libera da arbitraggio butterfly se e solo se è convessa, non crescente e contenuta in $]D_0(T)(F_0(T)-K)^+,D_0(T)F_0(T)[$. Questa caratterizzazione è attribuita a Tehranchi (2020). Con prezzi Black-Scholes basta la convessità.
- M2023, p. 4, Proposizione `PropLee`. Sotto le ipotesi del Remark `remarkHypothesis` valgono le condizioni di ala di **Lee** (Lemmi 3.1 e 3.3 di Lee 2004):
  - $\hat\sigma(k)\sqrt T<\sqrt{2k}$ per $k\gg0$;
  - $\hat\sigma(k)\sqrt T<\sqrt{-2k}$ per $k\ll0$.

  Si cita anche Fukasawa 2012, Lemmi 3.2 e 3.5.
- M2023, p. 3: le ipotesi `eqLimitD1` e `eqLimitD2` **non** sono condizioni necessarie per l'assenza di arbitraggio butterfly, ma assunzioni di lavoro.

**Deduzione mia**
Le condizioni necessarie richiamate in senso proprio sono quelle di Fukasawa: monotonia stretta decrescente di $d_1$ e di $d_2$. Le condizioni di Lee compaiono come conseguenze sotto le ipotesi dell'articolo, non come le condizioni necessarie principali.

## D25

**Dalla fonte**
- M2023, p. 3, Sez. 2.1 "No butterfly arbitrage", eq. `eqButtArbitrage` (presumibilmente eq. (2)). Nel caso di volatilità implicite derivabili due volte, la convessità dei prezzi call equivale a richiedere che
  $$\hat\sigma''(k)+d_1'(k,\hat\sigma(k))\,d_2'(k,\hat\sigma(k))\,\hat\sigma(k)$$
  sia non negativa. Questa richiesta è chiamata "Durrleman's Condition". L'equivalenza è attribuita a Roper (2010), Theorem 2.9, condizione (IV3).
- M2023, p. 3: nel contesto dell'articolo (prezzi call da Black-Scholes con vol implicita, dove la condizione di limitatezza è automatica e la convessità implica la monotonia) "there is no butterfly arbitrage iff Call prices are convex".

**Deduzione mia**
Ne segue che la condizione di Durrleman, cioè la non negatività dell'espressione sopra per ogni $k$, garantisce la convessità dei prezzi call nello strike. Di conseguenza garantisce l'assenza di arbitraggio butterfly per la smile, nel caso di smile $C^2$ e nel quadro di M2023.

Questo è coerente con la funzione $g(k)$ di GJ2014 (p. 4, eq. `eq:gBut`, Lemma `lem:NoButterflyArb`): una slice è libera da butterfly se e solo se $g\ge0$ e $\lim_{k\to+\infty}d_+=-\infty$. GJ2014 però non usa il nome "Durrleman" nel passo letto, quindi il collegamento tra le due formulazioni è una mia interpretazione.
