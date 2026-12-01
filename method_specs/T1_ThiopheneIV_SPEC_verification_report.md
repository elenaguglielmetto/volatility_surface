# Report di verifica — Scheda ThiopheneIV, Parte 1 (§2.1 ed eq. (1)–(4))

*2026-11-13. Report dei controlli **automatici e dell'assistente AI**. La scheda è stata poi ricontrollata dalla studentessa sul PDF.*

## 1. Provenienza delle fonti

| Oggetto | Origine | SHA-256 | Esito |
|---|---|---|---|
| PDF del progetto `papers/pdf/LF2026_ThiopheneIV__arXiv2605.22427v3.pdf` | già presente (2026-11-03), **non modificato** | `868e062e397c70afd65d839e023a43c205fb07e6d509ec7c09e5e8f528b65119` | Coincide con `bibliography/pdf_checksums_sha256.txt` |
| PDF v3 scaricato di nuovo da `https://arxiv.org/pdf/2605.22427v3` (2026-11-13, solo per il confronto; non salvato nel progetto) | arXiv | `868e062e…5119` | **Identico byte per byte** al PDF del progetto → il PDF locale è esattamente la v3 |
| Archivio sorgente `arXiv-2605.22427v3.tar.gz` | `https://arxiv.org/e-print/2605.22427v3` (2026-11-13) | `384aa4cf1c52fcaa2e24328f1ffe9d6d6c0e16adfcb8f29a9684bc47ca09ff58` | 48 file; il file principale secondo `00README.json` è `thiophene_iv_mdpi.tex` |
| `thiophene_iv_mdpi.tex` (estratto dall'archivio) | idem | `400922c26df55f6bd97f64418565b70706add99e16fca5b748587509908c35ad` | 2059 righe |

**Avvertenza.** Il PDF identico prova che il PDF locale è la v3. **Non prova** che il PDF sia stato compilato esattamente da questo `.tex`: è un'ipotesi ragionevole, perché arXiv associa archivio e PDF alla stessa versione. Nelle parti controllate, testo e numerazione delle equazioni coincidono.

Tutto è salvato in `papers/source/LF2026_ThiopheneIV__arXiv2605.22427v3/` (archivio originale, `.tex` principale, `00README.json`). Le impronte sono in `bibliography/source_checksums_sha256.txt`.

## 2. Controlli automatici (`method_specs/tools/check_spec.py`)

**Che cosa fa lo script**
1. ricalcola le impronte;
2. cerca ogni "Ancora" nel testo della pagina PDF citata (estratto con PDFKit, confronto senza spazi);
3. controlla che ogni blocco LaTeX della scheda compaia **identico** nel `.tex` e dentro le righe dichiarate.

**Esito:** 13 voci con ancora; 6 con formule; **0 controlli falliti**. La tabella completa si ottiene rilanciando lo script:

```bash
python -I method_specs/tools/check_spec.py method_specs/T1_ThiopheneIV_SPEC.md "$PWD/papers/pdf/LF2026_ThiopheneIV__arXiv2605.22427v3.pdf" papers/source/LF2026_ThiopheneIV__arXiv2605.22427v3/thiophene_iv_mdpi.tex
```

**Test dello script stesso (prova negativa).** Su una copia della scheda sono stati introdotti tre errori: un segno cambiato nell'eq. (3), una pagina sbagliata (p. 3 invece di p. 2) e un intervallo di righe sbagliato. Lo script li ha rilevati tutti (4 controlli falliti).

**Che cosa questi controlli NON dimostrano**
- **Correttezza matematica.** Se il paper contiene un errore, la copia fedele lo contiene uguale.
- **Completezza.** Lo script controlla solo ciò che è scritto nella scheda: un'ipotesi **omessa** non viene rilevata.
- **Interpretazione.** Che la frase della scheda dica la stessa cosa del paper (es. S05 "ammissibile") si giudica solo leggendo.
- **Aspetto del PDF.** Il confronto delle formule è con il LaTeX, non con il PDF stampato. Il testo estratto dal PDF altera l'ordine della tabella dei casi (A06), quindi per le formule il PDF va guardato a vista.

## 3. Controlli dell'assistente AI (non valgono come verifica)

| Controllo | Esito |
|---|---|
| Eq. (3) = call di Black non scontata su $(F_*,K_*)$ divisa per $F_*$ (I01) | Coincide su 2000 punti casuali in multiprecisione (50 cifre): differenza massima $1.9\times10^{-50}$ |
| Tabella dei casi S04 applicata a una put (I02) | Stesso risultato della call: differenza massima $1.5\times10^{-50}$ |
| Eq. (2): $c\,e^{x/2}=C_{\mathrm{OTM}}/\sqrt{F_*K_*}$ (I03) | Differenza massima $6.7\times10^{-51}$ |
| Put–call parity all'ATM (A02) | $C-P=0$ per $F=K=100$, $v=0{,}3$ |

Si tratta di controlli **numerici su punti campione**, non di dimostrazioni. Lo script che li ha eseguiti non è stato salvato nel progetto, perché non fa parte del metodo.

## 4. Incoerenze e lacune trovate nel paper

Dettagli nella sezione D della scheda.

| ID | Problema | Gravità per l'implementazione |
|---|---|---|
| A01 | L'eq. (4) è in §2.2, non in §2.1 | Nessuna (solo riferimento) |
| A02 | La tabella dei casi non copre la put con $F=K$ | Bassa: va gestita esplicitamente nel codice |
| A03 | Segno dell'obiettivo sulla coda alta: eq. (4) contro Introduzione ed eq. (A26) | Nessuna su zero e passi; rilevante quando si leggono i teoremi |
| A04 | $F$, $f$, $c$/$b$ con significati diversi in punti diversi | Rischio di confusione nelle schede successive |
| A05 | "Input ammissibile" non definito in §2.1 | Va fissato da noi (C04) |
| A06 | L'estrazione del PDF riordina la tabella dei casi | Riguarda il nostro processo, non il paper |
| A07 | Chiavi di citazione con anni diversi da Crossref | Nessuna |
| A08 | "Near ATM" non quantificato | Da riprendere con le protezioni (parte successiva) |

## 5. Stato

- Tutte le 27 voci della scheda (13 S, 6 I, 8 A) e le 6 righe della tabella C sono in stato **`DRAFT`**.
- **Prossimo passo:** revisione manuale della studentessa sul PDF, p. 1–2 (più p. 14, 20 e 23 per I04, A03 e A04).

---

## 6. Aggiornamento v0.2 (2026-11-13)

**Modifiche alla scheda**, richieste dalla studentessa dopo una prima lettura con assistenza:

| Voce | Modifica | Tipo |
|---|---|---|
| S09 | Nota aggiunta che distingue (a) il vantaggio interno all'inversione, affermato dal paper, da (b) la precisione persa convertendo una quotazione ITM già arrotondata | Nota |
| S14 | **Nuova.** Introduzione, p. 1: i prezzi quasi ITM possono perdere valore temporale prima del solver | SUPPORTED |
| S15 | **Nuova.** App. G, p. 24: esistenza e unicità di $v_*$ nel modello di Black (continuità, monotonia stretta, limiti 0 e 1); collegamento ad App. F, p. 20. Ambito dichiarato: risultato matematico, non riguarda i dati di mercato | SUPPORTED |
| I04 | **Riscritta.** Parte A: risultato matematico nel modello di Black (ipotesi, argomento, tabella dei casi limite). Parte B: ipotesi e controlli aggiuntivi per le quotazioni reali | INFERRED |
| I07 | **Nuova.** Effetto di un errore $\delta$ sul prezzo ITM: $\Delta v\approx\Delta c/\phi(d_1)$. Dichiarata come **stima di sensibilità locale al primo ordine**, valida per perturbazioni piccole e vega positiva; **non è un limite dell'errore** | INFERRED |
| C07 | **Nuova.** Usare la quotazione OTM quando c'è; segnalare le quotazioni solo ITM con valore temporale piccolo | IMPLEMENTATION_CHOICE |
| C08 | **Nuova.** Put con $F=K$: $C_{\mathrm{OTM}}=P$, $x=0$ | IMPLEMENTATION_CHOICE |
| A02 | **Riscritta.** Lacuna del paper, trattata come dettaglio di implementazione (rimando a C08) | AMBIGUITY |
| A03 | **Riscritta.** Formula originale invariata. Tabella delle quattro occorrenze: Introduzione p. 1, eq. (4) p. 2, eq. (16) p. 7 ed eq. (12) p. 6, eq. (A26) p. 23. La spiegazione AI è separata dalla formula | AMBIGUITY + INFERRED |

**Formule sorgente:** nessun blocco `latex` è stato modificato.

**Controlli automatici rilanciati** (`check_spec.py`, stessi PDF e `.tex`, impronte invariate):

| | Esito |
|---|---|
| Voci con ancora | 15 (S01–S15) — tutte trovate sulla pagina citata, incluse le nuove S14 (p. 1) e S15 (p. 24) |
| Blocchi LaTeX | 6 — tutti identici al sorgente e dentro le righe dichiarate |
| **Controlli falliti** | **0** |
| PDF del progetto | SHA-256 invariato (`868e062e…5119`) |

**Non controllato automaticamente**:
- i riferimenti a righe del LaTeX **senza** blocco di formula (S15 righe 1849–1854; A03 righe 157, 600–607, 1814–1817). Questi sono stati controllati dall'AI leggendo il `.tex`;
- le ancore delle fonti collegate (App. F, p. 20, in S15): lo script controlla solo la prima pagina citata in "Fonte".

**Stato:**
- 30 voci (15 S, 7 I, 8 A) e 8 righe della tabella C, **tutte `DRAFT`**;
- nessuna voce è `CHECKED_BY_STUDENT`.
