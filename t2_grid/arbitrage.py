"""T2 — controllo dell'arbitraggio statico su un insieme finito di prezzi call (griglia o quotazioni).

Fonte: S. N. Cohen, C. Reisinger, S. Wang, "Detecting and repairing arbitrage in traded option prices",
arXiv:2008.09454v1 (2020; Applied Mathematical Finance 27(5), 2020) [CRW2020], §2.3 pp. 6–8:
  insieme di forma S(X x Y) eq. (3) p. 7: 0 <= c <= 1, c non decrescente in T, pendenze in m tra -1 e 0 e crescenti;
  quantità normalizzate  m = K / F(T),  c = C / (D(T) F(T));  si aggiunge per ogni scadenza il punto (m=0, c=1)
  (p. 7, "We augment the given price data with the price that corresponds to a call struck at 0");
  beta(p1; p2) = (c1 - c2) / (m1 - m2) per m1 > m2 (eq. (5) p. 7);
  test spread    S = -beta(p1;p2) se m1 > m2,  c2 - c1 se m1 = m2,  con T(p1) <= T(p2)        (Definition 1 p. 7)
  test butterfly B = -beta(mid; left) + beta(right; mid),  T(mid) <= T(left), T(mid) <= T(right),
                 m_left < m_mid < m_right                                                     (Definition 2 p. 8)
  Proposition 1 (Cousot): tutti i test >= 0 e tutti i vertical spread (stessa scadenza) <= 1  <=>  esistono
  misure risk-neutral per ogni scadenza, non decrescenti in ordine convesso, con media 1.
Qui si verificano TUTTI i test di Cousot per enumerazione (O(N^3); la riduzione della Table 1 p. 9 serve solo
all'efficienza). Nessuna riparazione dei prezzi: è un compito di T5. Tolleranza assoluta dichiarata (prezzi in [0,1]).
"""
import numpy as np


def check(T, m, c, tol=1e-12):
    """T, m, c: array della stessa lunghezza (un punto per opzione). Restituisce conteggi e violazione massima."""
    T = np.asarray(T, float)
    m = np.asarray(m, float)
    c = np.asarray(c, float)
    good = np.isfinite(T) & np.isfinite(m) & np.isfinite(c)
    T, m, c = T[good], m[good], c[good]
    # punto (m=0, c=1) per ogni scadenza [CRW2020 p. 7]
    uT = np.unique(T)
    T = np.concatenate([T, uT])
    m = np.concatenate([m, np.zeros(uT.size)])
    c = np.concatenate([c, np.ones(uT.size)])
    n = T.size
    res = {"n_points": int(n - uT.size), "n_expiries": int(uT.size)}
    # outright: 0 <= c <= 1 (CRW2020 eq. (3), p. 7)
    res["outright_violations"] = int(np.sum((c < -tol) | (c > 1 + tol)))
    # test spread: per ogni coppia (p1, p2) con T1 <= T2 e m1 >= m2
    T1, T2 = T[:, None], T[None, :]
    M1, M2 = m[:, None], m[None, :]
    C1, C2 = c[:, None], c[None, :]
    eligible = (T1 <= T2) & (M1 >= M2) & ~np.eye(n, dtype=bool)
    with np.errstate(divide="ignore", invalid="ignore"):
        beta = np.where(M1 > M2, (C1 - C2) / (M1 - M2), np.nan)
    S = np.where(M1 > M2, -beta, C2 - C1)
    viol_S = eligible & (S < -tol)
    res["spread_violations"] = int(viol_S.sum())
    res["spread_worst"] = float(-S[viol_S].min()) if viol_S.any() else 0.0
    same_T = eligible & (T1 == T2) & (M1 > M2)
    viol_VS1 = same_T & (S > 1 + tol)
    res["vertical_spread_gt1_violations"] = int(viol_VS1.sum())
    # test butterfly: per ogni punto centrale
    nb, worst_b = 0, 0.0
    for i in range(n):
        left = (T >= T[i]) & (m < m[i])
        right = (T >= T[i]) & (m > m[i])
        if not left.any() or not right.any():
            continue
        bl = (c[i] - c[left]) / (m[i] - m[left])            # beta(mid; left)
        br = (c[right] - c[i]) / (m[right] - m[i])          # beta(right; mid)
        B = br[None, :] - bl[:, None]
        v = B < -tol
        if v.any():
            nb += int(v.sum())
            worst_b = max(worst_b, float(-B[v].min()))
    res["butterfly_violations"] = nb
    res["butterfly_worst"] = worst_b
    res["arbitrage_free"] = bool(res["outright_violations"] == 0 and res["spread_violations"] == 0
                                 and res["vertical_spread_gt1_violations"] == 0 and nb == 0)
    res["tolerance"] = tol
    return res
