# Report di verifica — Scheda ThiopheneIV, Parte 2 (Prop. 1–3, decomposizione erfcx, derivate)

*2026-11-13. Report dei controlli **automatici e dell'assistente AI**. La scheda è stata poi ricontrollata dalla studentessa sul PDF.*

## 1. Fonti

Sono le stesse della Parte 1 (report Parte 1, §1). Nessun nuovo download.

| Oggetto | SHA-256 | Esito |
|---|---|---|
| PDF v3 del progetto | `868e062e397c70afd65d839e023a43c205fb07e6d509ec7c09e5e8f528b65119` | Invariato |
| `thiophene_iv_mdpi.tex` | `400922c26df55f6bd97f64418565b70706add99e16fca5b748587509908c35ad` | Invariato |

Pagine coperte: p. 3–6 del PDF (§2.2 dopo l'eq. (4), §3.1). Ci sono anche riferimenti puntuali a p. 8 (A10) e p. 22 (C12).

## 2. Controlli automatici (`method_specs/tools/check_spec.py`)

| | Esito |
|---|---|
| Voci con ancora | 15 (S16–S30), tutte trovate sulla pagina citata |
| Blocchi LaTeX | 13, in 7 voci (S16, S17, S18, S19, S26, S27, S29): tutti identici al sorgente e dentro le righe dichiarate. Coprono le eq. (5)–(13) e le identità delle due dimostrazioni |
| **Controlli falliti** | **0** |
| Parte 1, rilanciata per controllo | 0 falliti |

**Prova negativa.** Su una copia della Parte 2 sono stati introdotti tre errori:
- segno sbagliato nell'eq. (10);
- segno sbagliato nell'argomento di $M^+$, eq. (8);
- pagina sbagliata in S30.

Lo script li ha rilevati tutti (5 controlli falliti).

**Che cosa i controlli automatici NON dimostrano** (come nella Parte 1):
- la correttezza matematica delle formule del paper;
- che la scheda non abbia omesso qualcosa;
- che le parafrasi dicano la stessa cosa del testo;
- i numeri di riga citati senza un blocco di formula: S20–S25, S28, S30, A09–A14. Questi li ha controllati l'AI leggendo il `.tex`.

## 3. Controlli dell'assistente AI (non valgono come verifica)

Fatti in multiprecisione (mpmath, 60 cifre). Punti casuali con $x\in[-5,0]$ (10% con $x=0$) e $v\in[0.03,5]$.

| Formula | Confronto | Punti | Differenza massima |
|---|---|---|---|
| Eq. (5) | contro $\ln$ dell'eq. (3) | 300 | $7\times10^{-55}$ (assoluta) |
| Eq. (7) | contro $\ln(1-c)$ calcolato direttamente | 300 | $3\times10^{-58}$ (assoluta) |
| Eq. (9) | contro $d\ln c/dv$ numerica | 300 | $3\times10^{-55}$ (relativa) |
| Eq. (10) | contro rapporto delle derivate numeriche | 300 | $8\times10^{-52}$ |
| Eq. (11) | idem, derivata terza | 300 | $1.5\times10^{-48}$ |
| Eq. (12) | contro $d\ln(1-c)/dv$ numerica | 271 | $2\times10^{-60}$ |
| Eq. (13) | idem, rapporto | 271 | $2\times10^{-60}$ |

Per le eq. (12)–(13) sono esclusi i punti con $c<10^{-8}$. Lì $\ln(1-c)$ è quasi costante e la differenziazione numerica non è affidabile, nemmeno a 60 cifre.

**Controllo della Remark 1:** $\operatorname{erfcx}(-5)\approx1.44\times10^{11}$ e $\operatorname{erfcx}(-27)\approx8\times10^{316}$. Quindi erfcx **non** è limitata per $z<0$ (A09).

Questi sono confronti numerici su punti campione, **non dimostrazioni**. Lo script usato è temporaneo e non è stato salvato nel progetto, perché non fa parte del metodo.

## 4. Problemi trovati nel paper

| ID | Problema | Gravità per l'implementazione |
|---|---|---|
| **A09** | Remark 1, p. 3: "erfcx è limitata per ogni $z$ reale" è **falso per $z<0$** (cresce come $2e^{z^2}$). L'overflow di $N^+$ richiederebbe però $v\gtrsim75$ | Bassa in pratica; **errore di enunciato** da far controllare a una persona |
| A10 | Remark 1 ("calcolabile") va letto insieme a §4.1, p. 8 (cancellazione di $N^+-N^-$ vicino all'ATM) | Media: va gestito nelle protezioni (C11) |
| A11 | Le eq. (10)–(11) non sono dimostrate ("follow by differentiating … and simplifying") | Media: abbiamo solo un controllo numerico |
| A12 | Il percorso "erfcx/log" dei test passa da $\beta$ e poi divide per $\sqrt{e^x}$: non è letteralmente l'eq. (5) | Bassa; riguarda l'interpretazione delle Tabelle 1–2 |
| A13 | Notazione: $f$/$g$/$F$ per l'obiettivo; $S$ usato sia come somma di erfcx sia come spot | Bassa |
| A14 | Commento su SciPy nel sorgente (riga 362), non stampato nel PDF | Nessuna sul paper; motiva il test di C09 |
| — | La distinzione "monotonia reale contro floating point" (S25) è attribuita a un post di blog dell'autore, non a una pubblicazione con revisione | Solo qualità della fonte |

## 5. Stato

- **Parte 2:**
  - 28 voci (15 S, 7 I, 6 A);
  - 4 righe della tabella C (C09–C12);
  - **tutte `DRAFT`**.
- **Parte 1:** invariata (v0.2), tutte le voci `DRAFT`.
- **Da rivedere a mano sul PDF, p. 3 e 6** (in ordine di importanza):
  1. le eq. (5)–(8), soprattutto i **segni** negli argomenti di erfcx;
  2. le eq. (9)–(13);
  3. la frase della Remark 1 (A09);
  4. la verifica a mano di I12, che è breve.
