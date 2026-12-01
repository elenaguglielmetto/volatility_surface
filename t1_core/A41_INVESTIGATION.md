# A41 — Errore di metodo dopo 3 passi dal seed L3: indagine diagnostica

*2026-11-15 · stato: **APERTO**, `DRAFT` · nessuna modifica all'algoritmo di produzione · da discutere col professore insieme a Q4*

Script: `t1_core/diagnostics/a41_investigation.py`. Dati completi: `a41_investigation.json`.

Riferimenti:
- v* è calcolata in due modi indipendenti: Newton sul log-prezzo partendo da L3 (100 cifre) e `findroot` di Anderson su un bracket (150 cifre).
- Le iterate esatte usano le mappe (15)/(16) in mpmath, con derivate prese da P2 I12 e controllate con `mp.diff`, quindi senza erfcx.

## 1. Che cosa si osserva

Il seed L3 per $h=x/v\approx-1\ldots-1.4$ parte circa **28–32% sotto** $v_*$. La percentuale è quasi indipendente da $v$ quando $v$ è piccolo.

Da così lontano i primi due passi non sono ancora nel regime cubico, e dopo **esattamente 3** passi esatti resta un errore relativo di circa $10^{-14}$:

| Iterata (aritmetica esatta) | Errore relativo tipico ($h\approx-1.06$) |
|---|---|
| seed L3 | 0.31 |
| $v_1$ | 0.031 |
| $v_2$ | 2.5e-5 |
| **$v_3$** | **1.3e-14** |
| $v_4$ (solo diagnostica) | 2e-42 |

**Scansione** (425 punti; $v\in[10^{-4},1]$, $h\in[-5,-0.01]$, 50 cifre):
- 97 punti hanno errore di troncamento > 1 ulp, tutti con $h\in[-2.3,-0.49]$ e $v\in[10^{-4},0.32]$;
- il massimo è **108 ulp (1.34e-14 relativo)**.

## 2. Casi peggiori (input binari esatti)

"Troncamento" è $v_*-v_3^{\rm mp}$. "Floating" è $v_3^{\rm double}-v_3^{\rm mp}$, con segno. "Rumore" è il pavimento di rumore del double, eps·(1+A·κ), dove A è l'amplificazione della cancellazione di erfcx (DV8).

| $x$ (hex) | $c$ (hex) | $h$ | Box A38 | Seed sotto $v_*$ | Troncamento | Floating | Totale double | Rumore | Troncamento / rumore | 4° passo double |
|---|---|---|---|---|---|---|---|---|---|---|
| `-0x1.46dd0fad6725ap-8` (**RC01**) | `0x1.b7fc0c1ea1262p-12` | −1.00 | sì | 31.7% | 66 ulp | +114 | 47 ulp | 337 ulp | 0.20 | 626 ulp |
| `-0x1.ece8e6989906fp-10` | `0x1.167bbae7ce0a7p-13` | −1.06 | sì | 31.3% | **108** | +14 | 94 | 1305 | 0.08 | 206 |
| `-0x1.3f4bf887fda60p-9` | `0x1.2480a6742f2ecp-14` | −1.37 | sì | 28.9% | 101 | −1743 | 1844 | 1122 | 0.09 | 1486 |
| `-0x1.bb7e5ff9c9473p-14` | `0x1.f4af2b77d7c80p-18` | −1.06 | sì | 31.3% | 99 | −9723 | 9822 | 20856 | 0.005 | 30266 |
| `-0x1.b6440164d7276p-9` | `0x1.ef95578f5d64dp-13` | −1.06 | sì | 31.3% | 95 | −18 | 113 | 653 | 0.15 | 353 |
| `-0x1.188d8167e9e6ap-3` | `0x1.12a76c6bfc6dep-8` | −1.37 | **no** | 27.9% | 36 | +16 | 20 | 19 | **1.90** | 4.2 |
| `-0x1.b11969b9ee8f8p-4` | `0x1.01869542ae720p-7` | −1.06 | **no** | 30.3% | 38 | +2 | 36 | 22 | **1.72** | 23 |
| `-0x1.3b8866b1d355ap-4` | `0x1.2bf4cdac33901p-9` | −1.37 | **no** | 28.4% | 61 | +55 | 6 | 37 | **1.65** | 28 |

Gli ultimi tre casi corrispondono a quotazioni di mercato normali, con $v\approx0.06$–$0.1$: per esempio $K/F\approx1.11$, $\sigma=20\%$, $T=0.25$. Seed, iterate in double e radici sono nel JSON.

## 3. Separazione tra troncamento e floating point

- **Dentro il box A38** ($c\le5\times10^{-4}$, $|x|<0.01$): il troncamento è **5–25% del rumore** del double, che qui è grande per la cancellazione $N^+-N^-$ di erfcx (DV8).
  - L'errore finale è dominato dal floating point.
  - Un 4° passo in double **non** migliora e spesso peggiora: per esempio RC01 passa da 47 a 626 ulp. Il passo in più rimette in gioco il rumore della valutazione di $\ln c$.
