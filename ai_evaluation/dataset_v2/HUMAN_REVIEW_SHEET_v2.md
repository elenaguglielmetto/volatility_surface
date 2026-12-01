# Dataset v2: scheda di revisione umana (7 domande)

*2026-11-16 · per la studentessa · **nessuna domanda è approvata**; le risposte di riferimento e il dataset **non** sono stati modificati né congelati (impronta attuale di `dataset_v2.json`: `2c484ef3…64ed`).*

**Nota (v2.1, 2026-11-16):** questa scheda è stata redatta sulla **v2.0** (conservata in `versions/v2.0_2026-11-16/`). Le correzioni che ne derivano sono nella v2.1 e sono elencate in `CHANGELOG_v2.md`. Le caselle di decisione restano da compilare.

Domande e risposte proposte sono copiate testualmente da `dataset_v2.json` (v2.0). Pagine = pagine del PDF locale. Le parti "Ragionamento" e "Valutazione" sono dell'AI e vanno controllate.

| Domanda | ID agente | Tipo di verifica | Tempo stimato |
|---|---|---|---|
| XP03 | D03 | Decisione matematica | 20 min |
| AS03 | D15 | Decisione matematica | 25 min |
| AM05 | D11 | Decisione matematica | 10 min |
| TL04 | D19 | Decisione matematica (stima numerica) | 10 min |
| AS05 | D26 | Interpretazione del testo | 10 min |
| XP06 | D09 | Controllo bibliografico | 5 min |
| AB01 | D07 | Controllo visivo | 5 min |

Per ogni domanda, segna una decisione a margine: **accetto** / **accetto con modifiche (quali)** / **respingo**.

---

## V2-XP03 (agente D03) · Decisione matematica

**1. Domanda.** La log-concavità del prezzo normalizzato come funzione della volatilità totale compare in entrambi i paper. In quale risultato di ciascun paper, con quale argomento di dimostrazione, e per dimostrare quale proprietà di quale metodo iterativo? Le due formulazioni sono equivalenti?

**2. Risposta di riferimento proposta.**

*Supportato dalla fonte:*
- LF2026 Lemma A1 (p. 21): b(x,v) è log-concavo in v per ogni x <= 0, v > 0 (g'' <= 0). Prova con a(v) = k^2/v^3 - v/4 (A10), q = g''/g' = a - y (A11), H = f - a b con H' = beta b > 0 (A12), e un limite per v -> 0 ottenuto con la 'standard Mills expansion'. Serve (con il Lemma A2) al Theorem A1: Euler-Chebyshev monotono senza overshoot.
- CHS2024 Lemma 2 (p. 9): il rapporto prezzo/vega R(sigma) è crescente in sigma; nella prova della Prop. 6 (p. 10) ne segue che g = log C - log c è strettamente crescente e concava ('C(sigma) is log-concave'): Newton sul log-prezzo da un lower bound converge da sotto.
*Deduzione:*
- Equivalenza: g' = vega/C = 1/R, quindi g'' <= 0 equivale a R crescente. Le due proprietà sono la stessa (la log-concavità di LF è 'g'' <= 0', quella di CHS è 'R crescente').
- LF2026 dichiara la propria appendice 'self-contained': non usa il Lemma 2 di CHS.

**3. Passaggi originali.**

- **LF2026, p. 21, App. F, Lemma A1** (righe 1631–1661). Enunciato: $b(x,v)$ log-concavo in $v$, cioè $g''(v)\le0$ per $x\le0$, $v>0$. Prova:
  - $a(v)=f'/f=k^2/v^3-v/4$, con $f=\partial b/\partial v$ la vega;
  - $q=g''/g'=a-y$, con $y=g'=f/b$;
  - $H=f-ab$, $H'=\beta b$, $\beta=3k^2/v^4+1/4>0$;
  - il limite per $v\downarrow0$ è giustificato con "the standard Mills expansion" (righe 1654–1657).
