# Validazione di `scipy.special.erfcx` e `scipy.special.ndtri` per ThiopheneIV

*Passo 1 di `method_specs/T1_IMPLEMENTATION_READINESS.md` §6. Creato il 2026-11-13.*

**Che cosa non fa:**
- non modifica il solver esistente (`t1_iv_inversion/`);
- non esegue il solver né benchmark;
- non introduce correzioni numeriche: misura soltanto.

## Criteri di valutazione, fissati PRIMA di eseguire i test

**Definizioni**

| Simbolo | Significato |
|---|---|
| eps | $2^{-52}\approx2.2\times10^{-16}$ |
| err_ulp | $|f_{\mathrm{SciPy}}(z)-f_{\mathrm{ref}}(z)|$ diviso per l'ulp del valore di riferimento arrotondato a double |
| err_rel | errore relativo rispetto al riferimento in multiprecisione (mpmath) |
| κ | numero di condizione relativo di $f$ nel punto: $|z\,f'(z)/f(z)|$ per erfcx; $|p\,(\Phi^{-1})'(p)/\Phi^{-1}(p)|$ per ndtri. Dice di quanto un errore relativo di eps **sull'argomento** si amplifica nel risultato |

**Classi per punto**, testate in quest'ordine:
1. **arrotondamento**: err_ulp ≤ 4. È il comportamento atteso da una buona libreria in doppia precisione;
2. **condizionamento**: err_ulp > 4 ma err_rel ≤ κ·eps. L'errore non supera quello che produrrebbe il solo arrotondamento dell'argomento, che nel solver è sempre calcolato in double: è un limite della doppia precisione, non un'instabilità della libreria;
3. **eccesso**: err_rel > κ·eps ed err_ulp > 4. Possibile instabilità o limite della libreria.

**Verdetto per funzione**, valutato sul **dominio usato da ThiopheneIV**, più un controllo indipendente sull'intera retta:

| Verdetto | Condizione |
|---|---|
| **PASS** | Nessun punto in classe "eccesso" nel dominio usato, **e** l'errore propagato al risultato di ThiopheneIV (vedi sotto) non supera l'errore dovuto al solo arrotondamento degli argomenti in double |
| **PASS WITH LIMITATIONS** | Punti in "eccesso" o errori propagati non trascurabili **solo** in regioni delimitate e quantificate, con un rimedio basato sulle fonti già documentato nelle schede |
| **FAIL** | Errori in "eccesso" nel dominio tipico (quotazioni realistiche) senza rimedio documentato, oppure errori propagati più grandi di quelli dovuti all'arrotondamento degli argomenti |

**Requisito di ThiopheneIV usato per il confronto**
- **erfcx:** errore su $\ln c$ (eq. (5)) o $\ln(1-c)$ (eq. (7)), e quindi su $v$, dovuto **solo** a SciPy (argomenti uguali, stessi in double), confrontato con l'errore dovuto **solo** all'arrotondamento degli argomenti (erfcx esatta su argomenti arrotondati).
- **ndtri:** errore sul seed $v_{\mathrm{L3}}$ (eq. (A2)–(A4)) dovuto a `ndtri`, confrontato con quello dovuto all'arrotondamento di $p_3$.

Le tolleranze di accettazione del solver (Q4) **non** sono ancora fissate: il confronto è relativo.

## File

| File | Contenuto |
|---|---|
| `validate_special_functions.py` | Suite riproducibile: genera gli input, calcola i riferimenti mpmath, scrive i risultati |
| `inputs_*.csv` | Input esatti, in esadecimale (`float.hex`), e loro origine |
| `results_*.csv` | Valori SciPy, riferimenti, err_abs, err_rel, err_ulp, κ, classe |
| `summary.json` | Statistiche per regione e ambiente software |
| `REPORT.md` | Interpretazione e verdetti |

**Esecuzione** (da questa cartella):
```bash
python -I validate_special_functions.py
```
