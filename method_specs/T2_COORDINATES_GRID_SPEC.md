# Scheda metodologica T2 — coordinate, forward, griglia

*Versione 1.0 — 2026-12-02. Ogni voce indica la fonte con pagina del PDF arXiv indicato e una frase copiata dal sorgente LaTeX; le frasi sono state verificate sul testo del PDF (estrazione PDFKit, `t2_grid/assistant.py evaluate` e `check_citations`). Etichette: **[Risultato]** teorema/lemma dimostrato nella fonte; **[Metodo]** procedura proposta o usata dagli autori; **[Scelta nostra]** decisione del progetto, con motivazione e verifica; **[Derivazione]** conseguenza elementare scritta da noi.*

## 0. Fonti

| Sigla | Fonte | Versione letta | Uso in T2 |
|---|---|---|---|
| M2023 | A. Mingone, *Smiles in delta*, Quantitative Finance 23(12), 2023 | arXiv:2209.00406v1 (20 pp.) + LaTeX | coordinate, delta, invertibilità strike↔delta |
| MM2023 | C. Martini, A. Mingone, *A closed form model-free approximation for the Initial Margin of option portfolios* | arXiv:2306.16346v1 (35 pp.) + LaTeX | griglia in delta, forward da parità, schema di interpolazione |
| M2022 | A. Mingone, *No arbitrage global parametrization for the eSSVI volatility surface*, Quantitative Finance 22(12), 2022 | arXiv:2204.00312v1 (18 pp.) + LaTeX | definizione di arbitraggio di calendario; estrapolazione prima della prima scadenza |
| GJ2014 | J. Gatheral, A. Jacquier, *Arbitrage-free SVI volatility surfaces*, Quantitative Finance 14(1), 2014 | arXiv:1204.0646v4 (27 pp.) + LaTeX | varianza totale; calendario (Lemma 2.1); SSVI per i dati sintetici |
| CRW2020 | S. N. Cohen, C. Reisinger, S. Wang, *Detecting and repairing arbitrage in traded option prices*, Applied Mathematical Finance 27(5), 2020 | arXiv:2008.09454v1 (32 pp.) + LaTeX | controllo discreto dell'arbitraggio statico (Cousot) |

Impronte SHA-256 di PDF e sorgenti: `bibliography/t2_checksums_sha256.txt`. Fonti **citate dalle fonti ma non lette** (nessun risultato loro è usato direttamente): Fukasawa (2012), Roper (2010), Corbetta et al. (2019), Cousot (2004, 2007), Hendriks–Martini (2019). I loro risultati compaiono qui solo come *enunciati da* M2023, M2022, GJ2014 o CRW2020, e sono indicati così.

## 1. Coordinate (`t2_grid/coordinates.py`)

**C1 — log-forward-moneyness e d1, d2. [Risultato/definizione]** M2023 §2, p. 2: "the Black-Scholes pricing formula for a call option with maturity" T, strike \(F_0(T)e^{k}\) e forward \(F_0(T)\), con
\(d_{1,2}(k,\hat\sigma(k)) = -\frac{k}{\hat\sigma(k)\sqrt{T}} \pm \frac{\hat\sigma(k)\sqrt{T}}{2}\). Quindi \(k=\ln(K/F)\).

**C2 — varianza totale. [Definizione]** GJ2014 §1 (Notations), p. 2: "define the total implied variance by" \(w(k,t)=\sigma_{BS}^2(k,t)t\).

**C3 — delta. [Definizione]** M2023 eq. (1), p. 2: \(\delta(k):= N(d_1(k, \hat\sigma(k)))\): delta forward, non scontata, della call. **[Scelta nostra]** è la sola delta usata in T2 (nessuna delta scontata o *premium-adjusted*, che servono per le convenzioni FX e non per SPX).

**C4 — ritorno da (delta, sigma) a k. [Risultato]** M2023 Remark 2.1, p. 2: la coppia \((\delta(k), \hat\sigma(k))\) "allows to recover the log-forward moneyness": \(k = (-N^{-1}(\delta)+\hat\sigma\sqrt T/2)\hat\sigma\sqrt T\). Implementato in `k_from_delta`; test contro mpmath.

**C5 — quando una smile in strike diventa una smile in delta (e ritorno). [Risultato]** M2023 Lemma 4.1 (p. 6) e Proposition 4.2 (p. 7): la trasformazione è ben definita e invertibile se e solo se \(k\to d_1(k,\hat\sigma(k))\) è strettamente decrescente e suriettiva; "a smile in strike transformed into a smile in delta, can be re-transformed into a smile in strike and such smile necessarily coincides with the initial one" (p. 7). M2023 Lemma 3.1 (p. 6) dà la caratterizzazione equivalente dal lato delta: \(l(\delta)=(N^{-1}(\delta)-\sigma\sqrt T/2)\sigma\sqrt T\) strettamente crescente e suriettiva.

