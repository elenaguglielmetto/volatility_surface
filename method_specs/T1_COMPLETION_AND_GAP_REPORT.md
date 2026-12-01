# T1 — Report di completamento e lacune: schede ThiopheneIV, Parti 1–4

*2026-11-13. Sintesi delle quattro schede metodologiche di ThiopheneIV (LF2026 v3) e della fonte collegata CHS2024 (arXiv v2). Le schede sono state poi ricontrollate dalla studentessa sul PDF; le etichette `DRAFT` sono quelle della data del report. Questo documento non aggiunge risultati: rimanda alle voci delle schede.*

## 1. Inventario

| Parte | File | Contenuto | Voci | Righe C | Ancore / blocchi LaTeX | Controlli falliti |
|---|---|---|---|---|---|---|
| 1 | `T1_ThiopheneIV_SPEC.md` (v0.2) | Normalizzazione, eq. (1)–(4) | 30 | 8 | 15 / 6 | 0 |
| 2 | `T1_ThiopheneIV_SPEC_Part2.md` | Prop. 1–3, erfcx, eq. (5)–(13) | 28 | 4 | 15 / 13 | 0 |
| 3 | `T1_ThiopheneIV_SPEC_Part3.md` | Seed L3 (eq. (14), (A1)–(A6), App. B.2) + CHS2024 | 40 | 6 | 22 / 17 | 0 |
| 4 | `T1_ThiopheneIV_SPEC_Part4.md` | Eq. (15)–(16), App. F–G, App. B.1, polish (App. C, §5.2), pseudocodice | 52 | 10 | 29 / 31 | 0 (dopo la correzione di 2 errori di pagina) |
| **Totale** | | | **150** | **28** | **81 / 67** | **0** |

Ogni parte ha un proprio report di verifica. Lo script `method_specs/tools/check_spec.py` è stato provato con errori introdotti apposta in ciascuna parte: li ha sempre rilevati tutti.

**Cosa garantisce il controllo automatico.** Ogni ancora testuale è sulla pagina citata, e ogni formula copiata è identica al sorgente LaTeX della versione esatta (PDF identico byte per byte a quello di arXiv). **Non** garantisce la correttezza matematica, la completezza né il senso delle parafrasi.

## 2. Componenti documentati e controllati sulla fonte

"Controllato sulla fonte" significa: trascrizione confrontata automaticamente con il `.tex` e coerenza controllata numericamente dall'AI. **Non** significa verificato da una persona.

| Componente | Voci | Coerenza numerica (AI) |
|---|---|---|
| Normalizzazione OTM, $x$, $c$, $\beta$, eq. (3) | P1 S03–S11 | ✅ (P1 I01–I03) |
| Obiettivo a coda piccola, eq. (4) | P1 S12, A03 | ✅ (P4 I23) |
| Esistenza e unicità di $v_*$ nel modello di Black | P1 S15; P3 S43 | ✅ |
| Decomposizioni erfcx, eq. (5)–(8) | P2 S16–S19 | ✅ (P2 I08–I09) |
| Derivate, eq. (9)–(13) | P2 S27, S29 | ✅ (P2 I10–I11) |
| Seed L3, eq. (14), (A1)–(A6) = CHS Cor. 5.2 | P3 S32–S38, S47; I15 | ✅ (P3 I17–I20) |
| Riparazione del seed (App. B.2) | P3 S40 | Solo trascrizione |
| Passi di Euler–Chebyshev (15) e Halley (16) | P4 S53–S56 | ✅ (P4 I23) |
| Enunciati dei Theorem A1, A2 e struttura delle prove | P4 S58–S64 | Lemmi ✅ su una griglia (P4 I25) |
| Ramo di Bachelier: formule e test di ingresso | P4 S67–S70 | ✅ (P4 I26, I30) |
| Polish: vega, regioni, $R_{\mathrm{II}}$, ramo Cody, formula di Newton | P4 S72–S78 | ✅ (P4 I26–I29) |
| Algoritmo completo (pseudocodice) | P4 §F | Ricostruzione AI, **non controllata automaticamente** |

