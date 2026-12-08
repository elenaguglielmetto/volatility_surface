# Risposte

## D01

**Dalla fonte**
- GJ2014, PDF p. 14, sezione "Surface SVI: A surface free of static arbitrage", **Teorema 4.2** (label `thm:Butterfly`): la superficie SSVI (eq. `eq:ssvi`) è priva di arbitraggio butterfly se, per ogni θ > 0:
  1. θ φ(θ) (1 + |ρ|) < 4;
  2. θ φ(θ)² (1 + |ρ|) ≤ 4.
- GJ2014, PDF p. 14 (dimostrazione del teorema): per simmetria basta considerare 0 ≤ ρ < 1; la prova passa per la funzione g dell'eq. `eq:gBut` riscritta in z = φk.
- M2022, PDF p. 3, sezione 2.2.1 "The Gatheral-Jacquier (GJ) no Butterfly arbitrage sufficient conditions": nella notazione ψ = θφ, le condizioni GJ (Teorema 4.2 di GJ2014) unite alla condizione asintotica necessaria legata alla moment formula di Lee sono: necessaria ψ ≤ 4/(1+|ρ|); sufficiente: la precedente e ψ² ≤ 4θ/(1+|ρ|) =: f_GJ(θ,|ρ|). M2022 precisa che sono sufficienti ma non necessarie.

**Deduzione mia**
- Con ψ = θφ, la condizione 2 di GJ2014 (θφ²(1+|ρ|) ≤ 4) equivale a ψ² ≤ 4θ/(1+|ρ|), coerente con la forma riportata in M2022. Nella versione di M2022 la prima disuguaglianza è scritta con "≤" invece del "<" stretto di GJ2014.

## D02

**Dalla fonte**
- MM2023, PDF p. 26, sezione "Coverage performances of the short-term model-free VaR" (dentro "Numerical experiments"): dati di fine giornata su opzioni S&P500 (progetto Clearify). Pulizia: si rimuovono le opzioni con volume 0; si usa la **put-call parity sui prezzi mid** per estrarre forward e fattori di sconto per ogni scadenza quotata che abbia **almeno due coppie put-call**.
- Poi si scartano le call che non soddisfano DF_t(T)(F_t(T)−K)^+ ≤ C_t(T,K) ≤ DF_t(T)F_t(T) e le put che non soddisfano DF_t(T)(K−F_t(T))^+ ≤ P_t(T,K) ≤ DF_t(T)K. Le put rimaste sono trasformate in call e tutti i calcoli successivi sono fatti sulle call.
- MM2023, PDF p. 28, sezione "Practical implementation of the neural-SDE model": si usano gli stessi dati e forward e sconti sono calcolati "similarly".
- MM2023, PDF p. 29: nel calcolo del VaR a orizzonte h si assumono tassi costanti, DF_{t+h}(τ) = DF_t(τ) e F_{t+h}(τ) = (S_{t+h}/S_t) F_t(τ).

**Deduzione mia**
- La fonte non specifica la tecnica numerica di regressione/stima usata sulla parità (per es. regressione lineare o altro): questo dettaglio non è nelle fonti consultate.

## D03

**Output dello strumento T2** (`parity_forward`, metodo `interval_trimmed`, execution_id 6412128ed5f58ff3):
- F = 6412.373236768054
- D = 0.997529
- interval = [6411.1511043789205, 6413.595369157188]
- pairs = 6, trimmed_per_side = 0
- feasible = true
- share_pairs_consistent = 1.0
- dispersion_mad = 0.022154744373438007

**Dalla fonte**
- MM2023, PDF p. 26: nei test empirici il forward è ricavato con la put-call parity sui prezzi mid, per scadenze con almeno due coppie put-call (vedi D02).

**Deduzione mia**
- Lo strumento segnala `feasible: true` e `share_pairs_consistent: 1.0`: gli intervalli delle 6 coppie sono compatibili (hanno intersezione non vuota) e nessuna coppia è stata scartata (trimmed_per_side = 0). Il forward stimato è F = 6412.373236768054, nell'intervallo [6411.1511043789205, 6413.595369157188]. Il metodo "interval_trimmed" è una scelta dello strumento: non è il metodo descritto nella fonte (parità sui mid).

## D04