**C6 — condizioni necessarie di non arbitraggio. [Risultato enunciato da M2023, dovuto a Fukasawa]** M2023 Remark 2.4, p. 4 ("Weak no butterfly arbitrage conditions/Fukasawa necessary no butterfly arbitrage conditions"): se \(k \to C(k)\) non ha arbitraggio butterfly, allora \(k \to d_1\) e \(k \to d_2\) sono strettamente decrescenti. **[Scelta nostra]** su ogni scadenza osservata si verifica la decrescenza di d1 e d2 tra strike consecutivi (`monotonicity_report`): è un controllo necessario, non sufficiente, e solo tra punti osservati.

**C7 — conversione delta→k su una smile interpolata. [Scelta nostra]** bisezione su k di \(N(d_1(k,\sigma(k)))=\delta\) nell'intervallo quotato (`k_of_delta_on_smile`); unica per C5 se d1 è decrescente; nessuna estrapolazione.

**C8 — confronto delle coordinate. [Derivazione]**

| Coordinata | Dipende da | Pro | Contro |
|---|---|---|---|
| strike K | niente | è il dato | non confrontabile tra date e scadenze (il forward si muove) |
| moneyness K/S | spot | semplice | ignora tassi e dividendi: a scadenze diverse lo stesso K/S non è lo stesso "punto" |
| k = ln(K/F) | forward | coordinata di GJ2014 Lemma 2.1 e di CRW2020 (m = K/F); model-free dato F | ampiezza quotata cresce come \(\sqrt T\): griglia fissa in k mal coperta alle scadenze brevi |
| delta N(d1) | forward **e** volatilità | i dati sono densi in delta a tutte le scadenze (MM2023 §3.1.1 p. 5) | dipende dalla smile stessa; invertibile solo sotto C5 |
| delta di riferimento (sigma_ref fissa) | forward, sigma_ref | griglia deterministica, "triangolare" in k (MM2023 §3.1.1, §6.3) | non è la delta di mercato del nodo |

## 2. Forward dalla put–call parity (`t2_grid/forward.py`)

**F1 — relazione. [Risultato standard; enunciato in CRW2020]** CRW2020 nota 1, p. 4: "the static arbitrage constraint between call and put options is the put-call parity". Con prezzi scontati: \(C-P=D(F-K)\Rightarrow F_K = K+(C-P)/D\).

**F2 — uso nella letteratura del progetto. [Metodo]** MM2023 §6.3, p. 26: "use the put-call-parity on mid prices to extrapolate forward and discount factors for each quoted maturity having at least two put-call couples". **La procedura di aggregazione non è specificata.**

**F3 — intervallo di parità con bid/ask. [Derivazione]** comprando la call all'ask e vendendo la put al bid (e viceversa) si ottiene \(F\in[K+(C_{bid}-P_{ask})/D,\ K+(C_{ask}-P_{bid})/D]\) per ogni strike, in un mercato senza costi oltre allo spread e con sconto noto.

