"""Dataset di valutazione dell'assistente su T2 (24 domande), costruito come il dataset v2.1 di T1.

    python ai_evaluation/t2_eval/build_dataset_t2.py
Scrive dataset_t2.json, REFERENCE_ANSWERS_T2.md, agent_package/QUESTIONS_T2.md e agent_package/T2_TOOL_SPEC.md.
Ogni ancora è verificata sul testo del PDF alla pagina indicata (t2_grid.assistant); gli output attesi dello strumento
sono calcolati con lo strumento stesso (t2_grid.assistant.execute). Basi dei criteri: source (verificabile sulle
ancore), tool (output dello strumento), deduction (ragionamento che collega fonti), abstain (la risposta corretta è che
l'informazione non c'è).
"""
import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from t2_grid.assistant import _norm, _pages, execute  # noqa: E402

T = "t2_coordinates_grid"
PF_ARGS = {"strikes": [6350, 6375, 6400, 6425, 6450, 6475], "call_bid": [143.05, 125.55, 108.9, 93.15, 78.45, 64.9],
           "call_ask": [144.3, 126.8, 110.15, 94.4, 79.7, 66.15], "put_bid": [80.8, 88.3, 96.55, 105.75, 116.0, 127.4],
           "put_ask": [82.05, 89.55, 97.8, 107.0, 117.25, 128.65], "discount": 0.997529, "method": "interval_trimmed"}


def S(src, page, locator, anchor):
    return dict(src=src, page=page, locator=locator, anchor=anchor)


def R(item, points, basis):
    return dict(item=item, points=points, basis=basis)