**Dalla fonte**
- MM2023, PDF p. 26, sezione "Coverage performances of the short-term model-free VaR": per ottenere prezzi storici normalizzati si calcolano prezzi sintetici su una griglia fissa di time-to-maturity e log-forward moneyness. La griglia è definita **in delta**: **17 punti di delta da 0.015 a 0.985**, convertiti nella corrispondente log-forward moneyness usando una **volatilità simbolica di 0.1**, sulle scadenze di **2, 5, 10, 21, 42, 63, 126 e 252 giorni**.
- Di conseguenza la griglia **non è costante in log-forward moneyness** al variare della scadenza.
- Le volatilità implicite sono calcolate dai prezzi reali, interpolate linearmente in moneyness e linearmente in varianza totale nel tempo (con punti sintetici a scadenza zero pari a 0); i prezzi interpolati sono poi corretti per eliminare l'arbitraggio statico come in CRW2020 (`cohen2020detecting`).

**Deduzione mia**
- Ne risultano 17 × 8 = 136 nodi per data. La fonte non elenca esplicitamente i 17 valori intermedi di delta (non dice se sono equispaziati).

## D05

**Dalla fonte**
- M2022, PDF p. 16, sezione 6 "Interpolation and extrapolation": i metodi sono **presi da Corbetta et al. 2019** (`corbetta2019robust`, "robust calibration" di Zeliade).
- M2022, PDF p. 16, sottosezione "Interpolation": date due scadenze calibrate T_1 < T_2 con parametri (ρ_1,θ_1,ψ_1) e (ρ_2,θ_2,ψ_2), per t ∈ [T_1,T_2], "similarly to what is done in section 5.1.2" di corbetta2019robust:
  - θ_t = (1−λ)θ_1 + λθ_2
  - ψ_t = (1−λ)ψ_1 + λψ_2
  - ψ_t ρ_t = (1−λ)ψ_1ρ_1 + λψ_2ρ_2
  con λ = (t−T_1)/(T_2−T_1).
- Verifica calendar (stessa pagina): per T_1 ≤ t < u ≤ T_2, θ_u > θ_t; la condizione sufficiente ψ_uθ_t − ψ_tθ_u ≤ 0 diventa (μ−λ)(ψ_2θ_1 − ψ_1θ_2) ≤ 0; la seconda condizione necessaria diventa (μ−λ)(ψ_2(1±ρ_2) − ψ_1(1±ρ_1)) > 0, vere perché le fette calibrate sono prive di arbitraggio.
- M2022, PDF p. 16: le condizioni butterfly al tempo t sono dimostrate in corbetta2019robust.
- M2022, PDF p. 2 (Introduzione): nella procedura Zeliade si interpolano/estrapolano "linearly" i parametri.

**Deduzione mia**
- Si interpola linearmente il prodotto ψρ, non ρ direttamente: ρ_t = [(1−λ)ψ_1ρ_1 + λψ_2ρ_2]/ψ_t.

## D06

**Dalla fonte**
- GJ2014, PDF p. 4, sezione "Butterfly arbitrage", **Definizione** `def:ButterflyArb`: una fetta è priva di arbitraggio butterfly se la densità corrispondente è non negativa.
- GJ2014, PDF p. 4, eq. `eq:gBut`: g(k) := (1 − k w'(k)/(2w(k)))² − (w'(k)²/4)(1/w(k) + 1/4) + w''(k)/2.
- GJ2014, PDF p. 4, **Lemma** `lem:NoButterflyArb`: una fetta è priva di arbitraggio butterfly **se e solo se g(k) ≥ 0 per ogni k ∈ ℝ e lim_{k→+∞} d_+(k) = −∞**, con d_±(k) = −k/√w(k) ± √w(k)/2.
- Dimostrazione (stessa pagina): la densità è p(k) = g(k)/√(2πw(k)) · exp(−d_−(k)²/2) (Breeden-Litzenberger); la condizione asintotica equivale a prezzi call che tendono a 0 per k → ∞. Si assume w di classe C².

**Deduzione mia**
- Il segno della densità coincide con quello di g perché gli altri fattori sono positivi; per questo la condizione è su g più il limite di d_+.

## D07

