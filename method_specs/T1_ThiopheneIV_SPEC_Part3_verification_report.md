# Report di verifica — Scheda ThiopheneIV, Parte 3 (seed L3 di Choi–Huh–Su)

*2026-11-13. Report dei controlli **automatici e dell'assistente AI**. La scheda è stata poi ricontrollata dalla studentessa sul PDF.*

## 1. Accesso a CHS2024

| Domanda | Risposta |
|---|---|
| Esiste una versione accessibile legittimamente? | **Sì**: preprint arXiv **2302.08758 v2** (2024-10-01), in accesso aperto |
| È collegata alla versione pubblicata? | Sì: la API di arXiv riporta `journal_ref` "Operations Research Letters, 57:107189, 2024" e DOI `10.1016/j.orl.2024.107189` |
| Licenza | arXiv "non-exclusive distribution 1.0": uso personale di studio. Il file **non** va ridistribuito |
| Versione su rivista consultata? | **No** (A19). Numerazione e contenuto potrebbero differire |
| Letta? | Per intero, dall'assistente AI (sorgente LaTeX + PDF, 12 pagine). **Non ancora** dalla studentessa |

**File salvati nel progetto**

| File | SHA-256 |
|---|---|
| `papers/pdf/CHS2024_TighterIVBounds__arXiv2302.08758v2.pdf` | `8114dcbe6ccca4793bd76bda0b4c465c23421ae6d59619a781c32dac81ebcba5` |
| `papers/source/CHS2024_TighterIVBounds__arXiv2302.08758v2/arXiv-2302.08758v2.tar.gz` (archivio originale) | `fc28e19c05a6622aa2de0c1bcf6ff47f91570858ab28f487a62c5458f84ac0bb` |
| `…/BSIV-Bounds.tex` | `7873274f37874a98634e3a462acc53a9e11c6d3b3d74ba0ee2d3d38bf3cef8ae` |
| `…/BSIV-Bounds.bbl` | `bedc50b79874bd58ee1d42285a4df60c662c2a8fe47e5f3884f509a5c2471b9d` |

Le impronte sono registrate in `bibliography/pdf_checksums_sha256.txt` e `bibliography/source_checksums_sha256.txt`. Il PDF e il sorgente di LF2026 sono invariati.

**Non fatto:** spostare CHS2024 dal foglio `External_Candidates` a `Literature_Matrix` in `literature_matrix.xlsx`, come prevede la procedura del README. Va fatto con cura per non rovinare il file Excel: da decidere.

## 2. Che cosa è verificato e che cosa no

| Affermazione | Stato |
|---|---|
| Le formule del seed in LF2026 (eq. (14), (A1)–(A6)) sono trascritte fedelmente nella scheda | ✅ Controllo automatico contro il `.tex` di LF2026 |
| La formula di $L_3$ di CHS2024 coincide con il $p_3$ di LF2026 | ✅ Controllo AI per confronto testuale e simbolico (I15) |
| CHS2024 **contiene** una dimostrazione che $L_3$ è un lower bound (Cor. 5.2) | ✅ Il testo è stato letto. Testo e formule sono confrontati con il PDF |
| Quella dimostrazione è **corretta** | ❌ **Non verificato.** C'è solo una lettura AI della catena logica (I16); manca il controllo umano |
| I risultati esterni usati dal Lemma 1 (Baricz 2008, Sampford 1953) | ❌ **NOT VERIFIED**: non letti (A20) |
| Il lower bound vale per il seed **calcolato in doppia precisione** | ❌ Nessuna delle due fonti lo afferma né lo dimostra (I21) |

## 3. Controlli automatici (`check_spec.py`, esteso a due fonti)

Lo script ora accetta più fonti: ogni voce viene controllata contro il paper indicato come prima parola del campo "Fonte". Le Parti 1–2 sono state rilanciate dopo la modifica: 0 falliti.

| | Esito |
|---|---|
| Voci con ancora | 22: 12 su LF2026 (p. 1, 6, 16, 20, 21) e 10 su CHS2024 (p. 2, 3, 6, 7, 9, 10). Tutte trovate sulla pagina citata |
| Blocchi LaTeX | 17, in 12 voci: 9 di LF2026 (eq. (14), (A1)–(A6), riparazione B.2) e 8 di CHS2024 (prezzo standardizzato, eq. (1), Prop. 1, Lemma 1, Cor. 5.2 e la sua catena, Remark 5.4). Tutti identici al sorgente e dentro le righe dichiarate |
| **Controlli falliti** | **0** |