- **Fuori dal box A38** ($c\approx2\times10^{-3}$–$1.5\times10^{-2}$, $|x|\approx0.06$–$0.24$): in 8 punti della scansione il troncamento **supera** il rumore, fino a 1.9 volte, ed è la fonte d'errore dominante.
  - L'effetto è piccolo: 16–64 ulp, cioè ≤ circa 6e-15 relativo.
  - In questi punti un 4° passo in double aiuta poco o nulla, perché si scende subito al livello del rumore (per esempio 20 → 4 ulp, 36 → 23 ulp).

## 4. Regioni e rami del paper

| Regione | Dove nel paper | Relazione con A41 |
|---|---|---|
| **Box A38**, "near-ATM small-price seed branch" ($c\le5\times10^{-4}$, $|x|<0.01$) | p. 14, LaTeX riga 1124; anche p. 15, riga 1178: "*deliberately narrower than the ordinary near-ATM small-price seed*" | Contiene il 52% dei punti con troncamento > 1 ulp, compresi tutti i casi peggiori e RC01. **La formula di questo seed non è mai data nel paper.** In questo box però il troncamento è mascherato da DV8 |
| Box di riparazione B.2 ($c<10^{-4}$, $|x|<0.01$) | p. 16 | Si usa solo se L3 non è valido: con L3 valido non si attiva mai |
| Box microscopico B.1 ($c\le10^{-6}$, $|x|\le10^{-8}$) | p. 15 | Nessun punto di A41 vi cade (DV1) |
| **Griglia "Corners near-ATM small-price"** ($K\in\{100.5,\dots,110\}$, $T\in\{0.001,0.005,0.01\}$, $\sigma\in\{0.005,\dots,0.05\}$) | App. A, righe 1070–1073 | Ricostruita con l'ipotesi $S=F=100$, $r=0$. Su 60 combinazioni, 22 hanno un prezzo non rappresentabile in double; delle 38 restanti, 23 sono nel box A38. Troncamento massimo 92 ulp, ma > 1 ulp solo in 3 casi. Errore del nostro double contro $v_{\rm ref}$: max **640 ulp**, quasi tutto floating (DV8). Il paper riporta per l'intero dataset Corners un massimo di 329 ulp (Table 4), con una erfcx diversa: **non è un confronto diretto** |

## 5. Classificazione (con le prove)

| Ipotesi | Esito | Prove |
|---|---|---|
| **Errore di implementazione o di riferimento** | **Esclusa** | Le due radici indipendenti concordano entro 1e-97. Le iterate esatte non usano erfcx, e le loro derivate coincidono con `mp.diff`. Il seed L3 in mp è la formula (A2)–(A5) controllata contro il LaTeX (passo 4). Le iterate in double seguono quelle esatte entro il rumore (≤ 2.54 eps·(1+A·κ)) |
| **Limite reale del metodo documentato** (L3 + esattamente 3 passi, Figura 3) | **Sì, in aritmetica esatta** | Con le formule del paper e il percorso della Figura 3, 3 passi lasciano fino a 1.34e-14 relativo (108 ulp). Il teorema garantisce monotonia e convergenza per $n\to\infty$, non un errore dopo 3 passi (P4 A34). È coerente con l'ordine di grandezza degli errori massimi di ThiopheneIV non lucidato nella Table 4 (89–177 ulp su Jäckel/Market), ma non possiamo attribuire quei numeri |
| **Ramo mancante del paper** | **Plausibile solo in parte** | Il paper nomina due volte un seed near-ATM "ordinario" senza formula (A38), e RC01, cioè il caso peggiore pubblicato, ci entra. Ma: (i) dentro quel box il troncamento è sotto il rumore DV8; (ii) **gli 8 punti dove il troncamento è visibile sono tutti fuori dal box**. Un ramo limitato al box A38 non spiegherebbe la parte visibile |

**Conclusione [interpretazione AI, DRAFT].** A41 è una proprietà reale del metodo **come documentato**: seed L3 per tutti gli input (DV5) e 3 passi fissi.
- **Dove conta:** fuori dal box A38, per $h\approx-1\ldots-1.4$ e $v\approx0.05$–$0.2$, dove è visibile a livello di decine di ulp.
- **Dove non conta:** dentro il box A38, perché è nascosta dal rumore di erfcx.

La frase del paper "compress the error to the double-precision floor" (p. 9, righe 834–837) non si può verificare quantitativamente: la Figura 5 è un grafico in scala logaritmica, senza valori tabulati.

## 6. Opzioni (nessuna decisione presa)

1. Accettarla come proprietà documentata del metodo, se Q4 ammette errori ≤ circa 1e-14 relativi.
2. Chiedere all'autore la formula del seed near-ATM "ordinario" (Q22). Da sola però non coprirebbe la parte visibile fuori dal box.
3. Aggiungere un 4° passo. **Cambia il metodo (C19)**; in double aiuta solo dove il troncamento supera il rumore. **Non implementato.**
4. Usare il polish (DV7/Q20). Un passo di Newton dopo i 3 passi ridurrebbe anche il troncamento, ma richiede le formule di Jäckel e la decisione sul prezzo bersaglio. Ipotesi, non verificata.