**Dalla fonte**
- M2022, PDF p. 3, sezione 2.1 "Calendar spread arbitrage": un arbitraggio di calendario si ha quando c'è la certezza di non perdere denaro e una possibilità non nulla di payoff positivo detenendo **due call con scadenze diverse e stessa moneyness**. In generale è escluso richiedendo che **la funzione prezzo call sia non decrescente nella time-to-maturity a moneyness fissata**.
- Stessa pagina: per due fette SSVI (ρ_1,θ_1,ψ_1), (ρ_2,θ_2,ψ_2), le condizioni sono quelle di Hendriks e Martini (Prop. 3.5 di hendriks2019extended): necessarie θ_2 > θ_1 e ψ_2 > ψ_1 max((1+ρ_1)/(1+ρ_2), (1−ρ_1)/(1−ρ_2)) ≥ ψ_1; sufficienti: le precedenti e ψ_2 ≤ (ψ_1/θ_1)θ_2 (oppure una condizione alternativa quadratica). M2022 sceglie ψ_2 ≤ (ψ_1/θ_1)θ_2 perché più trattabile.
- A conferma, GJ2014, PDF p. 3, Lemma `lem:noCalendarArb`: con dividendi proporzionali, assenza di arbitraggio di calendario ⇔ ∂_t w(k,t) ≥ 0.

**Deduzione mia**
- Nessuna aggiunta sostanziale.

## D08