## 3. Dimostrazioni e dipendenze esterne non verificate

| Che cosa | Dove | Stato |
|---|---|---|
| Lower bound del seed (CHS Cor. 5.2) | P3 S47, I16 | Letto dall'AI, **non verificato** da una persona |
| Lemma 1 di CHS → **Baricz 2008**, **Sampford 1953** | P3 S46, A20 | **NOT VERIFIED**: fonti non lette |
| Theorem A1 (Lemma A1, Lemma A2, argomento tramite la funzione inversa) | P4 S58–S61 | Non verificato a mano. Limite asintotico $v\downarrow0$ ("Mills expansion") non dimostrato nel testo (P4 A33) |
| Theorem A2 (convessità, derivata di Schwarz, $\Psi$ concava) | P4 S63–S64 | Non verificato a mano. Limite $v\to\infty$ e positività della parentesi (A39) solo abbozzati (P4 A33) |
| Eq. (10)–(11): "follow by differentiating" | P2 A11 | Solo controllo numerico |
| Convergenza cubica locale → **Traub 1982** | P4 S61, A33 | Fonte non letta |
| Serie ATM (A6) | P3 A24 | Nessuna derivazione nel paper; controllo AI su 24 punti |
| Attribuzione: l'abstract di LF2026 dice "We prove" il lower bound, ma la prova è in CHS | P3 A15 | Da segnalare |
| Remark 1: "erfcx bounded for all real $z$" | P2 A09 | **Falso per $z<0$**; impatto pratico basso |
| Versioni non consultate: ORL di CHS2024; v1–v2 di LF2026 | P3 A19; log §9 | Differenze non note |

## 4. Rami numerici non riproducibili fedelmente con le fonti disponibili

| Ramo | Che cosa manca | Conseguenza |
|---|---|---|
| **Bachelier, transizione** (seed razionale + 2 Newton) | Paper LF_BPVol (SSRN 2420757): **disponibile dal 2026-11-21** (v3.1) | Il seed (LFK-4, eq. 28) riproduce l'esempio di LF2026 entro 1 ulp: il ramo è **implementato** dal 2026-11-21 (`t1_core/bachelier_micro.py`, DV9; P4 A30, C23; VERIFICATION_LOG §34–35) |
| Bachelier, coda profonda | Metodo per risolvere l'equazione in $a$; tolleranza $10^{-12}$; $\beta$ o $c$ nel test | Implementabile solo con scelte nostre dichiarate (P4 A26–A28) |
| Uscita a volatilità zero | Come segnalarla | Scelta nostra (P4 A29, C24) |
| **Polish, Regione I** | Polinomio $\Omega$ e regola di troncamento di Jäckel | Non implementabile. Riguarda solo $c<5\times10^{-35}$ (P4 A31) |
| Polish, Regione II | Approssimazioni razionali di $a(h)$ | Implementabile con il rischio di cancellazione per $h$ molto negativo (P4 A31) |
| Seed: $\Phi^{-1}$ e clamp di $p_3$ | Algoritmo e valori non specificati | Il seed in doppia precisione non è identico a quello del paper (P3 A17) |
| Seed per $k$ piccolo ma positivo | Nessuna soglia | Perdita di precisione dimostrata dall'AI (P3 I22, A16) |
| Protezioni citate nella Discussione (aggiornamenti non finiti, prezzi vicini a 1) | Non descritte | Da definire (P4 A32, C20) |
| erfcx | Il paper usa Apache Commons (Java). In Python c'è SciPy (algoritmo di Johnson), che secondo App. D è meno accurato senza polish | Da testare prima dell'uso (P2 C09; P4 C26) |
| **Codice dell'autore** | "Accompanying source distribution" assente dall'archivio arXiv | Nessuna verifica possibile delle scelte non scritte (P4 A36; Q22) |