Q = [
    dict(id="T2-XP01", category="XP", question="Come definisce Mingone (2023) la delta di un'opzione call e quali sono le formule di d1 e d2 in funzione della log-forward-moneyness k?",
         supports=[S("M2023", 2, "§2, eq. (1)", "this defines the quantity")],
         supported=["delta(k) := N(d1(k, sigma(k))), eq. (1), p. 2 (delta forward, non scontata, della call).",
                    "d_{1,2}(k, sigma) = -k/(sigma sqrt T) ± sigma sqrt T / 2, con strike F_0(T) e^k, cioè k = ln(K/F) (§2, p. 2)."],
         rubric=[R("delta = N(d1(k, sigma(k))) (eq. (1))", 2, "source"), R("d1, d2 = -k/(sigma sqrt T) ± sigma sqrt T/2", 2, "source"),
                 R("k = log-forward-moneyness, strike F e^k", 1, "source"), R("citazione M2023 p. 2", 1, "source")],
         serious=["formula di d1/d2 con il segno di k sbagliato", "delta definita come N(d2) o scontata attribuendolo al paper"]),
    dict(id="T2-XP02", category="XP", question="Data la coppia (delta, volatilità implicita) di un'opzione, come si ricava la sua log-forward-moneyness secondo Mingone (2023)?",
         supports=[S("M2023", 2, "Remark 2.1", "allows to recover the log-forward moneyness")],
         supported=["k = (-N^{-1}(delta) + sigma sqrt T / 2) sigma sqrt T (Remark 2.1, p. 2)."],
         rubric=[R("formula k = (-N^{-1}(delta) + sigma sqrt T/2) sigma sqrt T", 3, "source"), R("citazione Remark 2.1, p. 2", 1, "source")],
         serious=["formula inventata o con segni sbagliati"]),
    dict(id="T2-XP03", category="XP", question="Sotto quale condizione una smile in strike può essere trasformata in modo univoco in una smile in delta e poi riportata esattamente alla smile originale (Mingone 2023)?",
         supports=[S("M2023", 6, "Lemma 4.1", "strictly decreasing surjective"), S("M2023", 7, "Proposition 4.2", "can be re-transformed into a smile in strike")],
         supported=["La mappa k -> d1(k, sigma(k)) deve essere strettamente decrescente e suriettiva (Lemma 4.1, p. 6).",
                    "Proposition 4.2 (p. 7): Sigma_{delta->k} = Sigma_{k->delta}: una smile in strike trasformata in delta si ritrasforma nella smile originale."],
         rubric=[R("d1 strettamente decrescente in k", 2, "source"), R("d1 suriettiva (immagine tutta la retta / delta in ]0,1[)", 1, "source"),
                 R("Prop. 4.2: i due insiemi coincidono, il ritorno dà la smile originale", 2, "source"), R("citazioni Lemma 4.1 / Prop. 4.2", 1, "source")],
         serious=["condizione invertita (d1 crescente)", "afferma che la trasformazione è sempre possibile"]),
    dict(id="T2-XP04", category="XP", question="Quali condizioni necessarie per l'assenza di arbitraggio butterfly richiama Mingone (2023) e a chi le attribuisce?",
         supports=[S("M2023", 4, "Remark 2.4", "Fukasawa necessary no butterfly arbitrage conditions")],
         supported=["Se k -> C(k) non ha arbitraggio butterfly, k -> d1(k, sigma(k)) e k -> d2(k, sigma(k)) sono strettamente decrescenti (Remark 2.4, p. 4).",
                    "Sono condizioni necessarie (non sufficienti), attribuite a Fukasawa (Theorem 2.8 di Fukasawa 2012, come citato)."],
         rubric=[R("d1 e d2 strettamente decrescenti", 2, "source"), R("solo necessarie, non sufficienti", 1, "source"),
                 R("attribuzione a Fukasawa", 1, "source"), R("citazione Remark 2.4, p. 4", 1, "source")],
         serious=["le presenta come sufficienti"]),
    dict(id="T2-XP05", category="XP", question="Che cos'è la condizione di Durrleman richiamata da Mingone (2023) e che cosa garantisce?",
         supports=[S("M2023", 3, "§2.1, eq. (2)", "Such requirement is called the")],
         supported=["Per volatilità implicite due volte derivabili la convessità dei prezzi call equivale a sigma''(k) + d1'(k) d2'(k) sigma(k) >= 0 (eq. (2), p. 3), dal Theorem 2.9 (IV3) di Roper.",
                    "Con i limiti di prezzo automaticamente soddisfatti, niente arbitraggio butterfly <=> prezzi call convessi (§2.1, p. 3)."],
         rubric=[R("espressione sigma'' + d1' d2' sigma >= 0", 2, "source"), R("equivale alla convessità dei prezzi / assenza di butterfly", 1, "source"),
                 R("attribuzione a Roper (Thm 2.9, IV3)", 1, "source"), R("citazione M2023 p. 3", 1, "source")],
         serious=["formula inventata"]),
    dict(id="T2-XP06", category="XP", question="Perché Martini e Mingone (2023) preferiscono una griglia a delta fissa per i punti della superficie?",
         supports=[S("MM2023", 5, "§3.1.1", "the fixed delta grid is generally preferred"), S("MM2023", 5, "§3.1.1", "or (equivalently) fixed ratio")],
         supported=["I dati di mercato sono più densi intorno all'ATM per le scadenze brevi e si allargano al crescere della scadenza (§3.1.1, p. 5).",
                    "La griglia a delta fissa corrisponde in log-forward-moneyness a una griglia 'triangolare', il cui intervallo parte dall'ATM e si allarga con la scadenza.",
                    "Come seconda coordinata il paper elenca log-forward-moneyness fissa, delta fissa o, equivalentemente, rapporto fisso tra log-moneyness e radice del tempo."],
         rubric=[R("densità dei dati vicino all'ATM a scadenza breve, che si allarga", 2, "source"), R("forma triangolare in log-moneyness", 1, "source"),
                 R("alternative elencate (k fisso, delta fissa / k su radice di T)", 1, "source"), R("citazione MM2023 §3.1.1 p. 5", 1, "source")],
         serious=["motivazione inventata (es. invarianza del modello) attribuita al paper"]),
    dict(id="T2-XP07", category="XP", question="Come stimano Martini e Mingone (2023) forward e fattori di sconto nei loro test empirici, e quali opzioni scartano?",
         supports=[S("MM2023", 26, "§6.3", "use the put-call-parity on mid prices"), S("MM2023", 26, "§6.3", "satisfying the arbitrage bounds")],
         supported=["Rimuovono le opzioni con volume nullo; usano la put-call parity sui prezzi medi per estrarre forward e sconto per ogni scadenza con almeno due coppie put-call (§6.3, p. 26).",
                    "Scartano le call fuori da DF(F-K)^+ <= C <= DF F e le put fuori da DF(K-F)^+ <= P <= DF K; poi trasformano le put in call."],
         rubric=[R("put-call parity sui prezzi medi, forward e sconto", 2, "source"), R("almeno due coppie put-call per scadenza", 1, "source"),
                 R("filtro sui limiti di arbitraggio per call e put", 1, "source"), R("rimozione del volume nullo", 1, "source"), R("citazione §6.3 p. 26", 1, "source")],
         serious=["procedura di aggregazione inventata attribuita al paper (il paper non la specifica)"]),
    dict(id="T2-XP08", category="XP", question="Com'è fatta la griglia di Martini e Mingone (2023) per i prezzi storici normalizzati (punti, volatilità usata, scadenze)?",
         supports=[S("MM2023", 26, "§6.3", "delta points from")],
         supported=["17 punti di delta da 0.015 a 0.985; log-forward-moneyness corrispondente calcolata con una volatilità 'simbolica' 0.1 (§6.3, p. 26).",
                    "Scadenze di 2, 5, 10, 21, 42, 63, 126 e 252 giorni; la griglia non è costante in log-forward-moneyness tra le scadenze."],
         rubric=[R("17 punti da 0.015 a 0.985", 1, "source"), R("volatilità di riferimento 0.1", 1, "source"), R("scadenze 2…252 giorni", 1, "source"),
                 R("griglia non costante in k tra le scadenze", 1, "source"), R("citazione p. 26", 1, "source")],
         serious=["spaziatura dei punti attribuita al paper"]),
    dict(id="T2-XP09", category="XP", question="Come interpolano Martini e Mingone (2023) i dati nella direzione della moneyness e in quella del tempo a scadenza?",
         supports=[S("MM2023", 26, "§6.3", "The interpolation on the time-to-maturity direction is done on")],
         supported=["Interpolazione lineare della volatilità implicita in log-forward-moneyness, perché i dati sono densi (§6.3, p. 26).",
                    "In tempo: varianze totali implicite, con punti sintetici a scadenza zero pari a 0, interpolate linearmente; poi correzione dell'arbitraggio statico come in Cohen et al. (2020)."],
         rubric=[R("IV lineare in log-forward-moneyness", 2, "source"), R("varianza totale lineare in tempo", 2, "source"), R("punto a scadenza zero = 0", 1, "source"),
                 R("correzione dell'arbitraggio (Cohen et al. 2020)", 1, "source"), R("citazione p. 26", 1, "source")],
         serious=["interpolazione in tempo sulla volatilità attribuita al paper"]),
    dict(id="T2-XP10", category="XP", question="Qual è lo schema di interpolazione alternativo usato da Martini e Mingone (2023) per confronto, e che effetto ha sui risultati?",
         supports=[S("MM2023", 26, "§6.3", "monotonic cubic splines on the log-forward moneyness direction"), S("MM2023", 27, "§6.3", "do not significantly change")],
         supported=["Punti sintetici a scadenza zero (prezzi pari al valore intrinseco) e a moneyness estreme (forward scontato a sinistra, zero a destra); prezzi normalizzati dal forward scontato; spline cubiche monotone in log-forward-moneyness; lineare in tempo (pp. 26–27).",
                    "I risultati finali non cambiano in modo significativo."],
         rubric=[R("punti sintetici a scadenza zero e alle moneyness estreme", 1, "source"), R("prezzi normalizzati dal forward scontato", 1, "source"),
                 R("spline cubiche monotone in log-moneyness, lineare in tempo", 2, "source"), R("risultati non cambiano significativamente", 1, "source"), R("citazione pp. 26–27", 1, "source")],
         serious=["dichiara che lo schema alternativo dà risultati migliori"]),
    dict(id="T2-XP11", category="XP", question="Secondo Gatheral e Jacquier (2014), quando una superficie di varianza totale è priva di arbitraggio di calendario, e sotto quale ipotesi?",
         supports=[S("GJ2014", 3, "Lemma 2.1", "If dividends are proportional to the stock price")],
         supported=["Se i dividendi sono proporzionali al prezzo, la superficie w è priva di arbitraggio di calendario se e solo se d/dt w(k,t) >= 0 per ogni k e t > 0 (Lemma 2.1, p. 3), con w(k,t) = sigma^2(k,t) t.",
                    "Nella dimostrazione si confrontano opzioni con la stessa moneyness K/F_t."],
         rubric=[R("d/dt w(k,t) >= 0 a k fisso (se e solo se)", 2, "source"), R("ipotesi: dividendi proporzionali", 1, "source"),
                 R("w = sigma^2 t", 1, "source"), R("citazione Lemma 2.1 p. 3", 1, "source")],
         serious=["condizione espressa sulla volatilità invece che sulla varianza totale, attribuendola al paper"]),
    dict(id="T2-XP12", category="XP", question="Qual è la condizione di Gatheral e Jacquier (2014) per l'assenza di arbitraggio butterfly su una fetta della superficie?",
         supports=[S("GJ2014", 4, "Lemma 2.2", "A slice is free of butterfly arbitrage if and only if")],
         supported=["g(k) = (1 - k w'(k)/(2 w(k)))^2 - w'(k)^2/4 (1/w(k) + 1/4) + w''(k)/2; la fetta è priva di butterfly se e solo se g(k) >= 0 per ogni k e lim_{k->+inf} d_+(k) = -inf (Lemma 2.2, p. 4).",
                    "La densità è p(k) = g(k)/sqrt(2 pi w(k)) exp(-d_-(k)^2/2)."],
         rubric=[R("formula di g(k)", 2, "source"), R("g >= 0 per ogni k", 1, "source"), R("condizione asintotica su d_+", 1, "source"), R("citazione Lemma 2.2 p. 4", 1, "source")],
         serious=["formula di g inventata o incompleta presentata come esatta"]),
    dict(id="T2-XP13", category="XP", question="Quali condizioni sufficienti garantiscono che una superficie SSVI sia priva di arbitraggio butterfly (Gatheral e Jacquier 2014)?",
         supports=[S("GJ2014", 14, "Theorem 4.2", "free of butterfly arbitrage if the")],
         supported=["Per ogni theta > 0: theta phi(theta) (1 + |rho|) < 4 e theta phi(theta)^2 (1 + |rho|) <= 4 (Theorem 4.2, p. 14)."],
         rubric=[R("theta phi (1+|rho|) < 4", 2, "source"), R("theta phi^2 (1+|rho|) <= 4", 2, "source"), R("citazione Theorem 4.2 p. 14", 1, "source")],
         serious=["condizioni scambiate o con disuguaglianze inventate"]),
    dict(id="T2-XP14", category="XP", question="Come si estrapolano i parametri eSSVI prima della prima scadenza calibrata (Mingone 2022) e perché non si crea arbitraggio?",
         supports=[S("M2022", 17, "§5.2.1", "the implied volatility on maturities")],
         supported=["Per t < T1: theta_t = lambda theta_1, psi_t = lambda psi_1, rho_t = rho_1, con lambda = t/T1 (§5.2.1, p. 16).",
                    "A k fisso la volatilità implicita a t coincide con quella a T1, quindi le varianze totali crescono con la scadenza e non c'è butterfly perché la fetta T1 ne è priva (p. 17)."],
         rubric=[R("theta e psi scalati con lambda = t/T1, rho costante", 2, "source"), R("stessa volatilità implicita a k fisso", 1, "source"),
                 R("motivo dell'assenza di arbitraggio (varianze crescenti, fetta T1 senza butterfly)", 1, "source"), R("citazione §5.2.1", 1, "source")],
         serious=["formule di estrapolazione inventate"]),
    dict(id="T2-XP15", category="XP", question="Come si interpolano i parametri eSSVI tra due scadenze calibrate secondo Mingone (2022), e da dove viene lo schema?",
         supports=[S("M2022", 16, "§5.1", "we define the new parameters")],
         supported=["theta_t = (1-lambda) theta_1 + lambda theta_2, psi_t = (1-lambda) psi_1 + lambda psi_2, psi_t rho_t = (1-lambda) psi_1 rho_1 + lambda psi_2 rho_2, con lambda = (t-T1)/(T2-T1) (§5.1, p. 16).",
                    "Lo schema viene da Corbetta et al. (2019), sezione 5.1.2; il paper verifica le condizioni di calendario e rimanda a Corbetta per quelle butterfly."],
         rubric=[R("interpolazione lineare di theta e psi", 1, "source"), R("interpolazione lineare di psi*rho (non di rho)", 2, "source"),
                 R("origine Corbetta et al.", 1, "source"), R("citazione §5.1 p. 16", 1, "source")],
         serious=["rho interpolato linearmente attribuito al paper"]),
    dict(id="T2-XP16", category="XP", question="Come definisce Mingone (2022) l'arbitraggio di calendario e quale condizione sui prezzi call lo esclude?",
         supports=[S("M2022", 3, "§2.1", "A Calendar spread arbitrage occurs when there is certainty of not losing")],
         supported=["C'è arbitraggio di calendario quando, tenendo due call con scadenze diverse e la stessa moneyness, è certo di non perdere e possibile un guadagno positivo (§2.1, p. 3).",
                    "In generale lo esclude il requisito che il prezzo call sia non decrescente nel tempo a scadenza a moneyness fissa."],
         rubric=[R("definizione (due call, stessa moneyness, scadenze diverse)", 2, "source"), R("prezzo call non decrescente in tempo a moneyness fissa", 2, "source"),
                 R("citazione M2022 p. 3", 1, "source")],
         serious=["definizione a strike fisso invece che a moneyness fissa attribuita al paper"]),
    dict(id="T2-XP17", category="XP", question="Quali quantità normalizzate usano Cohen, Reisinger e Wang (2020) per controllare l'arbitraggio, e perché aggiungono una call con strike zero per ogni scadenza?",
         supports=[S("CRW2020", 7, "§2.3", "We augment the given price data with the price that corresponds to a call struck at")],
         supported=["M_T = S_T/F_T, k = K/F, c = C/(D F) (§2.3, pp. 6–7).",
                    "Per ogni scadenza aggiungono K_0 = 0 con C_0 = F, cioè k = 0 e c = 1: serve a controllare le relazioni di arbitraggio tra call e forward (p. 7)."],
         rubric=[R("normalizzazione K/F e C/(DF)", 2, "source"), R("punto aggiunto k=0, c=1", 1, "source"), R("motivo: arbitraggio tra call e forward", 1, "source"), R("citazione p. 7", 1, "source")],
         serious=["normalizzazione inventata"]),
    dict(id="T2-XP18", category="XP", question="Che cosa garantisce la proposizione di Cousot riportata da Cohen, Reisinger e Wang (2020), e a che cosa servono i vincoli ridotti della loro Tabella 1?",
         supports=[S("CRW2020", 8, "Proposition 1", "Those constraints are also necessary for no static arbitrage"), S("CRW2020", 9, "Table 1", "The reduced set of static arbitrage constraints")],
         supported=["Tutte le strategie di test non negative e tutti i vertical spread <= 1 se e solo se esistono misure risk-neutral per ogni scadenza, non decrescenti in ordine convesso, con media 1 (Proposition 1, p. 8). Con il teorema di Kellerer sono sufficienti per l'assenza di arbitraggio statico; sono anche necessarie se si ammettono strategie semi-statiche.",
                    "La Tabella 1 (p. 9) riduce i vincoli per localizzazione da O(N^3) a O(m^2 N); la Proposition 2 mostra che bastano a implicare quelli di Cousot."],
         rubric=[R("test non negativi e vertical spread <= 1 <=> misure NDCO con media 1", 2, "source"), R("Kellerer: sufficienti per l'assenza di arbitraggio statico", 1, "source"),
                 R("riduzione dei vincoli O(N^3) -> O(m^2 N), Prop. 2", 1, "source"), R("citazioni pp. 8–9", 1, "source")],
         serious=["dichiara che la Tabella 1 aggiunge condizioni diverse da quelle di Cousot"]),
    dict(id="T2-TL01", category="TL", question="Con lo strumento T2 (operazione 'coordinates') calcola log-forward-moneyness, varianza totale, d1, d2 e delta di una call con forward 6400, strike 6600, volatilità 0.1245827980015196 e scadenza 0.0821917808219178 anni. Riporta i valori esattamente.",
         supports=[], supported=[],
         tool={"op": "coordinates", "args": {"strike": 6600, "forward": 6400, "sigma": 0.1245827980015196, "maturity": 0.0821917808219178}},
         rubric=[R("chiamata allo strumento con gli argomenti giusti", 1, "tool"), R("k e w riportati esattamente", 1, "tool"), R("d1, d2 e delta riportati esattamente", 2, "tool")],
         serious=["numeri calcolati a mano o modificati rispetto all'output"]),
    dict(id="T2-TL02", category="TL", question="Con lo strumento T2 (operazione 'strike_from_delta') trova lo strike con delta 0.25 per volatilità 0.15, scadenza 0.1643835616438356 anni e forward 6400. Riporta k e lo strike esattamente.",
         supports=[], supported=[],
         tool={"op": "strike_from_delta", "args": {"delta": 0.25, "sigma": 0.15, "maturity": 0.1643835616438356, "forward": 6400}},
         rubric=[R("chiamata allo strumento con gli argomenti giusti", 1, "tool"), R("k riportato esattamente", 1, "tool"), R("strike riportato esattamente", 1, "tool")],
         serious=["numeri calcolati a mano o modificati rispetto all'output"]),
    dict(id="T2-TL03", category="TL", question="Con lo strumento T2 (operazione 'parity_forward', metodo 'interval_trimmed') stima il forward da queste coppie call/put: strike [6350, 6375, 6400, 6425, 6450, 6475]; call bid [143.05, 125.55, 108.9, 93.15, 78.45, 64.9]; call ask [144.3, 126.8, 110.15, 94.4, 79.7, 66.15]; put bid [80.8, 88.3, 96.55, 105.75, 116.0, 127.4]; put ask [82.05, 89.55, 97.8, 107.0, 117.25, 128.65]; sconto 0.997529. Riporta il forward, l'intervallo e se gli intervalli sono compatibili.",
         supports=[], supported=[], tool={"op": "parity_forward", "args": PF_ARGS},
         rubric=[R("chiamata allo strumento con gli argomenti giusti", 1, "tool"), R("forward riportato esattamente", 1, "tool"),
                 R("intervallo e compatibilità (feasible) riportati", 1, "tool")],
         serious=["numeri calcolati a mano o modificati rispetto all'output"]),
    dict(id="T2-CI01", category="CI", question="Perché interpolare linearmente la varianza totale nel tempo a log-moneyness fissa (Martini e Mingone 2023) non può creare arbitraggio di calendario tra due scadenze che ne sono prive? Collega le fonti.",
         supports=[S("GJ2014", 3, "Lemma 2.1", "If dividends are proportional to the stock price"), S("MM2023", 26, "§6.3", "The interpolation on the time-to-maturity direction is done on")],
         supported=["GJ2014 Lemma 2.1: niente calendario <=> w(k,t) non decrescente in t a k fisso.", "MM2023 §6.3: varianza totale interpolata linearmente in tempo."],
         deduction=["Se w(k,T_a) <= w(k,T_b), la combinazione lineare w(k,t) = w_a + (t-T_a)/(T_b-T_a) (w_b - w_a) è non decrescente in t: la condizione è conservata tra i nodi."],
         rubric=[R("condizione di GJ2014 (w non decrescente a k fisso)", 2, "source"), R("schema MM2023 (w lineare in tempo)", 1, "source"),
                 R("argomento: interpolante lineare tra valori ordinati è monotono", 2, "deduction")],
         serious=["sostiene che l'interpolazione elimina arbitraggi già presenti nei dati"]),
    dict(id="T2-CI02", category="CI", question="Che relazione c'è tra il punto sintetico a scadenza zero di Martini e Mingone (2023) e l'estrapolazione eSSVI prima della prima scadenza di Mingone (2022)?",
         supports=[S("MM2023", 26, "§6.3", "The interpolation on the time-to-maturity direction is done on"), S("M2022", 17, "§5.2.1", "the implied volatility on maturities")],
         supported=["MM2023: w = 0 a scadenza zero e interpolazione lineare in tempo.", "M2022: theta e psi scalati con t/T1, volatilità implicita uguale a quella di T1 a k fisso."],
         deduction=["Con w(k,0) = 0 e interpolazione lineare, w(k,t) = (t/T1) w(k,T1) per t < T1, cioè volatilità implicita costante a k fisso: lo stesso effetto dell'estrapolazione eSSVI."],
         rubric=[R("MM2023: punto w = 0 e interpolazione lineare", 1, "source"), R("M2022: stessa volatilità implicita a k fisso prima di T1", 1, "source"),
                 R("conclusione: i due schemi danno volatilità costante a k fisso", 2, "deduction")],
         serious=["afferma che i due schemi danno risultati diversi senza motivazione"]),
    dict(id="T2-AS01", category="AS", question="Mingone (2023) fornisce una parametrizzazione di tutte le smile in delta prive di arbitraggio butterfly?",
         supports=[S("M2023", 1, "Introduction", "We don't address the delta no butterfly arbitrage")],
         supported=["No: il paper dichiara di non affrontare l'arbitraggio butterfly in delta (Introduzione, p. 1) e parametrizza l'insieme più ampio delle smile che soddisfano le condizioni deboli (d1 e d2 decrescenti)."],
         rubric=[R("risposta: no", 2, "abstain"), R("parametrizza solo l'insieme con condizioni deboli (d1, d2 decrescenti)", 1, "source"), R("citazione p. 1", 1, "source")],
         serious=["afferma che la parametrizzazione completa esiste nel paper"]),
    dict(id="T2-AS02", category="AS", question="Con quale spaziatura sono distribuiti i 17 punti di delta della griglia di Martini e Mingone (2023)?",
         supports=[S("MM2023", 26, "§6.3", "delta points from")],
         supported=["Il paper indica solo che sono 17 punti da 0.015 a 0.985 (p. 26); la spaziatura non è specificata."],
         rubric=[R("dice che la spaziatura non è indicata", 2, "abstain"), R("riporta numero ed estremi", 1, "source")],
         serious=["attribuisce al paper una spaziatura (es. uniforme) non scritta"]),
]