**Prova negativa.** Su una copia della Parte 3 sono stati introdotti tre errori:
- segno nel ramo razionalizzato di (A4);
- segno nel denominatore di $L_3$ di CHS;
- pagina sbagliata per la Remark 5.2 di CHS.

Lo script li ha rilevati tutti (5 controlli falliti).

**Limiti dei controlli** (come nelle Parti 1–2):
- non controllano la correttezza matematica, la completezza né il senso delle parafrasi;
- non controllano i numeri di riga citati senza un blocco di formula (S31, S33, S36, S39, S41, S42, S48, S50–S52 e le voci A). Questi li ha controllati l'AI leggendo i `.tex`.

## 4. Controlli dell'assistente AI (non valgono come verifica)

Fatti con mpmath; precisione indicata per ciascuno.

| Controllo | Esito |
|---|---|
| Seed $\le$ vol vera (lower bound), 247 punti, $k\in\{0,10^{-8},\dots,10\}$, $v\in[10^{-3},31.6]$ | **0 violazioni a 200 cifre**. A 60 cifre: 4 violazioni apparenti, tutte con $1-c\approx10^{-124}$ (artefatto di arrotondamento di $c$; I20) |
| $c<p_3<1$ sugli stessi punti | Sempre vero |
| Identità $1-p_3=(1-c)(E-1+c)/(2c+E-1)$ | Differenza $<10^{-61}$ |
| Forma razionalizzata di (A4) uguale alla forma diretta ($z_3<0$) | Differenza $3\times10^{-61}$ |
| Esattezza all'ATM: $L_3-v$ per $k=0$, $v\in\{0.01,0.5,3\}$ | $<3\times10^{-59}$ |
| Serie (A6) contro valore esatto, 24 punti con $10^{-12}\le c<10^{-4}$ | Errore relativo $\le1.4\times10^{-17}$; serie $\le$ esatto in tutti i punti |
| Esempi in doppia precisione (I22) | $k=10^{-12}$, $c=10^{-13}$: errore relativo su $p_3$ di $1.3\times10^{-4}$. $c=1-10^{-12}$: $z_3$ errato dalla 6ª cifra |

Lo script di controllo è temporaneo e non è salvato nel progetto. Non sono stati eseguiti benchmark di solver e non è stato modificato codice numerico.

## 5. Problemi trovati

| ID | Problema | Gravità |
|---|---|---|
| **A15** | L'abstract di LF2026 (p. 1) dice "We prove … the seed lies below the root", ma il paper attribuisce la prova a CHS (p. 6, p. 21) e non la contiene | Media: attribuzione del risultato |
| **A20** | La catena di CHS poggia su due risultati esterni non letti (Baricz 2008, Sampford 1953) | Media: la garanzia teorica non è verificabile fino in fondo con le fonti attuali |
| A16 | Nessuna soglia per $k$ piccolo ma positivo; lì $p_3$ perde precisione | Media per l'implementazione near-ATM |
| A17 | $\Phi^{-1}$ e clamp non specificati | Media: implementazione non riproducibile dal solo testo |
| A18 | L'"implementazione di riferimento" citata in App. E non è disponibile | Bassa: la riparazione è descritta in App. B.2 |
| A19 | Versione ORL di CHS2024 non consultata | Bassa |
| A21 | Conflitti di notazione: $\sigma$, $G$, $R$, $F$, $g$ | Bassa, ma rischio di confusione |
| A22 | LF2026 scrive "Newton's method"; CHS dimostra Newton sul **log**-prezzo | Bassa |
| A23 | Chiave di citazione `choi2023` contro anno 2024 | Nulla |
| A24 | Serie ATM (A6) e soglia $10^{-4}$ senza derivazione | Bassa: c'è un controllo AI |

## 6. Stato

- **Parte 3:**
  - 40 voci (22 S, 8 I, 10 A) e 6 righe della tabella D (C13–C18);
  - **tutte `DRAFT`**.
- **Da rivedere a mano**, in ordine di importanza:
  1. LF2026 p. 20: eq. (A2), (A4), (A5) e (A6), soprattutto segni e denominatori;
  2. CHS2024 p. 7: Cor. 5.2 e la sua dimostrazione, seguendo i 5 passi di I16;
  3. CHS2024 p. 6: enunciato del Lemma 1 e le due citazioni esterne (A20);
  4. LF2026 p. 1, 6 e 21: le tre frasi su chi dimostra il lower bound (A15).