**F4 — metodi confrontati. [Scelte nostre]** `median_near_atm` (codice T1 invariato: mediana delle \(F_K\) sulle 6 coppie più vicine all'ATM), `wls_spread` (pesi \(1/h_K^2\)), `ols_regression` (regressione \(C-P=a+bK\), stima anche D, come MM2023), `interval` (intersezione degli intervalli F3), `interval_consensus` (tratto coperto dal maggior numero di intervalli), `interval_trimmed` (intersezione senza il 5% dei limiti più estremi per lato; ripiego sul consenso se vuota). **Default: `interval_trimmed`**, motivato dall'esperimento E1 (docs/T2_DECISIONS.md, T2-D2).

**F5 — conseguenza sulle IV. [Derivazione + verifica numerica]** la IV dipende da F: cambiando forward le IV vanno **ricalcolate** dagli stessi prezzi (motore T1), e la gamba OTM va riscelta rispetto al nuovo F. Cambiare solo la coordinata k lascia un errore pari all'effetto del forward sulla IV (E6: mediana 3·10⁻⁴ per 2 bp; ricalcolo: 10⁻¹⁴).

## 3. Smile per scadenza (`t2_grid/smile.py`)

**S1 — interpolazione lineare in k. [Metodo]** MM2023 §6.3, p. 26: "we interpolate linearly on the log-forward moneyness direction since data is dense enough" (sulla volatilità implicita).

**S2 — alternativa su prezzi. [Metodo]** MM2023 §6.3, p. 26: prezzi normalizzati dal forward scontato, poi "monotonic cubic splines on the log-forward moneyness direction", e interpolazione lineare in tempo.

**S3 — scelta. [Scelta nostra]** interpolazione lineare della **varianza totale** w in k (`linear_w`): accuratezza uguale a S1 (E2), nessuna violazione butterfly sulle smile esatte anche con strike radi (S1: fino a 187 violazioni con passo 100 a 7 giorni; S2: 346), e nessun aumento del rumore rispetto a S1 (E2 leave-one-out). Nessuna delle interpolazioni ha una garanzia teorica di assenza di arbitraggio: lo si **verifica** sulla griglia (§5).

**S4 — bordi. [Scelta nostra]** nessuna estrapolazione in k: fuori dagli strike quotati il valore è assente (stato `K_OUTSIDE_QUOTED_RANGE`). MM2023 aggiunge punti sintetici agli estremi per lo schema S2; noi no, per non introdurre valori non osservati.

## 4. Griglia e tempo (`t2_grid/grid.py`)

**G1 — nodi in delta. [Metodo]** MM2023 §6.3, p. 26: "we identify 17 delta points from 0.015 to 0.985 and compute the corresponding log-forward moneyness for a symbolic volatility of 0.1"; motivazione in §3.1.1, p. 5: "the fixed delta grid is generally preferred. Indeed, it implies a grid in log-forward moneyness with a triangular shape". **[Scelta nostra]** spaziatura uniforme dei 17 punti (il paper dà solo estremi e numero); nodi temporali 7, 14, 30, 45, 60, 90 giorni di calendario (ACT/365 come T1), dentro l'intervallo del campione T1; MM2023 usa 2–252 giorni lavorativi.

**G2 — interpolazione in tempo. [Metodo]** MM2023 §6.3, p. 26: "The interpolation on the time-to-maturity direction is done on the implied total variances", aggiungendo "synthetic points for the zero maturity equal to" 0 e interpolando linearmente. **[Scelta nostra]** a k **fisso**.

**G3 — perché a k fisso. [Risultato]** GJ2014 Lemma 2.1, p. 3: "If dividends are proportional to the stock price, the volatility surface w is free of calendar spread arbitrage if and only if" \(\partial_t w(k,t)\ge 0\). **[Derivazione]** se \(w(k,T_a)\le w(k,T_b)\), l'interpolante lineare in t è non decrescente: la proprietà dei dati è conservata tra i nodi (verificato: E3, zero decrescite; lo schema lineare in sigma ne ha 58 con scadenze a 30 giorni). Definizione di calendario anche in M2022 §2.1, p. 3.

**G4 — prima della prima scadenza. [Metodo]** w(k,0)=0 e interpolazione lineare (MM2023 §6.3), cioè volatilità costante a k fisso; è lo stesso effetto dell'estrapolazione eSSVI "before the 1st maturity" (M2022 §5.2.1, pp. 16–17: "the implied volatility on maturities" t e \(T_1\) è la stessa a k fisso).

**G5 — dopo l'ultima scadenza. [Scelta nostra]** nessuna estrapolazione (stato `BEYOND_LAST_MATURITY`).

## 5. Controllo dell'arbitraggio statico (`t2_grid/arbitrage.py`)

**A1 — [Risultato enunciato da CRW2020, dovuto a Cousot]** CRW2020 Proposition 1, p. 8: tutte le strategie di test (Definition 1 p. 7, Definition 2 p. 8) non negative e tutti i vertical spread ≤ 1 se e solo se esistono misure risk-neutral per scadenza non decrescenti in ordine convesso con media 1. Quantità normalizzate \(m=K/F\), \(c=C/(DF)\) (§2.3, pp. 6–7); punto \((m=0,c=1)\) aggiunto per ogni scadenza (p. 7: "We augment the given price data with the price that corresponds to a call struck at 0").

**A2 — [Scelta nostra]** si enumerano tutti i test (O(N³)) invece della riduzione di CRW2020 Table 1 (p. 9), che serve all'efficienza; tolleranza assoluta 10⁻¹². **Nessuna riparazione** (compito di T5): si riporta solo il risultato.

## 6. Dati sintetici (`t2_grid/synthetic.py`)

**D1 — superficie generatrice. [Risultato]** SSVI, GJ2014 Definition 4.1 (p. 11), eq. (4.1); phi power-law (Example 4.2, p. 14) o Heston-like (Example 4.1, p. 13). Assenza di arbitraggio di calendario: Theorem 4.1 (p. 12); di butterfly: Theorem 4.2 (p. 14), condizioni \(\theta\varphi(1+|\rho|)<4\) e \(\theta\varphi^2(1+|\rho|)\le 4\). **[Scelta nostra]** le condizioni sono verificate numericamente sull'intervallo di \(\theta\) usato (7–90 giorni), non per ogni \(\theta>0\).

**D2 — mercato sintetico. [Scelta nostra]** forward \(S e^{(r-q)T}\), sconto \(e^{-rT}\), strike a passo 5 tra le delta 0.01 e 0.99, tick 0.05, semi-spread relativo (0.5% base, 2% stress), medie non centrate (prezzo vero uniforme nello spread), quotazioni mancanti, coppie anomale. Nessun dato reale.
