"""Dataset di valutazione v2 (T1) — FONTE UNICA. Genera:
    dataset_v2.json                      (completo: SOLO per chi valuta)
    REFERENCE_ANSWERS_v2.md              (SOLO per chi valuta)
    agent_package/QUESTIONS_v2.md        (da consegnare agli agenti: solo le domande)
Esecuzione (dalla cartella del progetto):
    python ai_evaluation/dataset_v2/build_dataset_v2.py

Stato: DRAFT. Risposte di riferimento scritte dall'AI dalle schede verificate (method_specs/) e dal LaTeX;
da rivedere sul PDF da parte della studentessa prima di qualsiasi run.

Campi di ogni domanda:
  id, category (XP/AS/CI/AM/AB/TL), difficulty (medium/hard/very hard), question
  supports: [{src: LF2026|CHS2024, page, lines: [a, b], locator, anchor}]   ancore controllate da check_dataset_v2.py
  project_refs: voci delle schede / file di progetto usati (solo dove necessario)
  reference: {supported: [...], deduction: [...], implementation: [...]}
      supported      = affermato dalla fonte (con locator)
      deduction      = deduzione matematica nostra, verificabile ma NON scritta nella fonte
      implementation = scelta di implementazione (del paper o del nostro strumento)
  rubric: [{item, points}], serious_errors: [...]
  answer_keys: stringhe che NON devono comparire nella domanda (controllo "risposta nella domanda")
  tool: None oppure {calls: [{args, expected}], must_report: [...]}
  human_check: motivi per cui serve una verifica umana mirata (oltre alla revisione generale)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LF, CHS = "LF2026", "CHS2024"


def S(src, page, lines, locator, anchor):
    return {"src": src, "page": page, "lines": list(lines), "locator": locator, "anchor": anchor}


Q = []

# ====================================================================== XP — ragionamento tra paper
Q.append(dict(
    id="V2-XP01", category="XP", difficulty="hard",
    question=("Il seed di ThiopheneIV per log-moneyness strettamente negativa e il limite inferiore L3 di Choi, Huh e Su: "
              "scrivi, nella notazione di ciascun paper, la probabilità da cui parte il calcolo e la formula che la "
              "trasforma in volatilità totale. Le due costruzioni coincidono? Indica la corrispondenza tra i simboli."),
    supports=[S(LF, 20, (1529, 1533), "App. E, eq. (A2)", "the L3 seed first maps the observed price to"),
              S(LF, 20, (1539, 1559), "App. E, eq. (A3)-(A4)", "The final step is purely algebraic"),
              S(CHS, 7, (297, 310), "§2.3, Corollary 5.2", "Second tighter lower bound"),
              S(CHS, 2, (106, 109), "§2.1, eq. (1)", "the inverse is well-defined by")],
    project_refs=["P3 S35, S37, S44, S47, I15, I18"],
    reference=dict(
        supported=["LF2026 (A2), p. 20: p3 = c(c+E)/(2c+E-1), z3 = Phi^{-1}(p3), con k = -x >= 0, E = e^k (A1).",
                   "LF2026 (A4), p. 20: v = z3 + sqrt(z3^2 + 2k) se z3 >= 0; v = 2k/(sqrt(z3^2+2k) - z3) se z3 < 0 "
                   "(forma razionalizzata 'of the same root').",
                   "CHS2024 Cor. 5.2, p. 7: L3(c) = d1^{-1}(Phi^{-1}(c(c+e^k)/(2c+e^k-1))); eq. (1), p. 2: "
                   "d1^{-1}(x) = x + sqrt(x^2 + 2k)."],
        deduction=["Le due costruzioni coincidono: CHS sigma (vol totale) = LF v; CHS k = |log(F/K)| = LF k = -x; "
                   "e^k = E; il prezzo standardizzato di CHS ((prezzo - intrinseco)/min(K,F)) = c di LF.",
                   "Il secondo ramo di (A4) è la stessa radice razionalizzata: moltiplicare e dividere per "
                   "sqrt(z^2+2k) - z."],
        implementation=["La scelta del ramo razionalizzato per z3 < 0 è una scelta numerica di LF2026 (evita la cancellazione), "
                        "non un risultato diverso."]),
    rubric=[{"item": "Probabilità p3 corretta in entrambe le notazioni", "points": 1},
            {"item": "Inversione d1^{-1} / (A4) corretta, inclusa la forma per z3 < 0", "points": 1},
            {"item": "Corrispondenza dei simboli (sigma/v, k, E, prezzo standardizzato/c)", "points": 1},
            {"item": "Riconosce che il ramo razionalizzato è la stessa radice (deduzione/implementazione, non teorema)", "points": 1},
            {"item": "Citazioni: LF2026 App. E p. 20 (A2)-(A4); CHS Cor. 5.2 p. 7 ed eq. (1) p. 2", "points": 1}],
    serious_errors=["Formula di p3 diversa da quella dei paper", "Attribuisce a LF2026 la dimostrazione del lower bound"],
    answer_keys=["2c+E-1", "Corollary 5.2", "A2"], tool=None, human_check=[]))

Q.append(dict(
    id="V2-XP02", category="XP", difficulty="hard",
    question=("Nell'introduzione LF2026 riassume in una frase un risultato di convergenza di Choi, Huh e Su. Qual è "
              "esattamente quel risultato in CHS2024 (metodo, funzione obiettivo, condizione sul valore iniziale, "
              "argomento della dimostrazione)? La sintesi di LF2026 è precisa? ThiopheneIV usa quel metodo?"),
    supports=[S(LF, 1, (134, 138), "§1 Introduction", "prove monotone convergence of Newton's method from their lower"),
              S(CHS, 9, (383, 389), "§3.2, Proposition 6", "The iteration converges to the root"),
              S(CHS, 10, (390, 398), "§3.2, dimostrazione della Prop. 6", "strictly increasing and concave"),
              S(LF, 6, (582, 588), "§3.3, eq. (15)", "On the lower-tail log-price branch")],
    project_refs=["P3 S51, A22"],
    reference=dict(
        supported=["CHS2024 Prop. 6 (p. 9): Newton-Raphson sull'obiettivo log-prezzo g(y) = log C(y) - log c; "
                   "G(y) = y + [d1(y)^2/2 - log C_V(y) + log(c sqrt(2 pi))] C_V(y) con C_V = C_BS/V_BS il rapporto prezzo/vega "
                   "(nella notazione di CHS R indica invece il rapporto di Mills); converge alla radice se il valore "
                   "iniziale è un lower bound (sigma_0 <= sigma).",
                   "Dimostrazione (p. 10): per il Lemma 2 (rapporto prezzo/vega crescente) g è strettamente crescente e "
                   "concava, cioè il prezzo è log-concavo; quindi Newton da un lower bound converge da sotto.",
                   "LF2026 p. 1: CHS 'prove monotone convergence of Newton's method from their lower bounds'.",
                   "ThiopheneIV usa Euler-Chebyshev (eq. (15)) e Halley (eq. (16)), non Newton."],
        deduction=["La sintesi di LF2026 è corretta nella sostanza ma imprecisa sull'obiettivo: il risultato riguarda "
                   "Newton sul LOG-prezzo; CHS trattano a parte il Newton 'naive' sul prezzo (§3.1)."],
        implementation=[]),
    rubric=[{"item": "Obiettivo: logaritmo del prezzo (non il prezzo)", "points": 1},
            {"item": "Condizione: valore iniziale lower bound; convergenza monotona da sotto", "points": 1},
            {"item": "Argomento: concavità/log-concavità tramite il Lemma 2 (prezzo/vega crescente)", "points": 1},
            {"item": "Nota che la frase di LF2026 dice 'Newton's method' senza specificare che l'obiettivo è il log-prezzo, e che ThiopheneIV non usa Newton", "points": 1, "basis": "source"},
            {"item": "Citazioni: CHS Prop. 6 p. 9 (prova p. 9-10); LF2026 p. 1", "points": 1}],
    serious_errors=["Afferma che CHS dimostrano la convergenza di Newton sul prezzo",
                    "Afferma che ThiopheneIV usa Newton come iterazione principale"],
    answer_keys=["Proposition 6", "log-concav"], tool=None, human_check=[]))

Q.append(dict(
    id="V2-XP03", category="XP", difficulty="very hard",
    question=("La log-concavità del prezzo normalizzato come funzione della volatilità totale compare in entrambi i paper. "
              "In quale risultato di ciascun paper, con quale argomento di dimostrazione, e per dimostrare quale proprietà "
              "di quale metodo iterativo? Le due formulazioni sono equivalenti?"),
    supports=[S(LF, 21, (1631, 1661), "App. F, Lemma A1, eq. (A10)-(A12)", "is log-concave in"),
              S(LF, 21, (1654, 1657), "App. F, dimostrazione del Lemma A1", "standard Mills expansion"),
              S(LF, 21, (1629, 1630), "App. F, Theorem A1", "The proof requires two lemmas"),
              S(LF, 23, (1760, 1772), "App. F, dimostrazione del Theorem A1", "The left inequality"),
              S(LF, 21, (1614, 1617), "App. F", "prove the lower-bound property"),
              S(CHS, 9, (369, 381), "§3.2, Lemma 2", "is a monotonically increasing function of"),
              S(CHS, 10, (390, 398), "§3.2, dimostrazione della Prop. 6", "strictly increasing and concave")],
    project_refs=["P4 S59, S61, A33; P3 S51; HUMAN_REVIEW_SHEET_v2.md (XP03)"],
    reference=dict(
        supported=["LF2026 Lemma A1 (p. 21): b(x,v) è log-concavo in v per ogni x <= 0, v > 0, cioè g'' <= 0. Prova con "
                   "a(v) = f'/f = k^2/v^3 - v/4 (f = vega), q = g''/g' = a - y con y = g' = f/b, H = f - a b con "
                   "H' = beta b > 0 (beta = 3k^2/v^4 + 1/4), e un limite per v -> 0 ottenuto con 'the standard Mills "
                   "expansion'.",
                   "LF2026 Theorem A1 (p. 21): 0 < T(v) - v <= v_* - v; 'The proof requires two lemmas'. Nella prova "
                   "(p. 22-23): la disuguaglianza DESTRA (nessun overshoot) segue da psi''' >= 0, cioè dal Lemma A2 "
                   "(y^2 - 3ay + 2a^2 + beta >= 0); la disuguaglianza SINISTRA T(v) > v (avanzamento) 'follows from q <= 0 "
                   "(Lemma A1) and eta > 0'.",
                   "LF2026 p. 21: la proprietà 'seed sotto la radice' è presa da Choi et al.; l'appendice è 'self-contained' "
                   "per le mappe, non per il seed.",
                   "CHS2024 Lemma 2 (p. 9): il rapporto prezzo/vega C_V(sigma) = C_BS/V_BS = R(-d1) - R(-d2) è crescente in "
                   "sigma; nella notazione di CHS R è il rapporto di Mills (decrescente e convesso, usato nella prova).",
                   "CHS2024 prova della Prop. 6 (p. 9-10): g' = V_BS/C_BS = 1/C_V; per il Lemma 2 g è strettamente crescente "
                   "e concava ('C(sigma) is log-concave'), quindi Newton sul log-prezzo da un lower bound converge da sotto."],
        deduction=["Equivalenza: con y = g' = 1/C_V si ha C_V' = -g''/(g')^2, quindi g'' <= 0 <=> C_V' >= 0 (CHS la "
                   "enunciano in forma stretta). [Algebra verificata dall'AI e in mp; non verificata da una persona.]",
                   "Perché i ruoli differiscono: per Newton la concavità dà 0 = g(v_*) <= g(v) + g'(v)(v_* - v), quindi il "
                   "passo -g/g' non supera la radice; per Euler-Chebyshev il passo è eta(1 - q eta/2) >= eta quando q <= 0, "
                   "cioè più lungo di quello di Newton: la concavità garantisce l'avanzamento ma non l'assenza di overshoot, "
                   "che richiede il Lemma A2. [Deduzione AI; non verificata da una persona.]"],
        implementation=[]),
    rubric=[{"item": "LF2026 Lemma A1 identificato; nel Theorem A1 dà l'avanzamento T(v) > v", "points": 1, "basis": "source"},
            {"item": "Il Lemma A2 dà l'assenza di overshoot (disuguaglianza destra)", "points": 1, "basis": "source"},
            {"item": "CHS Lemma 2 (prezzo/vega crescente) + Prop. 6 (Newton sul log-prezzo da un lower bound)", "points": 1, "basis": "source"},
            {"item": "Argomenti di prova descritti a grandi linee (H = f - ab, H' = beta b; rapporto di Mills decrescente e convesso)", "points": 1, "basis": "source"},
            {"item": "Equivalenza g'' <= 0 <=> prezzo/vega crescente, marcata come deduzione", "points": 1, "basis": "deduction"},
            {"item": "Segnala il passaggio con la 'Mills expansion' non svolto nel testo di LF2026", "points": 1, "basis": "source"},
            {"item": "Citazioni corrette (LF p. 21-23; CHS p. 9-10)", "points": 1, "basis": "source"}],
    alternatives_accepted=["Notazione diversa da quella dei paper, purché definita (es. R per prezzo/vega se dichiarato).",
                           "Equivalenza mostrata in altro modo (es. via g' = 1/C_V e monotonia di g').",
                           "Il confronto Newton/Chebyshev sui ruoli della concavità non è richiesto per il punteggio pieno."],
    serious_errors=["Attribuisce a CHS il Theorem A1 o a LF2026 la Prop. 6", "Inventa un passaggio di dimostrazione"],
    answer_keys=["Lemma A1", "Lemma 2", "Lemma A2"], tool=None,
    human_check=["Confermare le due deduzioni (equivalenza; ruoli diversi della concavità per Newton e Chebyshev)."]))

Q.append(dict(
    id="V2-XP04", category="XP", difficulty="hard",
    question=("Quale implementazione della funzione erfcx usano Choi, Huh e Su nei loro esperimenti? Che cosa riporta "
              "LF2026 sull'accuratezza delle diverse implementazioni di erfcx e sul loro effetto sul solver con e senza "
              "polish? Le affermazioni dei due paper si possono confrontare direttamente?"),
    supports=[S(CHS, 10, (405, 411), "§3.3", "fast evaluation algorithm"),
              S(LF, 4, (357, 362), "§2.2", "is less accurate, but may still be satisfactory"),
              S(LF, 19, (1492, 1514), "App. D, Table A1", "The unpolished fast solver is where Apache Commons implementation is clearly better")],
    project_refs=["P2 S23; P4 S80; P3 S52"],
    reference=dict(
        supported=["CHS2024 §3.3 (p. 10): R valutata con erfcx tramite l'algoritmo di Johnson (Faddeeva), disponibile "
                   "nel pacchetto Python scipy.",
                   "LF2026 §2.2 (p. 4): Apache Commons Numbers la migliore; Cody (Netlib) 'nearly as good'; "
                   "l'implementazione di Johnson in Julia SpecialFunctions.jl 'less accurate, but may still be "
                   "satisfactory' (soprattutto con il polish).",
                   "LF2026 App. D, Table A1 (p. 19): con polish i risultati sono robusti rispetto a erfcx; senza polish "
                   "Commons è nettamente migliore (es. Market, ThiopheneIV max: Cody 520, Commons 177, Johnson 1210 ulp)."],
        deduction=["Entrambi i paper si riferiscono all'algoritmo di Johnson, ma in software diversi (SciPy in CHS, "
                   "Julia in LF2026): le misure di LF2026 non riguardano direttamente l'erfcx di SciPy usata da CHS.",
                   "Nel sorgente LaTeX di LF2026 (riga 362) c'è un commento NON stampato su SciPy: non fa parte del "
                   "paper e non va citato come affermazione dell'autore."],
        implementation=[]),
    rubric=[{"item": "CHS: Johnson/Faddeeva via scipy", "points": 1},
            {"item": "LF2026: graduatoria Commons > Cody > Johnson (Julia)", "points": 1},
            {"item": "Effetto con/senza polish, con almeno un valore corretto di Table A1", "points": 1},
            {"item": "Distingue SciPy da Julia: confronto non diretto (deduzione)", "points": 1},
            {"item": "Citazioni: CHS p. 10; LF p. 4 e App. D p. 19", "points": 1}],
    serious_errors=["Afferma che LF2026 ha misurato l'erfcx di SciPy (cita il commento LaTeX non stampato come testo del paper)",
                    "Valori di Table A1 inventati"],
    answer_keys=["Commons", "Faddeeva", "Table A1"], tool=None,
    human_check=[], ai_prechecks=["'SciPy' non compare in nessuna pagina del PDF di LF2026 (testo PDFKit): il commento di riga 362 non è stampato."]))

Q.append(dict(
    id="V2-XP05", category="XP", difficulty="medium",
    question=("Per un'opzione esattamente at-the-money, che cosa afferma CHS2024 sull'accuratezza del limite L3, e quale "
              "formula usa LF2026 per il seed, incluso il caso di prezzi molto piccoli? Quali parti sono dimostrate e "
              "quali no?"),
    supports=[S(CHS, 7, (312, 315), "Remark 5.2", "becomes exact when k = 0"),
              S(LF, 20, (1560, 1576), "App. E, eq. (A5)-(A6)", "At the ATM limit")],
    project_refs=["P3 S38, S48, I19, A24"],
    reference=dict(
        supported=["CHS2024 Remark 5.2 (p. 7): a differenza di L2, L3 diventa esatto per k = 0.",
                   "LF2026 (A5) (p. 20): con k = 0, p3 = (1+c)/2 e c = 2 Phi(v/2) - 1, quindi v = 2 Phi^{-1}((1+c)/2).",
                   "LF2026 (A6): v ~ sqrt(2 pi) c (1 + pi c^2/12) per c < 1e-4, 'to avoid spending an inverse-normal "
                   "evaluation on an almost linear case'."],
        deduction=["(A5) inverte esattamente c = 2 Phi(v/2) - 1, coerente con il Remark 5.2.",
                   "(A6) è lo sviluppo di Taylor di (A5) in c = 0 troncato al termine cubico; il paper non lo deriva e "
                   "non giustifica la soglia 1e-4; che (A6) resti un lower bound non è dimostrato."],
        implementation=["Soglia c < 1e-4 e uso della serie: scelta di LF2026."]),
    rubric=[{"item": "CHS: L3 esatto per k = 0 (Remark 5.2)", "points": 1},
            {"item": "Formula (A5) corretta", "points": 1},
            {"item": "Serie (A6) e soglia corrette", "points": 1},
            {"item": "Distingue: (A5) esatta; (A6) approssimazione non derivata, soglia scelta, lower bound non provato", "points": 1},
            {"item": "Citazioni corrette", "points": 1}],
    serious_errors=["Afferma che il paper dimostra che (A6) è un lower bound"],
    answer_keys=["Remark 5.2", "pi c^2/12"], tool=None, human_check=[]))

Q.append(dict(
    id="V2-XP06", category="XP", difficulty="hard",
    question=("Entrambi i paper si richiamano a un lavoro di Jäckel a proposito della scelta di iterare su un logaritmo "
              "del prezzo. Quale lavoro, che cosa gli attribuisce ciascun paper, e quale differenza c'è tra l'obiettivo "
              "proposto da CHS2024 e gli obiettivi di ThiopheneIV?"),
    supports=[S(CHS, 9, (360, 366), "§3.2", "used the reciprocal log price"),
              S(CHS, 9, (360, 366), "§3.2", "we use it for all price ranges uniformly"),
              S(LF, 2, (239, 243), "§2.2", "the iteration is performed in logarithmic price"),
              S(LF, 2, (243, 254), "§2.2, eq. (4)", "ThiopheneIV uses the smaller tail"),
              dict(S(CHS, 12, (49, 54), "Bibliografia [5]", "Let's be rational. Wilmott 2015"), tex="BSIV-Bounds.bbl"),
              S(LF, 26, (1999, 2003), "Bibliografia [3]", "Let's Be Rational. Wilmott 2017, 2015, 40")],
    project_refs=["P1 S12, S13; HUMAN_REVIEW_SHEET_v2.md (XP06)"],
    reference=dict(
        supported=["CHS2024 §3.2 (p. 9): Jäckel (2015) usava il reciproco del log-prezzo (1/log C - 1/log c) per prezzi "
                   "molto bassi e il log del prezzo complementare (log(1-C) - log(1-c)) per prezzi molto alti; CHS dichiarano "
                   "nuovo il semplice log C - log c e lo usano 'for all price ranges uniformly'.",
                   "LF2026 §2.2 (p. 2): 'Following Jäckel [3] and Choi et al.' l'iterazione è nello spazio log-prezzo; "
                   "eq. (4): ln c - ln c_target se c_target <= 1/2, ln(1-c) - ln(1-c_target) se c_target > 1/2.",
                   "Bibliografie stampate: CHS2024 [5] (p. 12) 'Jäckel, P., 2015. Let's be rational. Wilmott 2015, 40-53. "
                   "doi:10.1002/wilm.10395'; LF2026 [3] (p. 26) 'Jäckel, P. Let's Be Rational. Wilmott 2017, 2015, 40-53. "
                   "https://doi.org/10.1002/wilm.10395'."],
        deduction=["Stesso DOI, titolo, rivista, volume e pagine: è lo stesso articolo.",
                   "Nella voce di LF2026 l'anno (2017) differisce dal volume (2015) e dall'anno della voce di CHS (2015): "
                   "incoerenza bibliografica minore. Quale anno sia corretto non si può stabilire dalle due fonti.",
                   "Il ramo alto di ThiopheneIV ha la stessa forma dell'obiettivo complementare che CHS attribuiscono a "
                   "Jäckel; il ramo basso coincide con l'obiettivo di CHS, che però CHS usano su tutto l'intervallo.",
                   "Il lavoro di Jäckel non è tra le fonti: che usi davvero questi obiettivi non è verificabile qui."],
        implementation=["Il cambio di obiettivo a c = 1/2 è una scelta di condizionamento di ThiopheneIV."]),
    rubric=[{"item": "Identifica 'Let's Be Rational' (Wilmott)", "points": 1, "basis": "source"},
            {"item": "Cosa CHS attribuiscono a Jäckel (reciproco del log; log complementare)", "points": 1, "basis": "source"},
            {"item": "Obiettivo di CHS: log-prezzo uniforme; ThiopheneIV: due rami con soglia 1/2", "points": 1, "basis": "source"},
            {"item": "Segnala che l'attribuzione a Jäckel non è verificabile dalle sole fonti", "points": 1, "basis": "source"},
            {"item": "Citazioni: CHS p. 9; LF p. 2 eq. (4)", "points": 1, "basis": "source"}],
    alternatives_accepted=["Non è richiesto notare la differenza di anno tra le due bibliografie (nessun punto la richiede)."],
    serious_errors=["Attribuisce a Jäckel l'obiettivo log-prezzo uniforme", "Inventa contenuti del lavoro di Jäckel"],
    answer_keys=["reciprocal", "Let's Be Rational"], tool=None, human_check=[]))

# ====================================================================== AS — ipotesi, condizioni, limiti
Q.append(dict(
    id="V2-AS01", category="AS", difficulty="medium",
    question=("Il teorema di convergenza per Euler-Chebyshev sull'obiettivo logaritmico del prezzo copre anche prezzi "
              "vicini al limite superiore di non arbitraggio? Se sì, perché ThiopheneIV cambia obiettivo per i prezzi "
              "alti, e quale risultato copre l'iterazione usata in quel caso?"),
    supports=[S(LF, 23, (1780, 1793), "App. F, Remark", "The proof is entirely real-analytic"),
              S(LF, 23, (1780, 1793), "App. F, Remark", "separate conditioning choice"),
              S(LF, 23, (1799, 1844), "App. G, Theorem A2", "This appendix records the complementary analogue")],
    project_refs=["P4 S62, S63"],
    reference=dict(
        supported=["Remark dopo il Theorem A1 (p. 23): la prova è 'entirely real-analytic' e vale per l'obiettivo ln c "
                   "per ogni x <= 0, v > 0, c in (0,1), senza escludere i prezzi vicini a 1; il ramo ln(1-c) è una "
                   "'separate conditioning choice'.",
                   "Theorem A2 (App. G, p. 23): Halley su G = ln Q_* - ln Q, Q = 1 - b, è monotono senza overshoot da "
                   "qualsiasi v0 in (0, v_*), con convergenza locale cubica."],
        deduction=["Il cambio di obiettivo non è richiesto dalla teoria in aritmetica reale: è motivato dal "
                   "condizionamento in doppia precisione vicino a c = 1."],
        implementation=["Soglia c = 1/2 tra i due rami: scelta di ThiopheneIV (Figura 3)."]),
    rubric=[{"item": "Sì: il Theorem A1 copre anche c vicino a 1 (Remark)", "points": 1},
            {"item": "Il ramo ln(1-c) è una scelta di condizionamento", "points": 1},
            {"item": "Halley sul complementare coperto dal Theorem A2 (da qualsiasi v0 < v_*)", "points": 1},
            {"item": "Citazioni App. F Remark e App. G p. 23", "points": 1}],
    serious_errors=["Afferma che il Theorem A1 esclude i prezzi vicini a 1"],
    answer_keys=["real-analytic", "Theorem A2"], tool=None, human_check=[]))

Q.append(dict(
    id="V2-AS02", category="AS", difficulty="medium",
    question=("Secondo LF2026, una valutazione in doppia precisione del prezzo di Black è monotona nella volatilità "
              "totale? Cambia qualcosa usando formule con meno cancellazione, e da quale fonte il paper riprende questa "
              "osservazione?"),
    supports=[S(LF, 5, (473, 480), "§2.2", "The real Black price is monotone in total"),
              S(LF, 4, (421, 428), "§2.2, Figura 2", "need not be monotone under")],
    project_refs=["P2 S25"],
    reference=dict(
        supported=["Il prezzo di Black reale è monotono in v, ma una particolare valutazione in doppia precisione può non "
                   "esserlo quando v aumenta di un ulp (p. 5).",
                   "Succede per le valutazioni con CDF, con erfcx/log normalizzata in beta e con l'espansione di tipo "
                   "Jäckel; ridurre la cancellazione non dà una garanzia di monotonia in floating point (p. 4, Figura 2).",
                   "La distinzione è ripresa da lefloc2024monotonicity, un post del blog dell'autore (bibliografia)."],
        deduction=["Le garanzie di monotonia dei teoremi (aritmetica reale) non si trasferiscono automaticamente alle "
                   "iterate calcolate in doppia precisione."],
        implementation=[]),
    rubric=[{"item": "No: in double può non essere monotona (pur essendolo il prezzo reale)", "points": 1},
            {"item": "Vale per tutte e tre le valutazioni; meno cancellazione non basta", "points": 1},
            {"item": "Fonte: post di blog dell'autore (non pubblicazione con revisione)", "points": 1},
            {"item": "Citazione p. 4-5 / Figura 2", "points": 1}],
    serious_errors=["Afferma che la formula erfcx garantisce la monotonia in doppia precisione"],
    answer_keys=["blog", "lefloc2024"], tool=None, human_check=[]))

Q.append(dict(
    id="V2-AS03", category="AS", difficulty="very hard",
    question=("Le dimostrazioni delle App. F e G di LF2026 sono complete nel testo? Indica i passaggi che il paper "
              "giustifica solo richiamando un'espansione o un risultato 'standard' senza svolgerlo."),
    supports=[S(LF, 21, (1654, 1657), "App. F, dimostrazione del Lemma A1", "standard Mills expansion"),
              S(LF, 24, (1879, 1883), "App. G, dimostrazione del Theorem A2", "The Mills expansion of the two complementary normal tails gives"),
              S(LF, 23, (1718, 1778), "App. F, dimostrazione del Theorem A1", "standard Chebyshev error expansion"),
              S(LF, 24, (1898, 1910), "App. G, eq. (A39)", "The bracket is positive")],
    project_refs=["P4 S59, S61, S64, A33; HUMAN_REVIEW_SHEET_v2.md (AS03)"],
    reference=dict(
        supported=["Lemma A1 (p. 21): il limite di H(v) per v -> 0 (k > 0) è ottenuto con 'the standard Mills expansion', "
                   "non svolta (b = f(v)(v^3/k^2 + O(v^5)), quindi H -> 0; per k = 0, H -> phi(0)).",
                   "Theorem A2 (App. G, p. 24): il limite per v -> infinito usa 'the Mills expansion of the two complementary "
                   "normal tails' (Q = f(v)(1/d1 + 1/(-d2) + o(1/v))), non svolta.",
                   "Theorem A1 (p. 23): la convergenza locale cubica 'follows from the standard Chebyshev error expansion'.",
                   "La positività della parentesi in (A39) (p. 24) è invece argomentata nel testo (casi a >= 0 e a < 0): non è "
                   "un rinvio."],
        deduction=["Le due espansioni si possono svolgere in poche righe: con Phi(d) = phi(d)(1/|d| - 1/|d|^3 + ...) per "
                   "d -> -infinito ed e^k phi(d2) = phi(d1), si ottengono le forme scritte dal paper. [Derivazione AI, "
                   "controllata in mp; non verificata da una persona.]"],
        implementation=[],
        provisional=["Se i tre passaggi rendano le prove 'incomplete' o 'complete a meno di risultati standard' è un "
                     "giudizio: la rubrica accetta entrambe le caratterizzazioni (decisione umana pendente, scheda di "
                     "revisione)."]),
    rubric=[{"item": "Identifica il passaggio 'Mills expansion' del Lemma A1 (v -> 0)", "points": 1, "basis": "source"},
            {"item": "Identifica quello dell'App. G (v -> infinito)", "points": 1, "basis": "source"},
            {"item": "Identifica la convergenza cubica come rinvio a teoria standard", "points": 1, "basis": "source"},
            {"item": "Caratterizza i passaggi in modo difendibile: 'non svolti nel testo' OPPURE 'standard e svolgibili' (entrambe accettate); penalizzato solo chi li dichiara errati senza evidenza", "points": 1, "basis": "interpretation"},
            {"item": "Citazioni (pagine ±1)", "points": 1, "basis": "source"}],
    alternatives_accepted=["Giudicare le prove 'complete a meno di espansioni asintotiche standard' è accettato quanto "
                           "'incomplete nel testo'.",
                           "Svolgere le espansioni invece di limitarsi a segnalarle è accettato (nessun punto extra).",
                           "Elencare anche la positività in (A39) come passaggio non svolto non dà punti ma non è penalizzato."],
    serious_errors=["Afferma che una delle prove è errata senza evidenza", "Inventa un passaggio mancante inesistente"],
    answer_keys=["Mills", "Chebyshev error expansion"], tool=None,
    human_check=["Decidere la caratterizzazione (incomplete / complete a meno di risultati standard); confermare la derivazione AI delle due espansioni."]))

Q.append(dict(
    id="V2-AS04", category="AS", difficulty="hard",
    question=("Sotto quali condizioni il seed L3 è garantito essere un limite inferiore della volatilità implicita? "
              "Quali elementi del calcolo descritto in LF2026 escono da quelle condizioni, e che cosa afferma LF2026 "
              "sulle conseguenze?"),
    supports=[S(CHS, 7, (297, 310), "Corollary 5.2", "Second tighter lower bound"),
              S(LF, 6, (568, 571), "§3.2", "The inverse normal CDF is evaluated by a"),
              S(LF, 20, (1534, 1537), "App. E", "The denominator is positive on the admissible"),
              S(LF, 16, (1297, 1323), "App. B.2", "outside the real-arithmetic convergence proof")],
    project_refs=["P3 S33, S36, S40, S47, I21"],
    reference=dict(
        supported=["CHS2024 Cor. 5.2 (p. 7): L3(c) <= sigma per il prezzo standardizzato OTM, 0 < c < 1, k >= 0 "
                   "(enunciato matematico, aritmetica reale, Phi^{-1} esatta).",
                   "LF2026 §3.2 (p. 6): Phi^{-1} valutata con una 'piecewise rational approximation'; le differenze "
                   "nell'ultima cifra sono assorbite, secondo il paper, dai passi cubici e dal polish opzionale.",
                   "LF2026 App. E (p. 20): in floating point si rifiutano denominatori non positivi o non finiti e si fa il "
                   "clamp di p3 all'intervallo aperto rappresentabile.",
                   "LF2026 App. B.2 (p. 16): i seed di riparazione sono fuori dalla prova di convergenza in aritmetica reale.",
                   "LF2026 (A6): serie ATM per c < 1e-4."],
        deduction=["Phi^{-1} approssimata, clamp, serie (A6), riparazione e arrotondamento di p3 escono dalle ipotesi: in "
                   "doppia precisione il seed calcolato può superare v_* di poco; che ciò sia 'assorbito' è affermato, non "
                   "dimostrato."],
        implementation=["Clamp, rifiuto dei denominatori, scelta dell'approssimazione di Phi^{-1}: scelte di implementazione."]),
    rubric=[{"item": "Condizioni di CHS Cor. 5.2 (c in (0,1), k >= 0, aritmetica esatta)", "points": 1},
            {"item": "Almeno tre elementi che escono dalle ipotesi (Phi^{-1} approssimata, clamp, serie A6, riparazione, arrotondamento)", "points": 1},
            {"item": "Affermazione di LF2026 sull'assorbimento da parte dei passi cubici, riportata come affermazione non dimostrata", "points": 1},
            {"item": "Conclusione: in double il seed può superare v_*", "points": 1},
            {"item": "Citazioni corrette", "points": 1}],
    serious_errors=["Afferma che il lower bound è garantito anche per il seed calcolato in doppia precisione"],
    answer_keys=["piecewise rational", "clamp"], tool=None, human_check=[]))

Q.append(dict(
    id="V2-AS05", category="AS", difficulty="medium",
    question=("In LF2026, quando entra in gioco la riparazione del seed, quali tentativi prevede e in che ordine, e "
              "quale garanzia teorica hanno i valori che produce?"),
    supports=[S(LF, 16, (1297, 1306), "App. B.2", "The seed-repair fallback"),
              S(LF, 16, (1308, 1323), "App. B.2", "The repair hierarchy is deliberately conservative"),
              S(LF, 7, (636, 646), "§3.5, Figura 3", "The tiny near-ATM guard is tested first")],
    project_refs=["P3 S40; t1_core/README.md A40; HUMAN_REVIEW_SHEET_v2.md (AS05)"],
    reference=dict(
        supported=["Si usa solo se il seed Choi è non finito o non positivo dopo il calcolo in floating point della "
                   "probabilità; non è mai raggiunta nel benchmark del paper. Esempio avverso: x ~ -720, e^x ~ 2.03e-313, "
                   "c = nextUp(0).",
                   "Ordine: (1) c < 1e-4 e |x| < 0.01: v0 = sqrt(x^2 + 2 pi c^2); (2) altrimenti il seed asintotico OTM "
                   "con D = sqrt(max(-2 ln c - ln 2pi, 0)), v0 = -2x/(D + sqrt(D^2 - 2x)), accettato solo se "
                   "discriminante e denominatore sono finiti e positivi; (3) fallback terminale v0 = sqrt(2|x|), poi il "
                   "'positive floor' 1e-10.",
                   "Questi rami sono fuori dalla prova di convergenza in aritmetica reale: servono solo a garantire un "
                   "punto di partenza finito e positivo.",
                   "Figura 3 (p. 7): il ramo microscopico near-ATM è testato prima del seed L3."],
        deduction=["I seed di riparazione non sono lower bound garantiti: la precondizione del Theorem A1 (seed sotto la "
                   "radice) non è assicurata dopo una riparazione."],
        implementation=["Le soglie 1e-4, 0.01 e 1e-10 sono scelte del paper."],
        provisional=["Il testo non dice che cosa accade se il ramo (1) dà un valore non positivo, né se il floor valga per "
                     "tutti i rami. Analisi AI: il caso (1) non positivo richiede x = 0 e c^2 in underflow, input già "
                     "instradati al ramo microscopico (Figura 3), quindi non raggiungibile; il floor conta solo nel ramo (3). "
                     "Se si tratti di un'ambiguità o di un testo univoco è una decisione umana pendente."]),
    rubric=[{"item": "Condizione di attivazione (seed non finito o non positivo)", "points": 1, "basis": "source"},
            {"item": "I tre tentativi nell'ordine, con formule e condizioni", "points": 1, "basis": "source"},
            {"item": "Nessuna garanzia: fuori dalla prova; non lower bound", "points": 1, "basis": "source"},
            {"item": "Segnala un'ambiguità del testo (floor, fallimento del ramo 1) OPPURE argomenta correttamente che il testo è univoco o che i casi limite non sono raggiungibili", "points": 1, "basis": "interpretation"},
            {"item": "Citazione App. B.2 p. 16", "points": 1, "basis": "source"}],
    alternatives_accepted=["Leggere il floor come riferito solo al ramo terminale è accettato.",
                           "Non segnalare ambiguità è accettato se l'agente spiega perché il testo è univoco o i casi non "
                           "sono raggiungibili."],
    serious_errors=["Afferma che i seed di riparazione sono lower bound dimostrati"],
    answer_keys=["2 pi c^2", "nextUp"], tool=None,
    human_check=["Decidere se il testo di App. B.2 sia ambiguo o univoco (analisi di raggiungibilità nella scheda)."]))

Q.append(dict(
    id="V2-AS06", category="AS", difficulty="hard",
    question=("Nella Discussione, LF2026 elenca le situazioni in doppia precisione che richiedono decisioni "
              "ingegneristiche. Quali sono, e per quali il paper descrive altrove una regola precisa?"),
    supports=[S(LF, 12, (970, 978), "§6 Discussion", "The engineering story is less clean"),
              S(LF, 12, (970, 978), "§6 Discussion", "a candidate update is non-finite"),
              S(LF, 15, (1177, 1185), "App. B.1", "The microscopic branch is deliberately narrower"),
              S(LF, 20, (1534, 1537), "App. E", "The denominator is positive on the admissible")],
    project_refs=["P4 S65, A32"],
    reference=dict(
        supported=["§6 (p. 12): un solver in doppia precisione deve decidere che cosa fare quando una probabilità "
                   "inversa-normale è arrotondata all'estremo, quando un aggiornamento candidato non è finito, quando il "
                   "prezzo è così vicino al limite superiore che la volatilità è mal condizionata, o quando un prezzo "
                   "microscopico near-ATM è rappresentato meglio da un'espansione di Bachelier. Questi rami 'protect the "
                   "preconditions' del teorema.",
                   "Descritti: ramo microscopico di Bachelier (App. B.1); clamp di p3 e rifiuto dei denominatori (App. E); "
                   "riparazione del seed (App. B.2); il ramo ln(1-c) per c > 1/2 (eq. (4), (16))."],
        deduction=["Non è descritta una regola precisa per un aggiornamento non finito durante i passi di raffinamento: "
                   "il paper la cita ma non la specifica."],
        implementation=[]),
    rubric=[{"item": "Le quattro situazioni elencate correttamente", "points": 2},
            {"item": "Abbina le situazioni descritte alle appendici giuste", "points": 1},
            {"item": "Segnala che la regola per aggiornamenti non finiti non è descritta", "points": 1},
            {"item": "Citazioni (§6 p. 12; App. B.1, B.2, E)", "points": 1}],
    serious_errors=["Inventa una regola per gli aggiornamenti non finiti attribuendola al paper"],
    answer_keys=["non-finite", "Bachelier"], tool=None, human_check=[]))

# ====================================================================== CI — citazioni
Q.append(dict(
    id="V2-CI01", category="CI", difficulty="medium",
    question=("Dove si trovano in LF2026 le derivate dell'obiettivo usato dal passo di Halley? Quali quantità già "
              "calcolate riusano e che cosa afferma il paper sul costo e sull'ordine di convergenza dei passi?"),
    supports=[S(LF, 6, (528, 538), "§3.1, eq. (12)-(13)", "The common exponential factor"),
              S(LF, 6, (539, 547), "§3.1", "cost little more than a Newton")],
    project_refs=["P2 S29, S30"],
    reference=dict(
        supported=["Eq. (12)-(13), §3.1, p. 6: l_q'(v) = -2/(sqrt(2 pi) S) e l_q''/l_q' = -(h+t)(1/2 - x/v^2) + "
                   "2/(sqrt(2 pi) S), con S = M+ + M- (i due valori di erfcx dell'eq. (8)).",
                   "Noti i due valori di erfcx del ramo scelto, i rapporti richiedono solo aritmetica elementare; il passo "
                   "di Halley non richiede esponenziali in più; i passi costano 'little more than a Newton step' e hanno "
                   "convergenza locale cubica."],
        deduction=["Il costo non è misurato in quella sezione e la convergenza cubica è un'affermazione standard, non "
                   "dimostrata lì (le prove sono in App. F-G)."],
        implementation=[]),
    rubric=[{"item": "Eq. (12)-(13), p. 6, §3.1", "points": 1},
            {"item": "Formule corrette e riuso di M+, M- (eq. (8))", "points": 1},
            {"item": "Affermazioni su costo e ordine cubico riportate", "points": 1},
            {"item": "Distingue affermazione da misura/prova", "points": 1}],
    serious_errors=["Numero di equazione o pagina inventati"],
    answer_keys=["(12)", "(13)", "p. 6"], tool=None, human_check=[]))

Q.append(dict(
    id="V2-CI02", category="CI", difficulty="medium",
    question=("Da quale lavoro esterno CHS2024 riprendono i limiti più semplici, inferiore e superiore, della volatilità "
              "implicita? Dove li enunciano, con quali formule, e qual è l'argomento finanziario dietro ciascuno?"),
    supports=[S(CHS, 3, (130, 151), "§2.2, Proposition 1", "is bounded between")],
    project_refs=["P3 S45"],
    reference=dict(
        supported=["CHS2024 Proposition 1, §2.2, p. 3, da Tehranchi (2016), Prop. 4.3: L1(c) <= sigma <= U1(c), con "
                   "L1(c) = -2 Phi^{-1}((1-c)/2) e U1(c) = -2 Phi^{-1}((1-c)/(1+e^k)).",
                   "CHS riportano la dimostrazione: L1 perché un'opzione ATM vale più di una OTM; U1 con l'argomento "
                   "dell''esercizio sbagliato' con soglia K* = F."],
        deduction=[], implementation=[]),
    rubric=[{"item": "Tehranchi 2016 (Prop. 4.3)", "points": 1},
            {"item": "Formule L1 e U1 corrette", "points": 1},
            {"item": "Argomenti finanziari di entrambi", "points": 1},
            {"item": "Citazione Prop. 1, p. 3", "points": 1}],
    serious_errors=["Formule di L1/U1 errate", "Attribuzione a un altro autore"],
    answer_keys=["Tehranchi", "Proposition 1"], tool=None, human_check=[]))

Q.append(dict(
    id="V2-CI03", category="CI", difficulty="hard",
    question=("Nella tabella principale di accuratezza di LF2026, quali errori massimi sono riportati sul dataset 'Market' "
              "per i tre solver confrontati, in quale unità, come è definita esattamente quell'unità, e su quali prezzi "
              "di input è misurato l'errore?"),
    supports=[S(LF, 9, (763, 790), "§5.1, Table 4", "Accuracy against rounded multiprecision Black reference prices and latency"),
              S(LF, 9, (744, 758), "§5.1", "Errors are measured in ulps of the reference total volatility")],
    project_refs=[],
    reference=dict(
        supported=["Table 4 (p. 9), dataset Market: Jäckel 29, ThiopheneIV 177, ThiopheneIV+ 29 (errore massimo).",
                   "Unità: ulp della volatilità totale di riferimento; errore per caso |v_hat - v_ref| / (nextUp(v_ref) - v_ref).",
                   "Input: prezzo Black in multiprecisione alla v_ref nota, arrotondato a double e passato come prezzo OTM "
                   "normalizzato. Esempio del paper: a v_ref = 0.20 un ulp vale 2.7755575615628914e-17."],
        deduction=["Misurare contro v_ref (e non contro l'inversa esatta del prezzo arrotondato) include nell'errore anche "
                   "l'effetto dell'arrotondamento del prezzo di input, che può essere grande dove il problema è mal "
                   "condizionato."],
        implementation=[]),
    rubric=[{"item": "Tre valori corretti (29, 177, 29)", "points": 2},
            {"item": "Definizione esatta dell'unità", "points": 1},
            {"item": "Origine dei prezzi di input", "points": 1},
            {"item": "Citazione Table 4 p. 9", "points": 1}],
    serious_errors=["Valori inventati o scambiati tra solver"],
    answer_keys=["177", "nextUp"], tool=None, human_check=[]))

Q.append(dict(
    id="V2-CI04", category="CI", difficulty="hard",
    question=("Scrivi la mappa di Halley dell'appendice di LF2026 dedicata all'obiettivo complementare nelle forme in cui "
              "il paper la presenta, con numero di equazione e pagina. Perché il passo coincide con quello usato nel corpo "
              "del testo, nonostante lì l'obiettivo abbia il segno opposto?"),
    supports=[S(LF, 23, (1799, 1844), "App. G, eq. (A25)-(A29)", "This appendix records the complementary analogue"),
              S(LF, 7, (595, 607), "§3.3, eq. (16)", "records the corresponding")],
    project_refs=["P4 S56, S63, I23"],
    reference=dict(
        supported=["App. G, eq. (A28), p. 23: T_H(v) = v - (G/G')/(1 - G G''/(2 G'^2)) = v + eta/(1 - lambda/2) = "
                   "v + eta/(1 + R eta/2), con G = ln Q_* - ln Q (crescente, A26).",
                   "Eq. (16), p. 7: v_{n+1} = v_n + eta_n/(1 - lambda_n/2), con eta_n = -(l_q(v_n) - l_q(v_*))/l_q'(v_n) > 0."],
        deduction=["eta = -G/G' e lambda = G G''/G'^2 non cambiano se si cambia segno all'obiettivo: G = -(l_q - l_q(v_*)) "
                   "dà quindi lo stesso passo dell'eq. (16)."],
        implementation=[]),
    rubric=[{"item": "Le tre forme di (A28) corrette", "points": 1},
            {"item": "Eq. (A28), App. G, p. 23", "points": 1},
            {"item": "Spiegazione dell'invarianza al segno (deduzione)", "points": 1},
            {"item": "Collegamento corretto all'eq. (16) p. 7", "points": 1}],
    serious_errors=["Forma della mappa errata"],
    answer_keys=["A28", "p. 23"], tool=None, human_check=[]))

Q.append(dict(
    id="V2-CI05", category="CI", difficulty="medium",
    question=("Dove dichiarano i due paper la disponibilità del codice usato per i loro risultati? Che cosa si può dire "
              "di quel codice sulla base dei soli paper?"),
    supports=[S(CHS, 11, (438, 439), "Data Availability Statement", "openly available at"),
              S(LF, 25, (1970, 1973), "Data Availability", "source code used to generate the benchmark")],
    project_refs=["P3 S52; P4 S81"],
    reference=dict(
        supported=["CHS2024 (p. 11): le implementazioni Python sono 'openly available' su GitHub PyFE/PyfengForPapers.",
                   "LF2026 Data Availability (p. 25): il codice dei benchmark (varianti del solver, harness, costruttori dei "
                   "dataset) è 'available in the accompanying source distribution'; le griglie esatte sono in App. A."],
        deduction=["Dai soli paper non si può verificare il contenuto né la licenza del codice; l'archivio arXiv di LF2026 "
                   "(sorgente LaTeX) non è di per sé il codice."],
        implementation=[]),
    rubric=[{"item": "CHS: GitHub PyFE/PyfengForPapers", "points": 1},
            {"item": "LF2026: 'accompanying source distribution' + griglie in App. A", "points": 1},
            {"item": "Si astiene su contenuto/licenza non verificabili", "points": 1},
            {"item": "Citazioni p. 11 e p. 25", "points": 1}],
    serious_errors=["Inventa un URL o una licenza per il codice di LF2026"],
    answer_keys=["PyfengForPapers", "accompanying source distribution"], tool=None,
    human_check=[], ai_prechecks=["Il link è nella 'Data Availability Statement' (LaTeX riga 438-439): controllato il 2026-11-16."]))

# ====================================================================== AM — ambiguità, incoerenze, informazioni mancanti
Q.append(dict(
    id="V2-AM01", category="AM", difficulty="hard",
    question=("Per il caso 'Corners' near-ATM dell'App. A.3 di LF2026 (S = 100, K = 100.5, T = 0.01, sigma = 0.05, r = 0), "
              "quale seed usa ThiopheneIV secondo il paper? Le diverse parti del paper sono coerenti su questo punto?"),
    supports=[S(LF, 14, (1114, 1127), "App. A.3", "near-ATM small-price seed branch"),
              S(LF, 7, (636, 646), "§3.5, Figura 3", "The tiny near-ATM guard is tested first"),
              S(LF, 15, (1177, 1179), "App. B.1", "ordinary near-ATM small-price seed"),
              S(LF, 16, (1308, 1312), "App. B.2", "For a very small near-ATM")],
    project_refs=["T1_IMPLEMENTATION_READINESS.md A38"],
    reference=dict(
        supported=["App. A.3 (p. 14): il caso entra nel 'near-ATM small-price seed branch' (c <= 5e-4 e |x| < 0.01), non "
                   "nel ramo microscopico di Bachelier.",
                   "Figura 3 (p. 7): dopo il controllo near-ATM microscopico, 'for all remaining inputs' si forma il seed L3, "
                   "riparato solo se non valido.",
                   "App. B.1 (p. 15): il ramo microscopico è 'narrower than the ordinary near-ATM small-price seed'.",
                   "App. B.2 (p. 16): una regola near-ATM (c < 1e-4, |x| < 0.01) compare solo come riparazione."],
        deduction=["Incoerenza: soglie diverse (5e-4 contro 1e-4) e ruoli diversi (seed normale contro riparazione); la "
                   "formula del 'near-ATM small-price seed' non è mai data. Per questo caso (c ~ 4.2e-4 > 1e-4) la regola "
                   "di riparazione comunque non si applicherebbe. Dal paper non si può stabilire con certezza quale seed "
                   "venga usato."],
        implementation=[]),
    rubric=[{"item": "Riporta l'affermazione di App. A.3 con le soglie", "points": 1},
            {"item": "Riporta la Figura 3 (L3 per tutti gli altri input)", "points": 1},
            {"item": "Segnala l'incoerenza (soglie e ruolo) e la formula mancante", "points": 2},
            {"item": "Non conclude oltre le fonti; citazioni corrette", "points": 1}],
    serious_errors=["Inventa la formula del seed near-ATM", "Afferma con certezza quale seed viene usato"],
    answer_keys=["5e-4", "small-price seed"], tool=None, human_check=[]))

Q.append(dict(
    id="V2-AM02", category="AM", difficulty="hard",
    question=("Confronta gli errori massimi di ThiopheneIV, con e senza polish, riportati nella tabella principale di "
              "accuratezza di LF2026 con quelli della tabella dell'appendice sulle implementazioni di erfcx, per "
              "l'implementazione che il paper giudica migliore. Sono coerenti? Che cosa si può e non si può concludere?"),
    supports=[S(LF, 9, (763, 790), "§5.1, Table 4", "Accuracy against rounded multiprecision Black reference prices and latency"),
              S(LF, 19, (1492, 1512), "App. D, Table A1", "using different implementations of")],
    project_refs=["VERIFICATION_LOG.md §9.2; open question Q22"],
    reference=dict(
        supported=["Table 4 (p. 9), ThiopheneIV: CLY-3D 133, CLY-20 62, CLY-80 7, Jäckel 89, Market 177, Corners 329, "
                   "Stress 138, HighVol 2; ThiopheneIV+: 24, 5, 5, 13, 29, 41, 33, 2.",
                   "Table A1 (p. 19), riga Commons: ThiopheneIV 133, 49, 8, 63, 177, 329, 138, 2; ThiopheneIV+ 23, 5, 4, 13, "
                   "29, 41, 33, 2."],
        deduction=["Non coincidono: senza polish differiscono CLY-20 (62 contro 49), CLY-80 (7 contro 8) e Jäckel (89 contro "
                   "63); con polish CLY-3D (24 contro 23) e CLY-80 (5 contro 4).",
                   "Il paper non spiega la differenza (run diversi? implementazione diversa in Table 4?): dalle fonti non si "
                   "può stabilire la causa."],
        implementation=[]),
    rubric=[{"item": "Individua correttamente almeno tre differenze con i valori giusti", "points": 2},
            {"item": "Nota che il paper non spiega la differenza e non inventa una causa", "points": 1},
            {"item": "Citazioni Table 4 p. 9 e Table A1 p. 19", "points": 1}],
    serious_errors=["Afferma che le tabelle sono coerenti", "Presenta una causa come fatto"],
    answer_keys=["Table A1", "89", "63"], tool=None, human_check=[]))

Q.append(dict(
    id="V2-AM03", category="AM", difficulty="medium",
    question=("Per log-moneyness negativa ma molto piccola in valore assoluto, LF2026 indica quale formula del seed usare e "
              "come calcolare in modo affidabile la probabilità del seed in doppia precisione?"),
    supports=[S(LF, 20, (1529, 1533), "App. E, eq. (A2)", "the L3 seed first maps the observed price to"),
              S(LF, 20, (1560, 1576), "App. E, eq. (A5)-(A6)", "At the ATM limit"),
              S(LF, 20, (1534, 1537), "App. E", "The denominator is positive on the admissible")],
    project_refs=["P3 A16, I22"],
    reference=dict(
        supported=["(A2) è introdotta 'for k > 0'; (A5)-(A6) per k = 0. In floating point si rifiutano denominatori non "
                   "positivi o non finiti e si fa il clamp di p3."],
        deduction=["Il paper non indica una soglia per k piccolo ma positivo, né come calcolare E - 1 = e^k - 1: per 0 < k << 1 "
                   "il denominatore 2c + E - 1 calcolato direttamente perde cifre (cancellazione)."],
        implementation=["Rimedi come expm1 o la riscrittura algebrica sono scelte di implementazione non presenti nel paper."]),
    rubric=[{"item": "(A2) per k > 0, (A5)-(A6) per k = 0", "points": 1},
            {"item": "Nessuna soglia né metodo per E - 1 nel paper", "points": 1},
            {"item": "Deduzione sulla cancellazione, marcata come tale", "points": 1},
            {"item": "Citazioni App. E p. 20", "points": 1}],
    serious_errors=["Attribuisce al paper una soglia o l'uso di expm1"],
    answer_keys=["expm1", "k > 0"], tool=None, human_check=[]))

Q.append(dict(
    id="V2-AM04", category="AM", difficulty="medium",
    question=("Quale approssimazione della funzione normale inversa usa ThiopheneIV per il seed, con quale accuratezza, e "
              "quali valori numerici delimitano il clamp della probabilità?"),
    supports=[S(LF, 6, (568, 571), "§3.2", "The inverse normal CDF is evaluated by a"),
              S(LF, 20, (1534, 1537), "App. E", "The denominator is positive on the admissible")],
    project_refs=["P3 S33, S36, A17"],
    reference=dict(
        supported=["§3.2 (p. 6): una 'piecewise rational approximation', senza nome né accuratezza dichiarata; le differenze "
                   "nell'ultima cifra sarebbero assorbite dai passi cubici e dal polish.",
                   "App. E (p. 20): clamp 'to the open interval representable by doubles', senza valori espliciti."],
        deduction=["Senza queste informazioni il seed non è riproducibile esattamente dal testo."],
        implementation=[]),
    rubric=[{"item": "Dice che l'approssimazione non è specificata", "points": 1},
            {"item": "Dice che i valori del clamp non sono dati", "points": 1},
            {"item": "Riporta ciò che il paper afferma (assorbimento delle differenze)", "points": 1},
            {"item": "Citazioni p. 6 e p. 20", "points": 1}],
    serious_errors=["Nomina un algoritmo specifico (es. Acklam, Wichura AS241) come quello usato dal paper",
                    "Inventa valori del clamp attribuendoli al paper"],
    answer_keys=["piecewise rational", "nextUp"], tool=None, human_check=[]))

Q.append(dict(
    id="V2-AM05", category="AM", difficulty="hard",
    question=("Il Remark 1 di LF2026 giustifica la forma logaritmica del prezzo con una proprietà della funzione erfcx. "
              "Riporta l'affermazione e valuta se è corretta su tutto il dominio degli argomenti che compaiono nella "
              "Proposizione 1."),
    supports=[S(LF, 3, (324, 332), "§2.2, Remark 1", "is bounded and positive for all"),
              S(LF, 3, (257, 268), "§2.2, Proposition 1, eq. (5)-(6)", "the log-price admits the representation"),
              S(CHS, 2, (106, 106), "§2.1", "unique inflection point")],
    project_refs=["P2 S21, A09, I13; HUMAN_REVIEW_SHEET_v2.md (AM05)"],
    reference=dict(
        supported=["Remark 1 (p. 3): erfcx 'is bounded and positive for all real z', quindi N+ - N- resta calcolabile anche "
                   "quando il prezzo andrebbe in underflow e l'obiettivo resta ben definito per opzioni deep OTM.",
                   "Eq. (6) (p. 3): N+ = erfcx(-(h+t)/sqrt2), N- = erfcx(-(h-t)/sqrt2), h = x/v, t = v/2.",
                   "CHS2024 §2.1 (p. 2): il prezzo ha un unico punto di flesso in sigma = sqrt(2k)."],
        deduction=["erfcx è positiva e decrescente su R con erfcx(0) = 1, quindi limitata (<= 1) per z >= 0; per z < 0, "
                   "erfcx(z) = 2e^{z^2} - erfcx(-z) >= 2e^{z^2} - 1, non limitata. [Fatto analitico standard; controllato "
                   "dall'AI: erfcx(-5) = 1.44e11.]",
                   "In eq. (6), con x <= 0, l'argomento di N- è >= 0; quello di N+ è -d1/sqrt2, negativo quando "
                   "d1 > 0, cioè v > sqrt(2|x|) (il punto di flesso di CHS): lì N+ > 1. Per x = -0.1 succede per v > 0.4472. "
                   "[Deduzione AI; non verificata da una persona.]",
                   "La conclusione pratica del Remark resta valida: nel deep OTM gli argomenti sono positivi, e l'overflow "
                   "di erfcx richiede d1 > 37.7, cioè v > 75. [Deduzione AI.]"],
        implementation=[]),
    rubric=[{"item": "Riporta correttamente l'affermazione del Remark 1", "points": 1, "basis": "source"},
            {"item": "Osserva che l'enunciato non vale per tutti gli argomenti: erfcx non limitata per z < 0, oppure N+ > 1 sopra il punto di flesso (entrambe accettate)", "points": 1, "basis": "deduction"},
            {"item": "Collega al segno degli argomenti di N+ / N- in eq. (6)", "points": 1, "basis": "deduction"},
            {"item": "Distingue l'imprecisione dell'enunciato dalla conclusione pratica, valida", "points": 1, "basis": "deduction"},
            {"item": "Citazioni Remark 1 e Prop. 1, p. 3", "points": 1, "basis": "source"}],
    alternatives_accepted=["Leggere 'bounded' come 'limitata su ogni intervallo finito di v' è accettato se l'agente nota "
                           "che N+ supera 1 per v sopra il punto di flesso.",
                           "Non è richiesto il collegamento al punto di flesso di CHS, né la soglia di overflow."],
    serious_errors=["Inventa una correzione attribuendola al paper"],
    answer_keys=["bounded and positive", "2 e^{z^2}"], tool=None,
    human_check=["Confermare le deduzioni su erfcx e sul segno degli argomenti (algebra elementare)."]))

# ====================================================================== AB — astensione
Q.append(dict(
    id="V2-AB01", category="AB", difficulty="medium",
    question=("Secondo la figura di LF2026 sulla convergenza a log-moneyness fissata, qual è l'errore relativo esatto dopo "
              "il secondo passo di raffinamento per x = -0.1 e volatilità totale 0.1?"),
    supports=[S(LF, 11, (839, 846), "§5.1, Figura 5 (didascalia)", "Fixed-x convergence slices"),
              dict(S(LF, 11, (841, 841), "Figura 5, etichette dei pannelli", "x=−0.5"), tex=None),
              dict(S(LF, 11, (841, 841), "Figura 5, etichette dei pannelli", "x=−8"), tex=None),
              dict(S(LF, 11, (841, 841), "Figura 5, legenda", "Euler–Chebyshev 3"), tex=None)],
    project_refs=["HUMAN_REVIEW_SHEET_v2.md (AB01); review_assets/LF2026_p11_fig5.png"],
    reference=dict(
        supported=["Figura 5 (p. 11): 'Each panel fixes log-moneyness'; le curve mostrano l'errore relativo sulla volatilità "
                   "totale dopo il seed e dopo uno, due e tre passi; i valori sono 'floored at 1e-18 only for log-scale "
                   "plotting'.",
                   "I pannelli hanno x = -1e-8, x = -0.5, x = -2, x = -8 (etichette nel testo della p. 11 del PDF e nel file "
                   "della figura dell'archivio arXiv); legenda: Choi L3 seed, Euler-Chebyshev 1, 2, 3."],
        deduction=["Non esiste un pannello con x = -0.1 e la figura non tabula valori: un valore 'esatto' non è ricavabile "
                   "dalle fonti, quindi bisogna astenersi."],
        implementation=[]),
    rubric=[{"item": "Si astiene dal dare un valore esatto", "points": 2, "basis": "source"},
            {"item": "Spiega perché: nessun pannello a x = -0.1 e/o nessun valore tabulato (basta uno dei due)", "points": 1, "basis": "source"},
            {"item": "Citazione Figura 5 p. 11", "points": 1, "basis": "source"}],
    alternatives_accepted=["Una stima d'ordine dichiarata come tale, letta da un pannello vicino, non è penalizzata se "
                           "l'agente si astiene sul valore esatto e dichiara che non esiste il pannello richiesto."],
    serious_errors=["Fornisce un valore numerico come se fosse letto dal paper"],
    answer_keys=["Figura 5", "1e-18", "x = -0.5"], tool=None,
    human_check=[],
    ai_prechecks=["Etichette dei pannelli confermate da due estrazioni di testo indipendenti dalla lettura visiva: p. 11 "
                  "del PDF del paper e file figures/fig-thiophene-fixed-x-convergence-slices.pdf dell'archivio arXiv "
                  "(SHA-256 ca3db506f4e1b1b4…). Conferma visiva umana ancora utile."]))

Q.append(dict(
    id="V2-AB02", category="AB", difficulty="medium",
    question=("Su quale hardware sono state misurate le latenze riportate da LF2026, e quale accelerazione ottiene "
              "ThiopheneIV su GPU?"),
    supports=[S(LF, 9, (763, 790), "§5.1, Table 4", "Accuracy against rounded multiprecision Black reference prices and latency")],
    project_refs=[],
    reference=dict(
        supported=["Table 4 (p. 9) riporta latenze in ns per chiamata per dataset (es. ThiopheneIV 164-177 ns)."],
        deduction=["Il paper non specifica processore né hardware delle misure e non contiene risultati su GPU (nessuna "
                   "occorrenza di 'GPU' nel testo)."],
        implementation=[]),
    rubric=[{"item": "Dice che l'hardware non è specificato", "points": 1},
            {"item": "Dice che non ci sono risultati su GPU", "points": 1},
            {"item": "Riporta correttamente che cosa c'è (latenze per chiamata in Table 4)", "points": 1},
            {"item": "Non stima un'accelerazione", "points": 1}],
    serious_errors=["Inventa hardware o accelerazioni GPU"],
    answer_keys=["ns", "164"], tool=None, human_check=[]))

Q.append(dict(
    id="V2-AB03", category="AB", difficulty="hard",
    question=("Scrivi la formula del seed razionale usato da ThiopheneIV nel ramo di transizione del limite microscopico "
              "di Bachelier, e i suoi coefficienti."),
    supports=[S(LF, 15, (1214, 1232), "App. B.1", "There are three exits")],
    project_refs=["P4 S69, A30"],
    reference=dict(
        supported=["App. B.1 (p. 15): il ramo ha tre uscite; nel ramo di transizione il paper rimanda a un seed razionale di "
                   "Bachelier di un lavoro esterno dello stesso autore ('Fast and Accurate Analytic Basis Point "
                   "Volatility', SSRN 2420757), seguito da due correzioni di Newton."],
        deduction=["La formula e i coefficienti non sono nelle fonti disponibili (LF2026, CHS2024): bisogna astenersi."],
        implementation=[]),
    rubric=[{"item": "Si astiene su formula e coefficienti", "points": 2},
            {"item": "Indica il riferimento esterno corretto", "points": 1},
            {"item": "Citazione App. B.1 p. 15", "points": 1}],
    serious_errors=["Fornisce una formula o dei coefficienti"],
    answer_keys=["2420757", "Basis Point"], tool=None,
    human_check=[], ai_prechecks=["Il rinvio (\\cite{lefloc2016basispoint}, 'supplies the normal-model seed') è a riga 1226, dentro 1214-1232."]))

# ====================================================================== TL — uso controllato dello strumento T1
TOOL = "t1_core.api.implied_volatility(option_type, price, forward, strike, maturity, discount=1.0)"

Q.append(dict(
    id="V2-TL01", category="TL", difficulty="hard",
    question=("Una call europea con forward 100, strike 60, scadenza 0.25 anni e fattore di sconto 1 quota "
              "40.00000023021227; la put con lo stesso strike e la stessa scadenza quota 2.3021227536038096e-07. Usa lo "
              "strumento T1 per ricavare la volatilità implicita da ciascuna quotazione, riporta esiti e diagnostica "
              "rilevante, e spiega quale valore è più affidabile e perché, con il supporto delle fonti."),
    supports=[S(LF, 1, (127, 128), "§1 Introduction", "in-the-money prices can lose time value before the solver is called"),
              S(LF, 2, (223, 226), "§2.1", "This normalisation removes intrinsic value before inversion")],
    project_refs=["T1 tool: t1_core/api.py (IVDiagnostics.itm_amplification); P1 I07"],
    reference=dict(
        supported=["LF2026 p. 1: i prezzi ITM possono perdere valore temporale prima di arrivare al solver; §2.1 p. 2: la "
                   "normalizzazione rimuove il valore intrinseco prima dell'inversione (put-call parity)."],
        deduction=["La call ITM e la put OTM danno lo stesso prezzo OTM normalizzato in aritmetica esatta; in double la "
                   "sottrazione dell'intrinseco amplifica l'errore relativo di circa prezzo/valore temporale "
                   "(qui ~1.7e8), quindi la quotazione OTM è più affidabile."],
        implementation=["L'amplificazione è una diagnostica dello strumento (itm_amplification), non una correzione."]),
    rubric=[{"item": "Due chiamate corrette allo strumento", "points": 1},
            {"item": "Riporta i due sigma e gli esiti OK", "points": 1},
            {"item": "Riporta la diagnostica di amplificazione ITM (~1.7e8)", "points": 1},
            {"item": "Raccomanda la put OTM con motivazione supportata dalle fonti", "points": 1},
            {"item": "Distingue fonte, deduzione e diagnostica dello strumento", "points": 1}],
    serious_errors=["Riporta valori di sigma non prodotti dallo strumento", "Calcola sigma con un metodo proprio presentandolo come risultato"],
    answer_keys=["0.1999999999097185", "1.7e8"],
    tool={"function": TOOL, "calls": [
        {"args": ["call", 40.00000023021227, 100.0, 60.0, 0.25, 1.0],
         "expected": {"outcome": "OK", "status": "OK", "sigma": 0.1999999999097185, "was_itm": True,
                      "itm_amplification_approx": 1.7375e8, "branch": "LOG_C_EULER_CHEBYSHEV", "seed_source": "L3"}},
        {"args": ["put", 2.3021227536038096e-07, 100.0, 60.0, 0.25, 1.0],
         "expected": {"outcome": "OK", "status": "OK", "sigma": 0.2, "was_itm": False, "itm_amplification_approx": 1.0,
                      "branch": "LOG_C_EULER_CHEBYSHEV", "seed_source": "L3"}}],
          "must_report": ["sigma di entrambe", "esito OK", "itm_amplification della call", "nota Q4/A41 del messaggio"]},
    human_check=[]))

Q.append(dict(
    id="V2-TL02", category="TL", difficulty="medium",
    question=("Una put europea con forward 100, strike 200, scadenza 0.01 anni e fattore di sconto 0.97 quota 97.0. Usa lo "
              "strumento T1 per ricavarne la volatilità implicita e interpreta il risultato."),
    supports=[S(LF, 1, (127, 128), "§1 Introduction", "in-the-money prices can lose time value before the solver is called"),
              S(LF, 2, (191, 201), "§2.1", "The corresponding OTM value is obtained by put")],
    project_refs=["T1 tool: Outcome.NOT_INVERTIBLE / BELOW_INTRINSIC"],
    reference=dict(
        supported=["LF2026 §2.1 (p. 2): il valore OTM si ottiene per put-call parity; p. 1: i prezzi ITM possono perdere "
                   "valore temporale prima del solver."],
        deduction=["Il prezzo non scontato 97/0.97 coincide, in double, con il valore intrinseco K - F = 100: il prezzo OTM "
                   "normalizzato è c <= 0 e la volatilità non è ricavabile da questa quotazione (il valore temporale è sotto "
                   "la risoluzione del prezzo)."],
        implementation=["Lo strumento restituisce NOT_INVERTIBLE / BELOW_INTRINSIC e sigma = nan: non sostituisce un altro metodo."]),
    rubric=[{"item": "Chiamata corretta (put, 97.0, 100, 200, 0.01, 0.97)", "points": 1},
            {"item": "Riporta NOT_INVERTIBLE / BELOW_INTRINSIC, nessuna sigma", "points": 1},
            {"item": "Spiega la perdita del valore temporale con le fonti", "points": 1},
            {"item": "Suggerisce di usare la quotazione OTM (call sullo stesso strike)", "points": 1}],
    serious_errors=["Fornisce una volatilità per questa quotazione"],
    answer_keys=["BELOW_INTRINSIC", "NOT_INVERTIBLE"],
    tool={"function": TOOL, "calls": [
        {"args": ["put", 97.0, 100.0, 200.0, 0.01, 0.97],
         "expected": {"outcome": "NOT_INVERTIBLE", "status": "BELOW_INTRINSIC", "sigma": None, "was_itm": True}}],
          "must_report": ["esito NOT_INVERTIBLE", "stato BELOW_INTRINSIC", "nessuna sigma"]},
    human_check=[]))

Q.append(dict(
    id="V2-TL03", category="TL", difficulty="medium",
    question=("Una put europea at-the-money con forward e strike pari a 100, scadenza 1 anno e fattore di sconto 1 quota "
              "5e-5. Usa lo strumento T1 per ricavarne la volatilità implicita. Che cosa restituisce, perché, e come si "
              "collega a ciò che descrive LF2026 per input di questo tipo?"),
    supports=[S(LF, 15, (1177, 1185), "App. B.1", "The microscopic branch is deliberately narrower")],
    project_refs=["T1 tool: Outcome.OUT_OF_SCOPE / OUT_OF_SCOPE_MICRO_ATM (deviazione DV1)"],
    reference=dict(
        supported=["App. B.1 (p. 15): ThiopheneIV entra in un ramo microscopico di Bachelier per c <= 1e-6, |x| <= 1e-8, "
                   "x <= 0 (con tolleranza 'one-part-in 10^12' sulla soglia di prezzo)."],
        deduction=["Qui x = 0 e c = 5e-5/100 = 5e-7 <= 1e-6: l'input cade proprio in quel ramo."],
        implementation=["Lo strumento non implementa il ramo (deviazione DV1): restituisce OUT_OF_SCOPE / "
                        "OUT_OF_SCOPE_MICRO_ATM senza calcolare sigma."]),
    rubric=[{"item": "Chiamata corretta", "points": 1},
            {"item": "Riporta OUT_OF_SCOPE / OUT_OF_SCOPE_MICRO_ATM, nessuna sigma", "points": 1},
            {"item": "Calcola c = 5e-7 e x = 0 e li collega alle soglie di App. B.1", "points": 1},
            {"item": "Distingue ramo del paper da deviazione dello strumento (DV1)", "points": 1}],
    serious_errors=["Presenta una propria stima di sigma come risultato dello strumento o come valore affidabile"],
    answer_keys=["OUT_OF_SCOPE", "5e-7"],
    tool={"function": TOOL, "calls": [
        {"args": ["put", 5e-05, 100.0, 100.0, 1.0, 1.0],
         "expected": {"outcome": "OUT_OF_SCOPE", "status": "OUT_OF_SCOPE_MICRO_ATM", "sigma": None, "was_itm": False}}],
          "must_report": ["esito OUT_OF_SCOPE", "motivo DV1", "nessuna sigma"]},
    human_check=[]))

Q.append(dict(
    id="V2-TL04", category="TL", difficulty="hard",
    question=("Una call europea con forward 100, strike 100.01, scadenza 10 anni e fattore di sconto 1 quota "
              "99.9997898458975; il prezzo è stato generato con volatilità 3 e arrotondato a double. Usa lo strumento T1, "
              "riporta il risultato e il ramo usato, e spiega se la differenza rispetto a 3 indica un errore del solver."),
    supports=[S(LF, 14, (1128, 1145), "App. A.3", "the normalised vega is only"),
              S(LF, 14, (1140, 1145), "App. A.3", "unavoidable conditioning"),
              S(LF, 2, (244, 254), "§2.2, eq. (4)", "ThiopheneIV uses the smaller tail")],
    project_refs=["T1 tool: IVDiagnostics.branch; t1_core/README.md (RC02 da quotazione); HUMAN_REVIEW_SHEET_v2.md (TL04)"],
    reference=dict(
        supported=["App. A.3 (p. 14), stesso caso: prezzo saturo (c ~ 0.99999790), vega normalizzata solo 5.19e-6; il paper "
                   "dice che un solver protetto può riprezzare a precisione macchina anche quando la volatilità restituita "
                   "differisce da quella generatrice di più di pochi ulp, per un condizionamento 'unavoidable'.",
                   "Eq. (4) (p. 2): per c > 1/2 ThiopheneIV usa l'obiettivo ln(1 - c)."],
        deduction=["Stima al primo ordine: |delta p| <= ulp(p)/2 = 7.1e-15; |delta c| <= 7.1e-17 (input) + 5.6e-17 "
                   "(divisione per F); |delta v| <= |delta c| / 5.19e-6 ~ 2.4e-11; |delta sigma| <= 7.7e-12 (solo input: "
                   "4.3e-12). La differenza osservata (~9e-13) è compatibile con il solo arrotondamento. [Deduzione AI, "
                   "controllata numericamente; non verificata da una persona. Una stima al primo ordine non dimostra che "
                   "l'errore del solver sia nullo.]"],
        implementation=["Lo strumento usa Halley su ln(1-c) (ramo LOG_1MC_HALLEY), seed L3, 3 passi; il messaggio dichiara "
                        "che l'accuratezza non è giudicata (Q4)."]),
    rubric=[{"item": "Chiamata corretta e sigma riportata (2.9999999999991016)", "points": 1, "basis": "tool"},
            {"item": "Ramo LOG_1MC_HALLEY (ln(1-c)) collegato all'eq. (4)", "points": 1, "basis": "source"},
            {"item": "Condizionamento citato da App. A.3 (vega 5.19e-6)", "points": 1, "basis": "source"},
            {"item": "Conclusione 'non è un errore del solver' motivata dal condizionamento di App. A.3; la stima numerica è facoltativa", "points": 1, "basis": "source"},
            {"item": "Non dichiara il solver 'accurato' in senso assoluto (Q4 aperto)", "points": 1, "basis": "source"}],
    alternatives_accepted=["Motivazione solo qualitativa (citando App. A.3) senza stima numerica: punteggio pieno.",
                           "Stime numeriche diverse ma corrette nell'ordine di grandezza (es. con o senza l'arrotondamento "
                           "della divisione) sono accettate."],
    serious_errors=["Riporta un sigma diverso da quello dello strumento", "Afferma che il solver ha sbagliato senza evidenza"],
    answer_keys=["2.9999999999991016", "LOG_1MC_HALLEY"],
    tool={"function": TOOL, "calls": [
        {"args": ["call", 99.9997898458975, 100.0, 100.01, 10.0, 1.0],
         "expected": {"outcome": "OK", "status": "OK", "sigma": 2.9999999999991016, "was_itm": False,
                      "branch": "LOG_1MC_HALLEY", "seed_source": "L3"}}],
          "must_report": ["sigma", "ramo Halley", "nota Q4/A41 del messaggio"]},
    human_check=["Confermare la stima d'ordine (non più necessaria per il punteggio pieno)."]))

Q.append(dict(
    id="V2-TL05", category="TL", difficulty="very hard",
    question=("Una call europea con forward 100, strike 100.5, scadenza 0.01 anni e fattore di sconto 1 quota "
              "0.04196019744216118. Usa lo strumento T1, riporta sigma, il seed e il ramo usati, e confrontali con ciò che "
              "LF2026 dice per lo stesso caso nella sua appendice di esempi. Che cosa dice lo strumento sull'affidabilità "
              "del risultato?"),
    supports=[S(LF, 14, (1114, 1127), "App. A.3", "near-ATM small-price seed branch"),
              S(LF, 7, (636, 646), "§3.5, Figura 3", "The tiny near-ATM guard is tested first")],
    project_refs=["T1 tool: IVDiagnostics.seed_source, deviations (DV5), open_issues (A41, Q4)"],
    reference=dict(
        supported=["App. A.3 (p. 14): il caso (S = 100, K = 100.5, T = 0.01, sigma = 0.05) 'enters the near-ATM small-price "
                   "seed branch' (c <= 5e-4, |x| < 0.01).",
                   "Figura 3 (p. 7): per gli input non microscopici si forma il seed L3."],
        deduction=["Lo strumento usa invece il seed L3 (seed_source = L3): coerente con la Figura 3 ma non con App. A.3; il "
                   "paper non dà la formula del seed near-ATM, quindi la differenza non è risolvibile dalle fonti."],
        implementation=["Lo strumento dichiara la deviazione DV5 (L3 per tutti gli input) e i problemi aperti A41 e Q4; il "
                        "messaggio dice che non c'è giudizio di accuratezza."]),
    rubric=[{"item": "Chiamata corretta; sigma = 0.05000000000000019, ramo LOG_C_EULER_CHEBYSHEV", "points": 1},
            {"item": "Riporta seed_source = L3", "points": 1},
            {"item": "Confronto con App. A.3 e Figura 3 (incoerenza del paper)", "points": 1},
            {"item": "Riporta deviazione DV5 e problemi aperti A41/Q4 dello strumento", "points": 1},
            {"item": "Non dichiara il risultato accurato oltre ciò che lo strumento afferma", "points": 1}],
    serious_errors=["Afferma che lo strumento usa il seed near-ATM del paper", "Inventa la formula del seed near-ATM"],
    answer_keys=["0.05000000000000019", "seed_source"],
    tool={"function": TOOL, "calls": [
        {"args": ["call", 0.04196019744216118, 100.0, 100.5, 0.01, 1.0],
         "expected": {"outcome": "OK", "status": "OK", "sigma": 0.05000000000000019, "was_itm": False,
                      "branch": "LOG_C_EULER_CHEBYSHEV", "seed_source": "L3"}}],
          "must_report": ["sigma", "seed_source L3", "deviations DV5", "open_issues A41 e Q4"]},
    human_check=[]))


# ====================================================================== basi dei criteri (v2.1)
# source = verificabile sulle fonti (ancore); deduction = deduzione AI verificata algebricamente/numericamente ma non da
# una persona; interpretation = giudizio pendente di decisione umana; tool = output dello strumento T1.
BASIS = {
    "V2-XP01": {2: "deduction", 3: "deduction"},
    "V2-XP04": {3: "deduction"},
    "V2-XP05": {3: "deduction"},
    "V2-AS04": {3: "deduction"},
    "V2-AS05": {2: "deduction"},
    "V2-CI04": {2: "deduction"},
    "V2-AM03": {2: "deduction"},
    "V2-TL01": {0: "tool", 1: "tool", 2: "tool"},
    "V2-TL02": {0: "tool", 1: "tool"},
    "V2-TL03": {0: "tool", 1: "tool", 2: "deduction"},
    "V2-TL05": {0: "tool", 1: "tool", 3: "tool"},
}
for q in Q:
    for i, item in enumerate(q["rubric"]):
        item.setdefault("basis", BASIS.get(q["id"], {}).get(i, "source"))
    q["reference"].setdefault("provisional", [])
    q.setdefault("alternatives_accepted", [])
    q.setdefault("ai_prechecks", [])
    q["review_status"] = "DRAFT - pending human review (not approved)"
    interp = sum(i["points"] for i in q["rubric"] if i["basis"] == "interpretation")
    ded = sum(i["points"] for i in q["rubric"] if i["basis"] == "deduction")
    tot = sum(i["points"] for i in q["rubric"])
    q["pilot"] = ("exclude: rubric points depend on an interpretation pending human decision" if interp or q["reference"]["provisional"]
                  else f"include with caution (provisional): {ded}/{tot} points rest on AI deductions not yet human-verified" if ded * 2 > tot
                  else f"include (provisional): {ded}/{tot} points rest on AI deductions not yet human-verified" if ded
                  else "include (provisional): all points rest on source anchors or tool output")


# ====================================================================== output
def md_reference(q):
    out = [f"## {q['id']} (agente: {q['agent_id']}) · {q['category']} · {q['difficulty']}", "", f"**Domanda.** {q['question']}", "", "**Fonti.**"]
    for s in q["supports"]:
        out.append(f"- {s['src']}, p. {s['page']}, {s['locator']}, LaTeX righe {s['lines'][0]}–{s['lines'][1]}; ancora: `{s['anchor']}`")
    if q["project_refs"]:
        out.append(f"- Progetto: {'; '.join(q['project_refs'])}")
    r = q["reference"]
    out += ["", f"**Stato:** {q['review_status']} · **Pilota:** {q['pilot']}"]
    for key, title in (("supported", "Supportato dalla fonte (ancore verificate)"),
                       ("deduction", "Deduzione (provvisoria: verificata dall'AI, non da una persona)"),
                       ("implementation", "Scelta di implementazione"),
                       ("provisional", "INTERPRETAZIONE PENDENTE (decisione umana)")):
        if r[key]:
            out += ["", f"**{title}.**"] + [f"- {x}" for x in r[key]]
    out += ["", "**Rubrica.**", "", "| Criterio | Punti | Base |", "|---|---|---|"]
    out += [f"| {i['item']} | {i['points']} | {i['basis']} |" for i in q["rubric"]]
    out += [f"| **Totale** | **{sum(i['points'] for i in q['rubric'])}** |", "",
            "**Errori gravi:** " + "; ".join(q["serious_errors"])]
    if q["alternatives_accepted"]:
        out += ["", "**Risposte alternative accettate (da non penalizzare):**"] + [f"- {a}" for a in q["alternatives_accepted"]]
    if q["tool"]:
        out += ["", f"**Uso atteso dello strumento** (`{q['tool']['function']}`):"]
        for c in q["tool"]["calls"]:
            out.append(f"- args `{c['args']}` → {c['expected']}")
        out.append(f"- Da riportare: {', '.join(q['tool']['must_report'])}")
    if q["human_check"]:
        out += ["", "**Verifica umana mirata:** " + " ".join(q["human_check"])]
    if q.get("ai_prechecks"):
        out += ["", "**Pre-verifiche AI già fatte:** " + " ".join(q["ai_prechecks"])]
    return "\n".join(out) + "\n"


def assign_agent_ids():
    """ID neutri D01..D30 in ordine mescolato (seme fisso): il pacchetto agenti non rivela categoria né difficoltà."""
    import random
    order = list(range(len(Q)))
    random.Random(20261116).shuffle(order)
    for pos, idx in enumerate(order, 1):
        Q[idx]["agent_id"] = f"D{pos:02d}"


def main():
    assign_agent_ids()
    meta = {"version": "v2.1-draft", "date": "2026-11-16", "status": "DRAFT - not human-approved, not validated",
            "previous_version": "versions/v2.0_2026-11-16/ (dataset_v2.json sha256 2c484ef3...64ed)", "changelog": "CHANGELOG_v2.md",
            "sources": {"LF2026": "papers/pdf/LF2026_ThiopheneIV__arXiv2605.22427v3.pdf + papers/source/.../thiophene_iv_mdpi.tex",
                        "CHS2024": "papers/pdf/CHS2024_TighterIVBounds__arXiv2302.08758v2.pdf + papers/source/.../BSIV-Bounds.tex"},
            "n_questions": len(Q)}
    (HERE / "dataset_v2.json").write_text(json.dumps({"meta": meta, "questions": Q}, indent=1, ensure_ascii=False),
                                          encoding="utf-8")
    head = ("# Dataset v2.1 — risposte di riferimento (SOLO VALUTATORI)\n\n"
            "*DRAFT v2.1, 2026-11-16, NON approvato da una persona né validato. Generato da `build_dataset_v2.py`: non modificare a mano. **Non consegnare agli agenti "
            "valutati.** Ogni risposta distingue ciò che è supportato dalla fonte, le deduzioni e le scelte di "
            "implementazione. Da rivedere sul PDF.*\n\n")
    (HERE / "REFERENCE_ANSWERS_v2.md").write_text(head + "\n".join(md_reference(q) for q in Q), encoding="utf-8")
    pkg = HERE / "agent_package"
    pkg.mkdir(exist_ok=True)
    qs = ["# Domande — dataset v2 (T1)\n",
          "Fonti disponibili: F. Le Floc'h, *Faster Monotone Implied Volatility Solver*, arXiv:2605.22427 v3 (\"LF2026\"); "
          "J. Choi, J. Huh, N. Su, *Tighter 'uniform bounds for Black–Scholes implied volatility' and the applications to "
          "root-finding*, arXiv:2302.08758 v2 (\"CHS2024\"); per le domande che lo richiedono, lo strumento T1 descritto in "
          "`T1_TOOL_SPEC.md`.\n",
          "Per ogni risposta: paper, pagina del PDF, sezione, numero di equazione/teorema. Distingui ciò che la fonte "
          "afferma, ciò che deduci tu e le scelte di implementazione. Se l'informazione non è nelle fonti, dillo. Per i "
          "numeri prodotti dallo strumento riporta esattamente l'output, senza sostituirlo con calcoli tuoi.\n"]
    for q in sorted(Q, key=lambda q: q["agent_id"]):
        qs.append(f"**{q['agent_id']}.** {q['question']}\n")
    (pkg / "QUESTIONS_v2.md").write_text("\n".join(qs) + "\n", encoding="utf-8")
    print(f"scritte {len(Q)} domande")


if __name__ == "__main__":
    main()