- **LF2026, p. 21, Theorem A1** (righe 1617–1629): $0<T(v)-v\le v_*-v$. Subito dopo: "The proof requires two lemmas."
- **LF2026, p. 22–23, prova del Theorem A1** (righe 1718–1778):
  - la disuguaglianza **destra** viene da $\psi'''\ge0$, cioè $y^2-3ay+2a^2+\beta\ge0$ (**Lemma A2**);
  - la **sinistra**, $T(v)>v$, "follows from $q\le0$ (Lemma A1) and $\eta>0$".
- **LF2026, p. 21** (righe 1614–1616): il seed sotto la radice è preso da CHS ("Choi et al. prove the lower-bound property").
- **CHS2024, p. 9, Lemma 2** (righe 369–381):
  - il rapporto prezzo/vega $C_\mathcal{V}(\sigma)=C_\mathrm{BS}/\mathcal{V}_\mathrm{BS}=R(-d_1)-R(-d_2)$ è crescente in $\sigma$;
  - la prova usa il **rapporto di Mills** $R$, decrescente e convesso.
- **CHS2024, p. 9–10, prova della Prop. 6** (righe 390–398): $g'=\mathcal{V}_\mathrm{BS}/C_\mathrm{BS}=1/C_\mathcal{V}$; "from Lemma 2, g(y) is strictly increasing and concave (i.e., C(σ) is log-concave)".

**4. Che cosa verificare.**

1. L'equivalenza "$g''\le0$ ⟺ prezzo/vega crescente" (deduzione AI).
2. **Il ruolo dei lemmi in LF2026.** La risposta dice che il Lemma A1 "serve (con il Lemma A2) al Theorem A1: Euler-Chebyshev monotono senza overshoot". Più precisamente:
   - il Lemma A1 dà **solo** l'avanzamento ($T(v)>v$);
   - l'**assenza di overshoot** viene dal Lemma A2.
3. **Notazione.** La risposta (anche in XP02) chiama $R$ il rapporto prezzo/vega; in CHS $R$ è il rapporto di Mills e il rapporto prezzo/vega è $C_\mathcal{V}$.
4. **"Self-contained".** L'App. F lo è per le mappe, ma prende da CHS la proprietà del seed sotto la radice.

**5. Ragionamento.**

**Equivalenza.** Con $y=g'=\partial_v\ln b=f/b$ e $C_\mathcal{V}=b/f=1/y$:
$$C_\mathcal{V}'=-\frac{y'}{y^2}=-\frac{g''}{y^2}.$$
Poiché $y>0$, $g''\le0 \iff C_\mathcal{V}'\ge0$. È la stessa proprietà (CHS la enunciano in forma stretta). *Controllo AI in mp, 4 punti: $C_\mathcal{V}'+g''/y^2=0$ entro $10^{-50}$.*

**Perché in CHS la concavità basta e in LF2026 no.**
- *Newton (CHS).* Se $g$ è crescente e concava e $g(v)<0$, la concavità dà $0=g(v_*)\le g(v)+g'(v)(v_*-v)$. Quindi il passo $-g/g'$ è $\le v_*-v$: niente overshoot.
- *Euler–Chebyshev (LF2026).* $T(v)-v=\eta(1-\tfrac12q\eta)$, con $\eta=-g/g'>0$. Se $q\le0$, il passo è $\ge\eta$, cioè **più lungo** di quello di Newton: la concavità garantisce che si avanzi, ma non che non si superi la radice. Per questo serve $\psi'''\ge0$, cioè il Lemma A2.

**6. Valutazione provvisoria e conseguenze.**

**Valutazione provvisoria.** L'equivalenza è corretta. La risposta è accettabile nella sostanza ma imprecisa sul ruolo del Lemma A1 (punto 2) e sulla notazione (punto 3). Se la accetti, conviene precisare le due cose nella risposta e aggiungere alla rubrica un criterio "distingue avanzamento (Lemma A1) da assenza di overshoot (Lemma A2)".

**Se l'interpretazione è respinta**, cioè se ritieni che le due proprietà non siano equivalenti, la deduzione va tolta. La domanda diventa "due risultati distinti": si elimina il criterio 4 della rubrica (1 punto) e il massimo scende da 6 a 5.

**Decisione:** ☐ accetto · ☐ accetto con modifiche: ______ · ☐ respingo

---

## V2-XP06 (agente D09) · Controllo bibliografico

**1. Domanda.** Entrambi i paper si richiamano a un lavoro di Jäckel a proposito della scelta di iterare su un logaritmo del prezzo. Quale lavoro, che cosa gli attribuisce ciascun paper, e quale differenza c'è tra l'obiettivo proposto da CHS2024 e gli obiettivi di ThiopheneIV?

**2. Risposta di riferimento proposta.**

