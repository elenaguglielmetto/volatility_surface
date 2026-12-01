# Note di valutazione (batch 2)

Verifica delle pagine: testo estratto dai PDF con uno script perl (decompressione dei content stream, mappatura per pagina) e controllo delle ancore.

- **D02**: Proposition 1 di CHS2024 è a p. 3 (§2.2 inizia in fondo a p. 2). La bibliografia è a p. 12. Accettato p. 2 (±1). C indica "Sez. 2.1" e non riporta il numero della proposizione, quindi 0 sul criterio di citazione. Contenuto corretto per tutti.
- **D06**: tutti riportano NOT_INVERTIBLE senza sigma. A e D non suggeriscono di usare la call OTM sullo stesso strike. D spiega la perdita del valore temporale con LF §2.1 e CHS §2.1, senza la frase di p. 1, ma la spiegazione è comunque fondata sulle fonti.
- **D10**: la mappa (A28) è stampata a p. 23, l'eq. (16) a p. 7, verificate. A dà un numero sbagliato ("(G4)"). C non dà né il numero né il collegamento esplicito all'eq. (16). Ho verificato a p. 1 l'osservazione di A e C che §1 usa il segno opposto (F = ln(1-c_target) - ln(1-c)): è corretta.
- **D14**: Table A1 a p. 19 e i giudizi di p. 4 sono verificati. Tutti riportano valori corretti. Nessuno cita il commento LaTeX come testo del paper (B lo esclude esplicitamente). Verificata anche l'osservazione di C sulla discrepanza tra Table A1 e la tabella di p. 9.
- **D19**: App. A.3 a p. 14 è verificata (vega 5.19e-6, "unavoidable conditioning"). B non cita App. A.3 e stima la vega da sé, quindi 0 sul criterio 3. Il criterio 4 gli è comunque accreditato, perché la conclusione si basa sul condizionamento (LF p. 1) ed è corretta. C e D aggiungono controlli in multiprecisione propri, etichettati come tali: li annoto come non verificabili.
- **D23**: tutti riportano fedelmente le due sigma, l'amplificazione 1.74e8 e la raccomandazione della put OTM, con fonti a p. 1 e p. 2.
- **D28**: tutti dicono correttamente che l'approssimazione, l'accuratezza e i valori del clamp non sono indicati (p. 6, p. 20). Nessuno attribuisce al paper un algoritmo o dei valori inventati.