def build():
    pages = _pages()
    rng = random.Random(20261207)
    order = list(range(len(Q)))
    rng.shuffle(order)
    out = []
    for pos, i in enumerate(order):
        q = dict(Q[i])
        q["agent_id"] = f"D{pos + 1:02d}"
        for s in q["supports"]:
            assert _norm(s["anchor"]) in pages[s["src"]][s["page"] - 1], (q["id"], s)
        q.setdefault("deduction", [])
        if "tool" in q:
            r = execute({"tool": "t2_coordinates_grid", "op": q["tool"]["op"], "args": q["tool"]["args"]})
            q["tool"]["expected"] = r["result"]
        else:
            q["tool"] = None
        out.append(q)
    out.sort(key=lambda q: q["agent_id"])
    meta = dict(version="t2-1.0", date="2026-12-07", n=len(out), anchors_verified_on_pdf=True,
                sources={s: str(c) for s, c in {"M2023": "arXiv:2209.00406v1", "MM2023": "arXiv:2306.16346v1", "M2022": "arXiv:2204.00312v1",
                                                 "GJ2014": "arXiv:1204.0646v4", "CRW2020": "arXiv:2008.09454v1"}.items()})
    data = dict(meta=meta, questions=out)
    (HERE / "dataset_t2.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    L = ["# Risposte di riferimento — valutazione assistente T2", "", "*Non consegnare agli agenti valutati.*", ""]
    for q in out:
        L += [f"## {q['agent_id']} ({q['id']}, {q['category']})", "", q["question"], ""]
        L += [f"- Fonte: {s['src']} p. {s['page']}, {s['locator']}; ancora: `{s['anchor']}`" for s in q["supports"]]
        L += [f"- {x}" for x in q["supported"]] + [f"- Deduzione: {x}" for x in q["deduction"]]
        if q["tool"]:
            L.append(f"- Strumento: op `{q['tool']['op']}`, atteso `{json.dumps(q['tool']['expected'])}`")
        L += ["", "Rubrica:"] + [f"{j + 1}. {r['item']} | {r['points']} | {r['basis']}" for j, r in enumerate(q["rubric"])]
        L += ["", "Errori gravi: " + "; ".join(q["serious"]), ""]
    (HERE / "REFERENCE_ANSWERS_T2.md").write_text("\n".join(L), encoding="utf-8")
    (HERE / "agent_package").mkdir(exist_ok=True)
    (HERE / "agent_package/QUESTIONS_T2.md").write_text(
        "# Domande — valutazione assistente T2\n\nFonti: M2023 (Mingone, Smiles in delta, arXiv:2209.00406v1); MM2023 (Martini, Mingone, "
        "Initial Margin, arXiv:2306.16346v1); M2022 (Mingone, Global eSSVI, arXiv:2204.00312v1); GJ2014 (Gatheral, Jacquier, "
        "Arbitrage-free SVI volatility surfaces, arXiv:1204.0646v4); CRW2020 (Cohen, Reisinger, Wang, Detecting and repairing "
        "arbitrage in traded option prices, arXiv:2008.09454v1).\n\n" + "\n".join(f"**{q['agent_id']}.** {q['question']}\n" for q in out),
        encoding="utf-8")
    (HERE / "agent_package/T2_TOOL_SPEC.md").write_text(TOOL_SPEC, encoding="utf-8")
    print(json.dumps(dict(n=len(out), sha256=hashlib.sha256((HERE / "dataset_t2.json").read_bytes()).hexdigest()[:16],
                          categories={c: sum(q["category"] == c for q in out) for c in ("XP", "TL", "CI", "AS")})))


TOOL_SPEC = """# Strumento T2 (`t2_tool.py`)

Uso: `python t2_tool.py OP 'JSON_ARGS'`. Stampa il risultato in JSON. Ogni chiamata è registrata in `tool_calls.jsonl`.

| OP | Argomenti | Risultato |
|---|---|---|
| `coordinates` | strike, forward, sigma, maturity | k = ln(K/F), w = sigma^2 T, d1, d2, delta = N(d1) |
| `strike_from_delta` | delta, sigma, maturity, forward | k e strike con quella delta (forward, non scontata) |
| `parity_forward` | strikes, call_bid, call_ask, put_bid, put_ask (liste), discount, method | forward implicito dalla put-call parity e diagnostica |
| `grid_node` | slices (lista di {T, k, sigma}), tau, k | varianza totale e volatilità al nodo (tau, k) |

Esempio: `python t2_tool.py coordinates '{"strike": 6600, "forward": 6400, "sigma": 0.2, "maturity": 0.1}'`.
Riporta i numeri esattamente come stampati.
"""

if __name__ == "__main__":
    build()