**Dalla fonte**
- No. M2023, PDF p. 4, sezione "No butterfly arbitrage in the delta notation": indicato con Σ_A l'insieme delle smile in delta senza arbitraggio butterfly, gli autori scrivono che **non raggiungeranno** l'obiettivo di parametrizzare Σ_A, ma parametrizzeranno l'insieme più ampio delle smile che soddisfano le due condizioni (monotonia) sulle funzioni d_1 e d_2.
- M2023, PDF p. 4, Remark: condizioni deboli/necessarie di Fukasawa: se k → C(k) è senza arbitraggio butterfly, d_1 e d_2 sono strettamente decrescenti.
- M2023, PDF p. 13, **Teorema** `theoParamT1` ("Parametrization of weak arbitrage-free smiles"), eq. `eqSigmaT1`: ogni σ(δ) ∈ Σ_WA q.o. differenziabile si parametrizza con un numero reale δ̃ ∈ ]1/2,1[ e tre funzioni λ, μ, α (positive, con condizioni di integrabilità/limite).
- M2023, PDF p. 19, Conclusione: la parametrizzazione (un numero reale e tre funzioni positive) garantisce solo le condizioni deboli di Fukasawa; caratterizzare le smile in delta prive di arbitraggio butterfly resta un problema aperto, sia in delta sia in strike.

**Deduzione mia**
- Quindi la parametrizzazione di M2023 copre un sovrainsieme (Σ_WA ⊇ Σ_A): una smile così costruita non è garantita priva di arbitraggio butterfly.

## D09

**Dalla fonte**
- MM2023, PDF p. 26, sezione "Coverage performances...": calcolate le volatilità implicite dai prezzi reali, si **interpola linearmente nella direzione della log-forward moneyness** (i dati sono sufficientemente densi); **nella direzione del tempo** l'interpolazione è sulle **varianze totali implicite** (σ² × time-to-maturity), aggiungendo punti sintetici a scadenza zero pari a 0 e interpolando linearmente. I prezzi interpolati sono poi corretti per l'arbitraggio statico come in CRW2020.
- MM2023, PDF p. 26: schema alternativo di confronto: punti sintetici a scadenza zero (prezzi = valore intrinseco) e a moneyness estreme (prezzo = forward scontato a sinistra, 0 a destra), normalizzazione per il forward scontato, spline cubiche monotone in moneyness e interpolazione lineare nel tempo; i risultati non cambiano significativamente.
- MM2023, PDF p. 28 (neural-SDE): stesso algoritmo (interpolazione lineare della vol implicita nello spazio, lineare in varianza totale nel tempo), usato anche per valutare G fuori griglia.

**Deduzione mia**
- Nessuna aggiunta sostanziale.

## D10

**Dalla fonte**
- CRW2020, PDF p. 6, sezione "Shape constraints of the call price surface": quantità normalizzate M_{T_i} = S_{T_i}/F_i, **k^i_j = K^i_j/F_i** (strike normalizzato per il forward), **c^i_j = C^i_j/(D_i F_i)** (prezzo call diviso per sconto e forward); c^i_j = E^Q[(M_{T_i} − k^i_j)^+]. Si definisce la funzione call normalizzata c(T,k) = E^Q[(M_T − k)^+], k ≥ 0.
- CRW2020, PDF p. 6–7: vincoli di forma: per k_3 > k_2 > k_1 ≥ 0, −1 ≤ pendenze consecutive crescenti ≤ 0 (monotonia e convessità), 0 ≤ c ≤ 1, c(T,·) ≤ c(U,·) per T < U (eq. `eq:surface_no_arbitrage`, `eq:call_shape_constraints`).
- CRW2020, PDF p. 7: rivedendo la costruzione di Cousot, si **aumentano i dati con una call di strike 0 per ogni scadenza**: K^i_0 = 0, C^i_0 = F_i, cioè k^i_0 = 0 e c^i_0 = 1. Questa aggiunta "is necessary to check arbitrage relationships between call options and forwards". Poi si definiscono le pendenze β (eq. `eq:beta`) usate nelle strategie di test (spread verticali, calendar, calendar-vertical).

**Deduzione mia**
- In CRW2020 k è il rapporto K/F, non il logaritmo. Il punto (0,1) rende le relazioni con il forward (per es. pendenza ≥ −1 vicino a k = 0, limite c → 1) controllabili con le stesse strategie di test sui soli prezzi call.

## D11

**Output dello strumento T2** (`strike_from_delta`, execution_id 950bb8a9cdb5460d), con delta 0.25, sigma 0.15, maturity 0.1643835616438356, forward 6400:
- k = 0.04286932926842735
- strike = 6680.329546459674

**Dalla fonte**
- M2023, PDF p. 2, eq. `eqDefDelta`: δ(k) := N(d_1(k, σ̂(k))), con d_{1,2} = −k/(σ̂√T) ± σ̂√T/2; Remark `remarkFromDeltaToK`: k = (−N^{-1}(δ) + σ̂√T/2) σ̂√T. Lo strike è F_0(T)e^k (stessa pagina).

**Deduzione mia**
- Lo strike K = 6400·e^k > F, coerente con una call OTM a delta 0.25 (delta forward, non scontata, come indicato dallo strumento).

## D12

**Dalla fonte**
- MM2023, PDF p. 26, sezione "Coverage performances...": i dati di mercato sono in genere **densi attorno all'ATM per le scadenze brevi e si allargano al crescere della scadenza**; "for this reason" la griglia fissa più accorta dovrebbe essere in delta (17 punti da 0.015 a 0.985, convertiti in moneyness con vol simbolica 0.1). Così la griglia non è costante in log-forward moneyness tra le scadenze.

**Deduzione mia**
- Una griglia in delta si allarga automaticamente in moneyness con la scadenza (il range in k scala con σ√T), seguendo la dispersione dei dati quotati ed evitando nodi lontani dai dati alle scadenze brevi o troppo concentrati a quelle lunghe. Altre motivazioni (per es. prassi di risk management in delta) compaiono in M2023, PDF p. 1, Introduzione, ma non sono la motivazione data da MM2023 per questa griglia.

## D13

**Dalla fonte**
- M2022, PDF p. 17, sottosezione "Before the 1st maturity": per t < T_1: θ_t = λθ_1, ψ_t = λψ_1, ρ_t = ρ_1, con λ = t/T_1 < 1.
- Perché non c'è arbitraggio (stessa pagina): θ e ψ crescono, ρ è costante e la prima fetta è calibrata senza arbitraggio; la vol implicita alle scadenze t e T_1 è la stessa a k fissato, quindi le varianze totali crescono con la scadenza (niente calendar) e non c'è arbitraggio butterfly perché la smile a T_1 ne è priva.
- Dimostrazione (stessa pagina): confrontando eSSVI(K,T_1) ed eSSVI(K̃,t), se k = k̃ (cioè K̃ = K F_0(t)/F_0(T_1)) allora eSSVI(K̃,t) = λ eSSVI(K,T_1) = (t/T_1) eSSVI(K,T_1).
- M2022, PDF p. 16: i metodi di estrapolazione derivano da corbetta2019robust.

**Deduzione mia**
- Varianza totale proporzionale a t ⇒ vol implicita σ² = w/t invariata in k, quindi la fetta a t ha la stessa forma della smile a T_1 (butterfly-free) e w cresce linearmente in t (calendar-free).