## 5. Decisioni che richiedono il professore

1. **Criteri di accettazione** (Q4): tolleranze in vol e in prezzo, rispetto al rumore del bid/ask.
2. **Polish e prezzo di riferimento** (Q20; P4 C25, A37):
   - il sistema userà la formula di Jäckel come prezzo di riferimento? Se no, il polish non serve (lo dice il paper stesso, P4 S79).
   - se sì, bisogna procurarsi Jäckel 2015 o il suo codice.
3. **Ramo di Bachelier** (P4 C23):
   - recuperare LF_BPVol;
   - oppure accettare una sostituzione dichiarata come deviazione dal paper;
   - oppure escludere quella zona ($c\le10^{-6}$ e $|x|\le10^{-8}$), probabilmente irrilevante per dati di mercato reali [AI].
4. **3 passi fissi o criterio di arresto** (P4 C19, A34): la fedeltà al paper contro le garanzie operative.
5. **Profondità della verifica delle dimostrazioni:** leggere anche Baricz 2008, Sampford 1953 e Traub 1982? Oppure basta la verifica a mano delle prove contenute in LF2026 e CHS2024?
6. **Dati e convenzioni** (Q1, Q2, Q6; P1 C01–C06):
   - sottostante (indice europeo o singoli titoli);
   - forward e DF da put–call parity;
   - bid, ask o mid;
   - opzioni americane.
7. **Metodi da confrontare:** ThiopheneIV, Newton sul log-prezzo da L3 (CHS Prop. 6), Brent, Jäckel (se accessibile)?
8. **Volumi e latenza** (Q19): la velocità è un criterio reale?

## 6. Requisiti rimanenti prima di implementare e fare benchmark

| # | Requisito | Chi | Stato |
|---|---|---|---|
| R1 | Revisione delle Parti 1–4 sul PDF: ogni voce `CHECKED_BY_STUDENT` o `FLAGGED` | Studentessa | ⬜ (prima lettura con assistenza fatta per le Parti 1–2) |
| R2 | Verifica a mano delle prove centrali: CHS Cor. 5.2 (I16), LF Theorem A1 e A2 | Studentessa, eventualmente Andrea | ⬜ |
| R3 | Decisioni del §5 | Professore | ⬜ |
| R4 | Fonti mancanti secondo le decisioni: LF_BPVol; Jäckel 2015 (se polish); Baricz, Sampford, Traub (se R2 lo richiede) | Studentessa / biblioteca | ⬜ |
| R5 | Scelte di implementazione C01–C28 fissate e scritte in una **specifica di implementazione** approvata | AI propone, professore approva | ⬜ |
| R6 | Protocollo di test approvato (`method_comparisons/T1_IV_INVERSION_COMPARISON.md` §4), con i casi del paper come test di regressione: App. A.3, B.1, B.2 | AI propone, professore approva | ⬜ |
| R7 | Test unitari di `scipy.special.erfcx` e `ndtri` contro `mpmath` sugli argomenti effettivi | AI, dopo R5 | ⬜ |
| R8 | Domande di fedeltà alle fonti (12–15) con risposte di riferimento scritte dalla studentessa | Studentessa + AI | ⬜ |
| R9 | Codice in `t1_iv_inversion/`: quello attuale è **preliminare** e va riscritto dalla specifica, con ogni ramo collegato alle voci | AI, dopo R5–R7 | ⬜ |

## 7. Prossima azione concreta

**Preparare un incontro con il professore** (R3). Si porta:
- questo report;
- il pseudocodice della Parte 4 (§F);
- la lista di decisioni del §5.

**In parallelo:** la studentessa completa la revisione delle Parti 3–4 (R1), cominciando da:
- eq. (15)–(16);
- eq. (A2)–(A6);
- CHS Cor. 5.2 con i 5 passi di I16.