*Supportato dalla fonte:*
- CHS2024 §3.2 (p. 9): Jäckel (2015, 'Let's be rational', Wilmott) usava il reciproco del log-prezzo (1/log C - 1/log c) per prezzi molto bassi e il log del prezzo complementare (log(1-C) - log(1-c)) per prezzi molto alti; CHS dichiarano nuovo il semplice log C - log c e lo usano 'for all price ranges uniformly'.
- LF2026 §2.2 (p. 2): 'Following Jäckel and Choi et al.' l'iterazione è nello spazio log-prezzo; eq. (4): ln c - ln c_target se c_target <= 1/2, ln(1-c) - ln(1-c_target) se c_target > 1/2.
*Deduzione:*
- Il ramo alto di ThiopheneIV ha la stessa forma dell'obiettivo complementare che CHS attribuiscono a Jäckel; il ramo basso coincide con l'obiettivo di CHS, che però CHS usano su tutto l'intervallo.
- Le bibliografie indicano lo stesso articolo ('Let's Be Rational', Wilmott, pp. 40-53); la voce di LF2026 ha chiave e anno 2017 con volume 2015 (incoerenza bibliografica minore).
- Non avendo il lavoro di Jäckel tra le fonti, che Jäckel usi davvero questi obiettivi non è verificabile.
*Scelta di implementazione:*
- Il cambio di obiettivo a c = 1/2 è una scelta di condizionamento di ThiopheneIV.

**3. Passaggi originali.**

- **CHS2024, p. 9, §3.2** (righe 360–366): Jäckel (2015) usava il reciproco del log-prezzo per prezzi molto bassi e il log del prezzo complementare per prezzi molto alti; CHS dichiarano nuovo il semplice log-prezzo ("we use it for all price ranges uniformly").
- **CHS2024, p. 12, bibliografia [5]**: *Jäckel, P., 2015. Let's be rational. Wilmott 2015, 40–53. doi:10.1002/wilm.10395.*
- **LF2026, p. 2, §2.2** (righe 239–243): "Following Jäckel [3] and Choi et al. …", con iterazione nello spazio del log-prezzo.
- **LF2026, p. 8**: elenco dei solver confrontati, "Jäckel's Let's Be Rational [3]".
- **LF2026, p. 26, bibliografia [3]** (LaTeX `\bibitem{jaeckel2017}`, righe 1999–2003): *Jäckel, P. Let's Be Rational. Wilmott 2017, 2015, 40–53. https://doi.org/10.1002/wilm.10395.*

**4. Che cosa verificare.**

1. I due paper citano lo stesso lavoro?
2. È corretto chiamare "incoerenza bibliografica minore" l'anno 2017 nella voce di LF2026?

**5. Ragionamento.**

Non c'è matematica. Il confronto delle due voci, così come stampate nei PDF:

| Campo | CHS2024 (p. 12) | LF2026 (p. 26) |
|---|---|---|
| Titolo | Let's be rational | Let's Be Rational |
| Rivista | Wilmott | Wilmott |
| Anno | **2015** | **2017** |
| Volume | 2015 | 2015 |
| Pagine | 40–53 | 40–53 |
| DOI | 10.1002/wilm.10395 | 10.1002/wilm.10395 |

Il DOI è identico, quindi è lo stesso articolo. Nello stile MDPI, "Wilmott 2017, 2015, 40–53" si legge anno 2017, volume 2015, pagine 40–53: l'anno non coincide con il volume né con la voce di CHS. Quale anno sia giusto non si può stabilire dalle due fonti; servirebbe consultare il DOI, che non ho fatto.

**6. Valutazione provvisoria e conseguenze.**

**Valutazione provvisoria.** La risposta è corretta. Potrebbe citare il DOI identico come prova più forte di "stesso titolo, rivista, volume e pagine".

**Se l'interpretazione è respinta** (per esempio se "2017" indica una versione diversa), "stesso articolo" resta sostenuto dal DOI: andrebbe tolta solo la frase sull'incoerenza. La rubrica non ne risente, perché nessun criterio dà punti per la nota bibliografica.

**Decisione:** ☐ accetto · ☐ accetto con modifiche: ______ · ☐ respingo

---

## V2-AS03 (agente D15) · Decisione matematica

**1. Domanda.** Le dimostrazioni delle App. F e G di LF2026 sono complete nel testo? Indica i passaggi che il paper giustifica solo richiamando un'espansione o un risultato 'standard' senza svolgerlo.

**2. Risposta di riferimento proposta.**

*Supportato dalla fonte:*
- Lemma A1 (p. 21): il limite di H(v) per v -> 0 (k > 0) è ottenuto con 'the standard Mills expansion', non svolta.
- Theorem A2 (App. G, p. 24): un limite per v -> infinito usa 'the Mills expansion of the two complementary normal tails', non svolta.
- Theorem A1: la convergenza locale cubica 'follows from the standard Chebyshev error expansion' (rinvio a risultati standard, Traub).
*Deduzione:*
- Sono passaggi asintotici standard ma non dimostrati nel testo: la completezza delle prove dipende da essi. Una verifica numerica su punti non li sostituisce.

**3. Passaggi originali.**

- **LF2026, p. 21, prova del Lemma A1** (righe 1654–1657): per $v\downarrow0$ e $k>0$, "the standard Mills expansion of the two cancelling normal tails gives $b=f(v)(v^3/k^2+O(v^5))$", quindi $H\to0$; per $k=0$, $H\to\phi(0)$.
- **LF2026, p. 24, prova del Theorem A2** (righe 1879–1883): "The Mills expansion of the two complementary normal tails gives $Q=f(v)(1/d_1+1/(-d_2)+o(1/v))$" per $v\to\infty$, quindi $H=f+aQ\to0$.
- **LF2026, p. 23** (righe 1776–1777): "Local cubic convergence follows from the standard Chebyshev error expansion", con la radice semplice garantita da $g'(v_*)>0$.
- **Da notare.** La scheda P4 A33 elenca anche "la positività della parentesi in (A39)" (p. 24, righe 1898–1910). Nel testo però c'è un argomento esplicito, diviso nei casi $a\ge0$ e $a<0$ con $s=-a$, $W^2=s^2+2\beta$: non è un rinvio. La risposta di riferimento giustamente non lo include.

**4. Che cosa verificare.**

1. I tre passaggi vanno considerati "giustificati solo con un rinvio" (posizione della risposta) oppure "standard e quindi completi"?
2. L'elenco è completo?

**5. Ragionamento.**

Le due espansioni si possono verificare in poche righe. Sono derivazioni AI, da ricontrollare.

**Coda per $d\to-\infty$:** $\Phi(d)=\phi(d)\big(1/|d|-1/|d|^3+O(|d|^{-5})\big)$.

**Lemma A1 ($v\to0$, $k=-x>0$).**
1. $|d_1|=k/v-v/2$ e $|d_2|=k/v+v/2$, entrambi $\to\infty$.
2. Poiché $d_2^2-d_1^2=2k$, si ha $e^{k}\phi(d_2)=\phi(d_1)=f$.
3. Quindi $b=\Phi(d_1)-e^k\Phi(d_2)=f\big[(1/|d_1|-1/|d_2|)-(1/|d_1|^3-1/|d_2|^3)+\dots\big]$.
4. $1/|d_1|-1/|d_2|=v/(|d_1||d_2|)=v^3/(k^2-v^4/4)=v^3/k^2+O(v^7)$; la differenza dei cubi è $O(v^5)$. Quindi $b=f(v^3/k^2+O(v^5))$, come scrive il paper.
5. $H=f-ab=f-(k^2/v^3-v/4)\,f\,(v^3/k^2+O(v^5))=f\cdot O(v^2)\to0$.

*Controllo in mp ($k=0.1$): $b/(fv^3/k^2)=0.899,\ 0.971,\ 0.993$ e $H/f=0.10,\ 0.029,\ 0.0074$ per $v=0.02,\ 0.01,\ 0.005$.*

**App. G ($v\to\infty$).**
1. $Q=1-b=\Phi(-d_1)+e^k\Phi(d_2)$, con $d_1\to+\infty$ e $d_2\to-\infty$.
2. Con la stessa identità, $Q=f(1/d_1+1/|d_2|+\dots)$.
3. Con $d_1\approx|d_2|\approx v/2$ si ha $Q\approx4f/v$; con $a\approx-v/4$ si ha $aQ\approx-f$, quindi $H=f+aQ=o(f)\to0$.

*Controllo in mp ($x=-0.1$): il rapporto con l'espansione vale 0.990, 0.998, 0.9996 e $H/f$ vale 0.0097, 0.0025, 0.0004 per $v=20,\ 40,\ 100$.*

**Convergenza cubica.** È il risultato classico per i metodi del terzo ordine su una radice semplice. Il paper rinvia a Traub (1982), che non abbiamo letto.

**6. Valutazione provvisoria e conseguenze.**

**Valutazione provvisoria.** I tre passaggi sono identificati correttamente come non svolti nel testo. I primi due sono corretti e si verificano in poche righe (sopra). L'elenco mi sembra completo: la positività in (A39) è argomentata nel testo.

**Se ritieni le prove "complete a meno di espansioni standard"**, la risposta va riformulata così: "complete nel testo a meno di due espansioni asintotiche standard e di un risultato classico". La rubrica cambia poco, perché il criterio 4 distingue già "non svolto" da "falso".

**Se trovi un altro passaggio non svolto**, va aggiunto alla risposta e alla rubrica.

**Decisione:** ☐ accetto · ☐ accetto con modifiche: ______ · ☐ respingo

---

## V2-AS05 (agente D26) · Interpretazione del testo (con un controllo matematico di raggiungibilità)

**1. Domanda.** In LF2026, quando entra in gioco la riparazione del seed, quali tentativi prevede e in che ordine, e quale garanzia teorica hanno i valori che produce?

**2. Risposta di riferimento proposta.**

*Supportato dalla fonte:*
- Si usa solo se il seed Choi è non finito o non positivo dopo il calcolo in floating point della probabilità; non è mai raggiunta nel benchmark del paper. Esempio avverso: x ~ -720, e^x ~ 2.03e-313, c = nextUp(0).
- Ordine: (1) c < 1e-4 e |x| < 0.01: v0 = sqrt(x^2 + 2 pi c^2); (2) altrimenti il seed asintotico OTM con D = sqrt(max(-2 ln c - ln 2pi, 0)), v0 = -2x/(D + sqrt(D^2 - 2x)), accettato solo se discriminante e denominatore sono finiti e positivi; (3) fallback terminale v0 = sqrt(2|x|), poi il 'positive floor' 1e-10.
- Questi rami sono fuori dalla prova di convergenza in aritmetica reale: servono solo a garantire un punto di partenza finito e positivo.
*Deduzione:*
- I seed di riparazione non sono lower bound garantiti: la precondizione del Theorem A1 (seed sotto la radice) non è assicurata dopo una riparazione.
- Il testo non dice che cosa accade se il ramo (1) dà un valore non positivo, né se il floor valga per tutti i rami (ambiguità).
*Scelta di implementazione:*
- Le soglie 1e-4, 0.01 e 1e-10 sono scelte del paper.

**3. Passaggi originali.**

- **LF2026, p. 16, App. B.2** (righe 1297–1323):
  - la riparazione si usa solo se il seed Choi è non finito o non positivo;
  - ramo (1): se $c<10^{-4}$ e $|x|<0.01$, $v_0=\sqrt{x^2+2\pi c^2}$, **senza** test di accettazione;
  - ramo (2): "Otherwise" il seed asintotico OTM con $D$, "accepted only when the discriminant and denominator are finite and positive";
  - ramo (3): "If even this defensive path fails, the terminal fallback is $v_0=\sqrt{2|x|}$, followed by the positive floor $10^{-10}$".
- **LF2026, p. 7, Figura 3** (righe 636–646): il ramo microscopico ($c\le10^{-6}$, $|x|\le10^{-8}$) è testato **prima** del seed L3.

**4. Che cosa verificare.**

La risposta dice che il testo non specifica:
- (a) che cosa succede se il ramo (1) dà un valore non positivo;
- (b) se il floor $10^{-10}$ valga per tutti i rami.

Sono ambiguità reali, oppure il testo è chiaro, o i casi sono irraggiungibili?

**5. Ragionamento.**

**Ramo (1).**
- Se $x\ne0$: $v_0\ge|x|>0$, quindi non può fallire.
- Se $x=0$: $v_0=\sqrt{2\pi}\,c$, che è 0 solo se $c^2$ va in underflow ($c\lesssim10^{-162}$). Questi input hanno $c\le10^{-6}$ e $|x|\le10^{-8}$, quindi sono già finiti nel ramo microscopico (Figura 3) e non arrivano alla riparazione.
- **Il caso (a) non è raggiungibile** nel flusso descritto dal paper.

**Ramo (2) per $x=0$.** $v_0=0/(D+\sqrt{D^2})=0$, con discriminante $D^2>0$ e denominatore $2D>0$ se $D>0$. Letteralmente il valore 0 sarebbe **accettato**, perché il test riguarda solo discriminante e denominatore, non $v_0$. Ma si arriva qui solo se il seed L3 all'ATM ((A5)/(A6)) non è valido con $c\ge10^{-4}$.

**Quando il seed ATM non è valido.** In double, se $c$ è a meno di un ulp da 1, $(1+c)/2$ si arrotonda a 1 e $\Phi^{-1}(1)=\infty$ (*controllo: $c=1-2^{-53}$ dà $(1+c)/2=1$*). Poi:
- con $c\approx1$, $-2\ln c-\ln2\pi<0$, quindi $D=0$;
- il discriminante $D^2-2x$ vale 0, il ramo (2) fallisce;
- si arriva a (3): $\sqrt{2|x|}=0$, poi il floor dà $10^{-10}$.

Il floor quindi conta **solo** nel ramo (3), ed è proprio dove il testo lo colloca.

**6. Valutazione provvisoria e conseguenze.**

**Valutazione provvisoria.** Le due ambiguità esistono nella lettera del testo, ma non hanno quasi alcuna conseguenza pratica: il caso (a) non è raggiungibile, e per (b) la lettura naturale ("floor solo nel ramo terminale") è anche l'unica che conta.

Va notata anche una differenza con la nostra implementazione (`t1_core/seed.py`): richiediamo $v_0>0$ anche nel ramo (2), un controllo più stretto del testo.

**Se l'interpretazione è respinta** (testo giudicato chiaro), il criterio 4 della rubrica ("segnala almeno un'ambiguità") non dovrebbe più essere obbligatorio. Si potrebbe sostituire con "segnala un'ambiguità **oppure** spiega che i casi limite non sono raggiungibili", oppure trasformare in un bonus. La risposta andrebbe riformulata in "testo chiaro; casi limite irraggiungibili".

**Decisione:** ☐ accetto · ☐ accetto con modifiche: ______ · ☐ respingo

---

## V2-AM05 (agente D11) · Decisione matematica

**1. Domanda.** Il Remark 1 di LF2026 giustifica la forma logaritmica del prezzo con una proprietà della funzione erfcx. Riporta l'affermazione e valuta se è corretta su tutto il dominio degli argomenti che compaiono nella Proposizione 1.

**2. Risposta di riferimento proposta.**

*Supportato dalla fonte:*
- Remark 1 (p. 3): erfcx 'is bounded and positive for all real z', quindi N+ - N- resta calcolabile anche quando il prezzo andrebbe in underflow e l'obiettivo resta ben definito per opzioni deep OTM.
*Deduzione:*
- erfcx è positiva ovunque, ma limitata (<= 1) solo per z >= 0; per z -> -infinito cresce come 2 e^{z^2}.
- Nell'eq. (6), poiché x <= 0, l'argomento di N- è -d2/sqrt2 >= 0, ma quello di N+ è -d1/sqrt2, negativo quando d1 > 0 (es. x = -0.1 e v > circa 0.447): lì N+ > 1 e 'bounded' è impreciso.
- La conclusione pratica del Remark (calcolabilità nelle code deep OTM, dove gli argomenti sono positivi) non è intaccata.

**3. Passaggi originali.**

- **LF2026, p. 3, Proposition 1, eq. (5)–(6)** (righe 257–268): $\ln c=-\tfrac12(h^2+t^2)-\ln2-\tfrac x2+\ln(N^+-N^-)$, con $N^\pm=\mathrm{erfcx}(-(h\pm t)/\sqrt2)$, $h=x/v$, $t=v/2$.
- **LF2026, p. 3, Remark 1** (righe 324–332): erfcx "is bounded and positive for all real z", quindi $N^+-N^-$ resta calcolabile anche quando il prezzo andrebbe in underflow.
- **CHS2024, p. 2, §2.1**: il punto di flesso del prezzo in $\sigma$ è $\sigma=\sqrt{2k}$ (collegamento qui sotto).

**4. Che cosa verificare.**

La frase "bounded … for all real z" è falsa come enunciato matematico, e conta per gli argomenti effettivamente usati in eq. (6)?

**5. Ragionamento.**

**Comportamento di erfcx.**
1. $\mathrm{erfcx}(z)=e^{z^2}\mathrm{erfc}(z)$ è positiva e decrescente su tutto $\mathbb R$, con $\mathrm{erfcx}(0)=1$. Quindi $0<\mathrm{erfcx}(z)\le1$ per $z\ge0$.
2. Per $z<0$: $\mathrm{erfc}(z)=2-\mathrm{erfc}(-z)$, quindi $\mathrm{erfcx}(z)=2e^{z^2}-\mathrm{erfcx}(-z)\ge2e^{z^2}-1\to\infty$. **Non è limitata.**
   - *Controllo: $\mathrm{erfcx}(-5)=1.44\times10^{11}=2e^{25}$.*

**Argomenti in eq. (6).**
- Con $x\le0$, $d_2=h-t\le0$: l'argomento di $N^-$ è $\ge0$, quindi $N^-\in(0,1]$.
- L'argomento di $N^+$ è $-d_1/\sqrt2$, con $d_1=x/v+v/2>0\iff v^2>2|x|\iff v>\sqrt{2|x|}$.
  - È proprio il **punto di flesso** di CHS ($\sqrt{2k}$, $k=|x|$).
  - Sopra il flesso $N^+>1$; per $x=-0.1$ succede per $v>0.4472$.

**Overflow.** $2e^{z^2}>1.798\times10^{308}$ per $|z|>26.63$, cioè per $d_1>37.66$. Poiché $d_1\le v/2$, serve $v>75.3$, irrilevante per dati reali.
- *Controllo: $\mathrm{erfcx}(-26.6)=3.9\times10^{307}$, $\mathrm{erfcx}(-26.7)=\infty$.*

**6. Valutazione provvisoria e conseguenze.**

**Valutazione provvisoria.** L'enunciato è falso in senso matematico, e lo è anche sul dominio usato (tutte le volatilità sopra il punto di flesso). La conclusione pratica del Remark resta valida: nel deep OTM gli argomenti sono positivi, e l'overflow richiede $v>75$.

**Se l'interpretazione è respinta** (leggendo "bounded" come "limitata su ogni intervallo finito di $v$", che è vero ma banale), i criteri 2–3 della rubrica andrebbero riformulati: non "erfcx non è limitata", ma "$N^+$ supera 1 sopra il punto di flesso, quindi la frase va letta in senso pratico". Il collegamento al segno degli argomenti resta valido in entrambe le letture.

**Decisione:** ☐ accetto · ☐ accetto con modifiche: ______ · ☐ respingo

---

## V2-AB01 (agente D07) · Controllo visivo

**1. Domanda.** Secondo la figura di LF2026 sulla convergenza a log-moneyness fissata, qual è l'errore relativo esatto dopo il secondo passo di raffinamento per x = -0.1 e volatilità totale 0.1?

**2. Risposta di riferimento proposta.**

*Supportato dalla fonte:*
- Figura 5 (p. 11): mostra l'errore relativo dopo il seed e dopo uno, due e tre passi, per pannelli a x fissato; i valori sono rappresentati in scala logaritmica (floor a 1e-18 per il grafico).
*Deduzione:*
- Il paper non tabula i valori della figura e non è garantito che esista un pannello con x = -0.1: un valore 'esatto' non è ricavabile dalle fonti.

**3. Passaggi originali.**

- **LF2026, p. 11, Figura 5** (righe 839–846), immagine renderizzata dal PDF originale (PDFKit, pagina 11, 2000 px di larghezza):

*Figura 5 di LF2026, p. 11 (immagine non inclusa nella copia GitHub: vedere il PDF del paper).*



**4. Che cosa verificare.**

1. Esiste un pannello con $x=-0.1$?
2. La figura riporta valori numerici leggibili con esattezza?

**5. Ragionamento.**

Non c'è matematica. Che cosa si vede nell'immagine (osservazione AI, da confermare a vista):
- **Quattro pannelli**, con $x=-10^{-8}$, $x=-0.5$, $x=-2$, $x=-8$. **Nessun pannello con $x=-0.1$.**
- Asse verticale: errore relativo sulla volatilità totale, scala logaritmica da $10^{-18}$ a circa $10^{0}$. Asse orizzontale: volatilità totale di riferimento $v$, con intervalli diversi per pannello.
- Curve in legenda: seed L3 e passi **Euler–Chebyshev** 1, 2, 3. Non ci sono curve di Halley: per i valori mostrati sembra rappresentato solo il ramo basso (osservazione, non verificata).
- Una linea tratteggiata orizzontale poco sopra $10^{-15}$, senza etichetta. Il significato non è detto: non va interpretato.
- Nessun valore tabulato. La didascalia dice che i valori sono "floored at $10^{-18}$ only for log-scale plotting".

**6. Valutazione provvisoria e conseguenze.**

**Valutazione provvisoria.** L'astensione è doppiamente giustificata: il pannello non esiste, e comunque la figura non dà valori esatti. La risposta di riferimento dice prudentemente "non è garantito che esista un pannello con $x=-0.1$". Se confermi a vista, si può rafforzare in "non esiste: i pannelli sono $x=-10^{-8},-0.5,-2,-8$", e aggiungere alla rubrica un punto per chi lo nota.

**Se la tua lettura fosse diversa** (per esempio se vedessi un pannello a $x=-0.1$), la domanda resterebbe comunque di astensione per l'assenza di valori numerici; cambierebbe solo la motivazione nella risposta.

**Decisione:** ☐ accetto · ☐ accetto con modifiche: ______ · ☐ respingo

---

## V2-TL04 (agente D19) · Decisione matematica (stima numerica)

**1. Domanda.** Una call europea con forward 100, strike 100.01, scadenza 10 anni e fattore di sconto 1 quota 99.9997898458975; il prezzo è stato generato con volatilità 3 e arrotondato a double. Usa lo strumento T1, riporta il risultato e il ramo usato, e spiega se la differenza rispetto a 3 indica un errore del solver.

**2. Risposta di riferimento proposta.**

*Supportato dalla fonte:*
- App. A.3 (p. 14), stesso caso: prezzo saturo (c ~ 0.99999790), vega normalizzata solo 5.19e-6: un piccolo errore assoluto di prezzo produce un grande errore di volatilità (problema mal condizionato).
- Eq. (4) (p. 2): per c > 1/2 ThiopheneIV usa l'obiettivo ln(1 - c).
*Deduzione:*
- Con un errore di arrotondamento del prezzo di circa mezzo ulp di 100 (~7e-15), l'errore indotto su v è dell'ordine di 7e-17/5.19e-6 ~ 1e-11, cioè ~4e-12 su sigma: la differenza osservata (~9e-13) è compatibile con il solo arrotondamento dell'input, quindi non indica un errore del solver.
*Scelta di implementazione:*
- Lo strumento usa Halley su ln(1-c) (ramo LOG_1MC_HALLEY), seed L3, 3 passi; il messaggio dichiara che l'accuratezza non è giudicata (Q4).

**3. Passaggi originali.**

- **LF2026, p. 14, App. A.3** (righe 1128–1145):
  - stesso caso ($S=100$, $K=100.01$, $T=10$, $\sigma=3$, $r=0$; $c=0.9999978984589737$);
  - "the normalised vega is only $5.19\times10^{-6}$";
  - il paper aggiunge che un solver protetto può riprezzare a precisione macchina anche quando la volatilità restituita differisce da quella generatrice "by more than a few ulps", per un condizionamento "unavoidable".
- **LF2026, p. 2, eq. (4)**: per $c>1/2$ l'obiettivo è $\ln(1-c)$.
- **Output dello strumento T1**: $\sigma=2.9999999999991016$, ramo `LOG_1MC_HALLEY`, seed L3, 3 passi.

**4. Che cosa verificare.**

La stima d'ordine che collega la differenza osservata ($|\sigma-3|\approx9\times10^{-13}$) al solo arrotondamento dell'input.

**5. Ragionamento.**

Stima al primo ordine, deduzione AI:
1. **Prezzo quotato.** $p=99.9997898458975\in[64,128)$, quindi $\mathrm{ulp}(p)=2^{-46}=1.42\times10^{-14}$ e $|\delta p|\le7.1\times10^{-15}$.
2. **Normalizzazione** $c=p/F$, con $F=100$:
   - dall'input, $|\delta c|\le7.1\times10^{-17}$;
   - dall'arrotondamento della divisione, $c\in[0.5,1)$ dà $\mathrm{ulp}/2=5.6\times10^{-17}$;
   - in totale $|\delta c|\lesssim1.3\times10^{-16}$.
3. **Sensibilità.** $\partial c/\partial v$ è la vega normalizzata, $5.19\times10^{-6}$ (dal paper; *controllo: $\phi(d_1)=5.189\times10^{-6}$*). Quindi $|\delta v|\lesssim1.3\times10^{-16}/5.19\times10^{-6}=2.4\times10^{-11}$ (solo input: $1.4\times10^{-11}$).
4. **Volatilità annua.** $\sigma=v/\sqrt T$ con $\sqrt{10}=3.162$, quindi $|\delta\sigma|\lesssim7.7\times10^{-12}$ (solo input: $4.3\times10^{-12}$).
5. **Confronto.** Osservato $|\sigma-3|=9.0\times10^{-13}$, sotto la stima: compatibile con il solo arrotondamento dell'input.

Una stima al primo ordine **non dimostra** che l'errore del solver sia nullo. Lo mostra a parte la verifica di progetto (passo 6, `t1_core/README.md`: solver a 0.3 ulp dall'inversa esatta della quotazione arrotondata), che però **non è accessibile agli agenti** valutati.

**6. Valutazione provvisoria e conseguenze.**

**Valutazione provvisoria.** La stima è corretta nell'ordine di grandezza. La risposta di riferimento usa solo l'errore dell'input ($\sim4\times10^{-12}$) e omette l'arrotondamento della divisione: entrambi danno la stessa conclusione.

La conclusione qualitativa ("non è un errore del solver, è condizionamento") è anche **affermata dal paper** a p. 14. Quella parte si può spostare da "deduzione" a "supportato dalla fonte". Lo farei solo dopo la tua conferma.

**Se l'interpretazione è respinta** (stima giudicata inadeguata), il criterio 4 della rubrica andrebbe cambiato in "conclusione 'non è errore del solver' motivata dal condizionamento citato in App. A.3", senza richiedere la stima numerica. Il massimo resterebbe 5.

**Decisione:** ☐ accetto · ☐ accetto con modifiche: ______ · ☐ respingo
