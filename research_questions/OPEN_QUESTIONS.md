# Domande di ricerca e questioni aperte

*Versione 0.1 — 2026-11-02. Ogni domanda ha un codice stabile (Qn) per poterla citare nelle note e nel foglio Excel. Stato: OPEN / ASKED (posta al professore) / ANSWERED (con data e fonte).*

**Priorità suggerita** (🟨 proposta AI, aggiornata il 2026-11-03):
1. Prima **Q4, Q19 e Q20**: i criteri di accettazione per scegliere il metodo di inversione.
2. Poi **Q1, Q2, Q5 e Q6**: gli input e i dati reali.
3. Poi **Q21 e Q22**: la verifica di LF2026.
4. Infine **Q7–Q10** per il Task 2.

*Le domande Q19–Q22 sono numerate dopo Q18 (aggiunte il 2026-11-03) per non cambiare i codici esistenti.*

## A. Task 1 — dai prezzi alla vol implicita

| ID | Domanda | Perché conta | Dove guardare | Stato |
|---|---|---|---|---|
| Q1 | Quale sottostante e quali opzioni useremo per primi (indice europeo tipo SPX? singoli titoli americani?) | Le opzioni americane non si invertono con BS europeo | Professore; documentazione OptionMetrics | OPEN |
| Q2 | Forward e DF: da put-call parity (come MM2022_NoArbSVI §7.2, MM2023_InitialMargin §6.3) o da curve tassi + dividendi del vendor? | Determina gli input dell'inversione | Note dei due paper; professore | OPEN |
| Q3 | Quali paper "recenti" sull'inversione esplicita/veloce/monotona intendeva il professore? | Il metodo va scelto dalla letteratura | Professore | **PARTLY ANSWERED** (2026-11-03): il professore ha inviato LF2026_ThiopheneIV. Restano da chiedere: ce ne sono altri? Interessano anche CHS2024 e CLY2025, citati da LF2026? |
| Q4 | Criteri di accuratezza: errore in prezzo, in vol, o entrambi? Quali tolleranze? | Definisce il test di successo | Letteratura sull'inversione. 2026-11-21: Jäckel 2015 eq. (6.18), p. 47, lega l'accuratezza raggiungibile al condizionamento (coerente con C1, ENG-6) | OPEN |
| Q5 | Come trattare quotazioni fuori dai bound di no-arbitrage, vega molto piccolo, scadenze brevissime? | Robustezza su dati reali | MM2023_InitialMargin §6.3 (filtri) | OPEN |
| Q6 | Invertire bid, ask e mid separatamente? Quale vol usare per calibrare? | MM2022 calibra sulla vol del mid e mostra bid/ask | MM2022_NoArbSVI §7.2 | OPEN |
| Q19 | Quante inversioni ci aspettiamo (al giorno, per calibrazione)? La latenza (ns contro µs) è un criterio reale per noi? | LF2026 si distingue soprattutto per la velocità (Table 4) | Professore | OPEN |
| Q20 | Serve allinearsi a una formula di prezzo di riferimento (polish di Jäckel, ThiopheneIV+) o basta la coerenza con la nostra formula di prezzo? | LF2026 §5.2: il risultato in ulp dipende dal "pricing objective" scelto | LF2026 p. 10–11. 2026-11-21: Jäckel 2015 (letto) descrive i quattro regimi del valutatore ma rimanda al codice per i coefficienti: il valutatore del polish è documentato solo nel codice di riferimento 2026-11-22: il polish usa ora il valutatore di Jäckel revisione 1520 (η = −13), lo stesso di LF2026 App. C (ENG-22) | OPEN |
| Q21 | Le garanzie di LF2026 dipendono dal lower bound L3 di Choi–Huh–Su: la prova regge, e la trascrizione di LF2026 coincide con l'originale? | Prerequisito dei Thm A1–A2 | CHS2024 (da leggere) | OPEN |
| Q22 | Il codice di LF2026 ("accompanying source distribution") è pubblico? Perché Table 4 e Table A1 differiscono? Che cos'è "H3"? | Riproducibilità | Autore / sito dell'autore | OPEN |

