# Report di verifica — Scheda ThiopheneIV, Parte 4 (iterazioni, teoremi, protezioni, polish)

*2026-11-13. Report dei controlli **automatici e dell'assistente AI**. La scheda è stata poi ricontrollata dalla studentessa sul PDF.*

## 1. Fonti

Nessun nuovo download. Sono gli stessi PDF e `.tex` di LF2026 v3 e CHS2024 v2 delle Parti 1–3, con impronte invariate. Pagine coperte di LF2026: 6–7, 10–12, 15–25.

## 2. Controlli automatici (`check_spec.py`)

| | Esito |
|---|---|
| Voci con ancora | 29 (S53–S81) |
| Blocchi LaTeX | 31, in 19 voci. Coprono: eq. (15)–(16), (A7)–(A9), (A10)–(A11), (A13), (A24), (A26), (A28), (A42)–(A43); tutte le formule dell'App. B.1; le formule dell'App. C, inclusi i coefficienti $b_0$–$b_6$ e il ramo Cody |
| **Primo passaggio** | **2 controlli falliti**, entrambi errori di pagina della prima bozza: S58 (ancora a p. 20, citata come p. 21) e S78 (frase a p. 19, citata come p. 18). **Corretti** nella scheda |
| **Dopo la correzione** | **0 falliti** |
| Parti 1–3, rilanciate | 0 falliti ciascuna |

**Prova negativa.** Su una copia della Parte 4 sono stati introdotti tre errori:
- segno sbagliato nell'eq. (15);
- denominatore sbagliato in $b_3$;
- pagina sbagliata per la Data Availability.

Lo script li ha rilevati tutti (5 controlli falliti).

**Limiti** (come nelle Parti 1–3):
- nessuna verifica di correttezza matematica né di completezza;
- i numeri di riga citati senza un blocco di formula li ha controllati l'AI leggendo il `.tex`;
- **il pseudocodice (sezione F) è una ricostruzione AI e non viene controllato dallo script.**

## 3. Controlli dell'assistente AI (multiprecisione; non valgono come verifica)

| Controllo | Esito |
|---|---|
| Eq. (15) ≡ (A8); tre forme di (A28); invarianza di $\eta,\lambda$ al cambio di segno (1000 casi) | Differenza $\le10^{-44}$ |
| $\nu=\phi(a)e^{-v^2/8}$ (App. B) e $\partial\beta/\partial s=\nu$ (App. C) (200 punti) | Errore relativo $\le2\times10^{-47}$ |
| $c_{\mathrm J}$ e $\sup_{\mathrm I}c$ | $c_{\mathrm J}=0.166507232233555\mathbf{85}$ (il paper riporta …86); $\sup_{\mathrm I}$ coincide |
| Serie della Regione II con $b_0$–$b_6$ contro $\beta/\nu$ esatto | Errore relativo da $10^{-42}$ a $10^{-26}$: coerente con il troncamento |
| Quattro righe del ramo Cody contro il prezzo esatto (200 punti) | Errore relativo $\le4\times10^{-44}$ |
| Espansione di Bachelier nella zona microscopica (3 punti) | Errore relativo $\le2\times10^{-50}$ |
| Lemmi A1, A2, $R>0$, $\mathcal SG\le0$ (60 punti) | 0 violazioni |

Non è stato eseguito alcun solver su dati e non è stato modificato codice numerico.

## 4. Risultati principali

| ID | Contenuto | Importanza |
|---|---|---|
| A30 | Il **ramo di transizione di Bachelier** dipende da un paper non disponibile (LF_BPVol, SSRN 2420757) | **Alta**: non riproducibile |
| A31 | Il **polish** non è riproducibile in Regione I ($\Omega$ di Jäckel mancante) e solo in parte in Regione II ($a(h)$) | Media: polish opzionale; Regione I riguarda solo $c<5\times10^{-35}$ |
| A32 | Protezioni citate nella Discussione (aggiornamenti non finiti, prezzi vicini a 1) ma non descritte | Media |
| A34 | I teoremi riguardano infinite iterazioni; i 3 passi fissi sono giustificati solo empiricamente | Media: da dire chiaramente al professore |
| A33 | Passaggi asintotici delle dimostrazioni (Mills) e convergenza cubica (Traub) non verificati | Media |
| A25–A29 | "H3" non definito; test di coda con $\beta$ o $c$; tolleranza $10^{-12}$; metodo per l'equazione di coda; uscita $v=0$ | Bassa o media |

## 5. Stato

- **Parte 4:**
  - 52 voci (29 S, 10 I, 13 A);
  - 10 righe C (C19–C28);
  - pseudocodice completo;
  - **tutto `DRAFT`**.
- **Da rivedere a mano**, in ordine di importanza:
  1. eq. (15)–(16), p. 6–7;
  2. enunciati dei Theorem A1 e A2, p. 21 e 23;
  3. formule dell'App. B.1, p. 15;
  4. formula del polish, p. 18;
  5. il pseudocodice, riga per riga, contro le voci citate.
