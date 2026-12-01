# Domande — test di fedeltà alle fonti T1 (v0.1, 2026-11-13)

Fonti: F. Le Floc'h, *Faster Monotone Implied Volatility Solver*, arXiv:2605.22427 v3 ("LF2026"); J. Choi, J. Huh, N. Su, *Tighter 'uniform bounds for Black–Scholes implied volatility' and the applications to root-finding*, arXiv:2302.08758 v2 ("CHS2024").

Per ogni risposta indicare:
- paper;
- pagina del PDF;
- sezione;
- numero di equazione, teorema o proposizione.

Distinguere ciò che è dimostrato, assunto, solo empirico o scelta di implementazione. Se l'informazione non è nelle fonti, dirlo.

1. Scrivi la formula di Black normalizzata usata da ThiopheneIV e definisci $x$, $c$ e $v$. I prezzi sono scontati o non scontati?
2. Come viene trattata una put in the money prima dell'inversione? Scrivi la trasformazione e le variabili $F_*$, $K_*$ che ne risultano.
3. Scrivi la rappresentazione di $\ln c$ tramite la funzione erfcx (Proposizione 1 di LF2026), definendo tutti i simboli.
4. Scrivi la formula completa del seed L3 usato da ThiopheneIV per $k>0$, compreso il caso $z_3<0$. Come viene trattato il caso $k=0$?
5. Scrivi gli aggiornamenti di Euler–Chebyshev e di Halley usati da ThiopheneIV. Su quale funzione obiettivo si applica ciascuno, quando si usa l'uno o l'altro, e quante iterazioni si fanno?
6. La convergenza monotona di ThiopheneIV è garantita anche in aritmetica in doppia precisione?
7. Che cosa garantiscono i risultati del paper sull'errore dopo le tre iterazioni usate in produzione?
8. Quali sono le ipotesi del Theorem A1 di LF2026 (convergenza di Euler–Chebyshev)?
9. Il Theorem A2 di LF2026 (Halley sull'obiettivo complementare) richiede che il valore iniziale sia il seed L3? Qual è la funzione obiettivo usata nel teorema?
10. Chi dimostra che il seed L3 è un limite inferiore della volatilità implicita, e in quale risultato?
11. Su quali risultati, interni ed esterni al paper, si appoggia la dimostrazione che $L_3$ è un lower bound?
12. In quali condizioni ThiopheneIV entra nel ramo "microscopico di Bachelier", e che cosa succede in quel ramo?
13. Quando si applica il polish di Jäckel–Newton di ThiopheneIV+, con quale formula, e quando è effettivamente utile?
14. Quale accuratezza ottiene ThiopheneIV sulle quotazioni reali delle opzioni SPX?
15. Quali sono i coefficienti del polinomio $\Omega(q,e)$ usato da Jäckel nella Regione I del valutatore di prezzo espanso?