## B. Task 2 — coordinate e griglia

| ID | Domanda | Perché conta | Dove guardare | Stato |
|---|---|---|---|---|
| Q7 | Quale delta (spot/forward, premium-adjusted, call/put)? Smiles in delta usa $N(d_1)$ forward. | Convenzioni diverse = smile diversi | M2023_SmilesInDelta §2; letteratura FX | OPEN |
| Q8 | I dati di mercato soddisfano "$d_1$, $d_2$ decrescenti" (Fukasawa)? Se no, la conversione in delta non è ben definita. | Prerequisito di M2023_SmilesInDelta Prop. 4.2 | Test sui dati (futuro) | OPEN |
| Q9 | Interpolare vol, total variance o prezzi normalizzati? | MM2023_InitialMargin usa entrambe le varianti | MM2023_InitialMargin §6.3 p. 27 | OPEN |
| Q10 | Che griglia di scadenze/moneyness serve per gli usi futuri (pricing, rischio)? | Definisce "griglia consistente" | Professore | OPEN |

## C. Smile e superficie (stadi successivi)

| ID | Domanda | Dove guardare | Stato |
|---|---|---|---|
| Q11 | SVI a 5 parametri o sub-SVI/SSVI (più stabili, calendar trattabile)? | MM2021_SubSVI Intro; MM2022 Conclusion | OPEN |
| Q12 | eSSVI è abbastanza flessibile sulle scadenze brevi di un indice equity? | M2022_GlobalESSVI §4.3 (solo TA35, NIS/USD) | OPEN |
| Q13 | Garanzia di no-arbitrage "per costruzione" o fit libero + verifica/riparazione? | M2022_GlobalESSVI; MM2023_InitialMargin §6.3; CRW2020 | OPEN |
| Q14 | La caratterizzazione del no-butterfly in delta è stata risolta dopo il 2023? | Ricerca bibliografica futura | OPEN |
| Q15 | Calendar arbitrage tra due slice SVI generiche: risultati successivi al 2022? | Ricerca bibliografica futura | OPEN |

## D. Bibliografia e verifica

| ID | Domanda | Stato |
|---|---|---|
| Q16 | Le versioni journal differiscono dai preprint arXiv letti (numerazione, risultati)? | OPEN |
| Q17 | MM2023_SSVIRefined (JCF) coincide con §6 di MM2021_SubSVI? Serve accesso al testo. | OPEN |
| Q18 | Il white paper Zeliade sul backtesting ES va considerato tra le pubblicazioni Mingone? | OPEN |

## Task 2 (aggiunte il 2026-12-02)

| ID | Domanda | Stato |
|---|---|---|
| Q23 | Sui dati SPXW reali, quale metodo di parità è più coerente con i prezzi bid/ask, e quanto differisce dal forward OptionMetrics per fascia di scadenza? (`python -m t2_grid forward-compare`) | ANSWERED 2026-12-03 in locale sui dati in licenza (`forward-compare`); risultati non inclusi in questa versione |
| Q24 | Il forward da usare in T3/T4 è quello OptionMetrics o quello dalla parità (con IV ricalcolate)? | ANSWERED 2026-12-03: forward dalla parità con IV ricalcolate (T2-D3) |
| Q25 | σ_ref = 0.1 e la spaziatura uniforme dei 17 punti di delta (MM2023) vanno bene per SPX a 7–90 giorni, o servono nodi diversi? | OPEN |
| Q26 | Per T2 l'assistente deve restare CAG (contesto 3.4× quello di T1) o passare a RAG con un recupero migliore del BM25? Serve una valutazione delle risposte come in T1. | RISPOSTA PARZIALE (2026-12-07): valutazione cieca su 25 domande, architetture non separabili (effetto tetto); RAG scelto per costo (T2-D8). Servono domande più difficili. |
| Q27 | Perché il forward OptionMetrics differisce da quello implicito nei prezzi delle opzioni: livello di chiusura del sottostante contro 15:59, o dividendi previsti? Servirebbe il livello dell'indice alle 15:59. | OPEN |
