# Access log

## File letti (nella cartella di lavoro)
- INSTRUCTIONS.md, QUESTIONS.md, T2_TOOL_SPEC.md
- INITIAL_RETRIEVAL.md (passaggi iniziali per D01–D13; letto per intero a sezioni)

## Ricerche (rag_search.py)
1. D10: "normalised call price c = C/(D F) normalised strike k = K/F zero strike call" --k 6 → CRW2020 p. 6 (T2P0283), p. 13 (T2P0303), p. 4, p. 9; M2023 p. 3; MM2023 p. 6
2. D10: "add call option with zero strike k=0 price c=1 for each expiry boundary condition" --k 6 → CRW2020 p. 7 (T2P0286); GJ2014 p. 4 (T2P0216, usato anche per D06)
3. D01/D06: "theorem SSVI surface free of butterfly arbitrage if theta phi(theta)(1+|rho|)<4 and theta phi(theta)^2 (1+|rho|) <= 4" --k 6 → GJ2014 p. 14 (T2P0236, Teorema thm:Butterfly), p. 15, p. 16, p. 11, p. 17
4. D05: "interpolation between two maturities eSSVI parameters linear in theta, theta rho, psi between calibrated slices" --k 8 → M2022 p. 16 (T2P0200), p. 5, p. 6, p. 17; GJ2014 p. 23
5. D13: "extrapolation before the first maturity theta_t = lambda theta_1 ..." --k 6 → M2022 p. 17 (T2P0203, T2P0204, T2P0205); GJ2014 p. 22
6. D05: "interpolated parameters satisfy Butterfly arbitrage conditions convexity psi_t rho_t interpolation proof" --k 5 → M2022 p. 16, p. 4, p. 3; GJ2014 p. 21

## Chiamate allo strumento T2
- D03: `parity_forward` (strikes/bid/ask indicati, discount 0.997529, method interval_trimmed) → execution_id 6412128ed5f58ff3
- D11: `strike_from_delta` (delta 0.25, sigma 0.15, maturity 0.1643835616438356, forward 6400) → execution_id 950bb8a9cdb5460d

## Difficoltà
- I passaggi riportano etichette LaTeX (es. `lem:NoButterflyArb`, `eq:gBut`, `thm:Butterfly`) e non sempre i numeri di lemma/equazione; per il teorema GJ il numero 4.2 è preso dalla citazione in M2022.
- D05: la parte della dimostrazione di M2022 sull'assenza di arbitraggio butterfly per la fetta interpolata non è emersa nei passaggi recuperati.
- D02: la fonte non specifica il metodo numerico esatto della stima forward/sconto dalla put-call parity.
- D04: i valori intermedi dei 17 punti di delta non sono elencati nei passaggi.
