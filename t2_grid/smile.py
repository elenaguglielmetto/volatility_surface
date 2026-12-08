"""T2 — interpolazione di una smile (una scadenza) tra strike osservati, nella coordinata k = ln(K/F).

Metodi a confronto (nessuno è assunto migliore a priori; confronto in t2_grid/bench/):
  linear_iv    interpolazione lineare della volatilità implicita in k — schema principale di MM2023 §6.3 p. 26
               ("we interpolate linearly on the log-forward moneyness direction since data is dense enough").
  pchip_price  spline cubica monotona (PCHIP, Fritsch–Carlson via scipy) sui prezzi call normalizzati
               c(k) = C/(D F) in funzione di k, poi inversione con il motore T1 — schema alternativo di MM2023 §6.3
               p. 26 ("monotonic cubic splines on the log-forward moneyness direction" su prezzi normalizzati).
               MM2023 aggiunge punti sintetici agli estremi; qui no (nessuna estrapolazione, scelta nostra).
  linear_w     interpolazione lineare della varianza totale w = sigma^2 T in k (variante nostra, di confronto).
  cubic_iv     spline cubica naturale sulla volatilità (non preserva la forma: inclusa solo come confronto).
  linear_iv_delta / linear_w_delta  interpolazione lineare della IV (o di w) nella coordinata DELTA, come nella
               procedura di M2023 §3 p. 5 ("interpolate pairs (delta(k), sigma(k)) ... with a chosen method"); il ritorno a k
               usa l(delta) = (N^{-1}(delta) - s/2) s, s = sigma(delta) sqrt T, con l(delta(k)) = -k (M2023 eq. (5) e
               Lemma 3.1 p. 6), risolta per bisezione. Richiede delta strettamente decrescente in k (M2023 Lemma 4.1): i
               punti che la violano sono scartati e contati in `n_dropped` (scelta nostra, per poter confrontare).
Fuori da [k_min, k_max] osservati il valore è nan: nessuna estrapolazione in k (scelta nostra, dichiarata).
"""
import math

import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.special import ndtr, ndtri

from t1_system.engine.api import implied_volatility

METHODS = ("linear_iv", "pchip_price", "linear_w", "cubic_iv", "linear_iv_delta", "linear_w_delta")


def normalized_call(k, sigma, T):
    """c(k) = C / (D F) = N(d1) - e^k N(d2), con d_{1,2} di M2023 §2 (prezzo call non scontato su forward 1)."""
    s = sigma * math.sqrt(T)
    a = -k / s + 0.5 * s
    return float(ndtr(a) - math.exp(k) * ndtr(a - s))


def iv_from_normalized_call(c, k, T):
    """Inversione con il motore di produzione T1 (non modificato): forward 1, strike e^k, sconto 1.

    Si inverte la gamba OTM (call se k >= 0, put altrimenti, con P = c - (1 - e^k) per parità) per non perdere
    cifre sottraendo il valore intrinseco, come in T1.
    """
    K = math.exp(k)
    if k >= 0:
        r = implied_volatility("call", c, 1.0, K, T, 1.0)
    else:
        r = implied_volatility("put", c - (1.0 - K), 1.0, K, T, 1.0)
    return r.sigma if r.status.startswith("OK") else math.nan


class Smile:
    """Smile interpolata di una scadenza: sigma(k) per k in [k_min, k_max], nan fuori."""

    def __init__(self, k, sigma, T, method="linear_iv"):
        k = np.asarray(k, float)
        sigma = np.asarray(sigma, float)
        o = np.argsort(k)
        k, sigma = k[o], sigma[o]
        keep = np.concatenate([[True], np.diff(k) > 0])          # strike duplicati: si tiene il primo
        self.k, self.sigma, self.T, self.method = k[keep], sigma[keep], float(T), method
        if self.k.size < 2:
            raise ValueError("servono almeno due strike per interpolare una smile")
        self.k_min, self.k_max = float(self.k[0]), float(self.k[-1])
        if method == "pchip_price":
            c = np.array([normalized_call(kk, ss, self.T) for kk, ss in zip(self.k, self.sigma)])
            self._f = PchipInterpolator(self.k, c, extrapolate=False)
        elif method == "cubic_iv":
            self._f = CubicSpline(self.k, self.sigma, bc_type="natural", extrapolate=False)
        elif method in ("linear_iv_delta", "linear_w_delta"):
            sq = math.sqrt(self.T)
            dl = ndtr(-self.k / (self.sigma * sq) + 0.5 * self.sigma * sq)
            keep, last = [], math.inf                       # delta strettamente decrescente in k
            for i, d in enumerate(dl):
                if d < last:
                    keep.append(i); last = d
            self.n_dropped = int(self.k.size - len(keep))
            kk, ss, dd = self.k[keep], self.sigma[keep], dl[keep]
            o2 = np.argsort(dd)                              # delta crescente
            self._dl, self._sg = dd[o2], ss[o2]
            self.k_min, self.k_max = float(kk.min()), float(kk.max())
        elif method not in ("linear_iv", "linear_w"):
            raise ValueError(f"metodo sconosciuto: {method}")

    def __call__(self, kq):
        scalar = np.ndim(kq) == 0
        kq = np.atleast_1d(np.asarray(kq, float))
        out = np.full(kq.shape, np.nan)
        inside = (kq >= self.k_min) & (kq <= self.k_max)
        if inside.any():
            x = kq[inside]
            if self.method == "linear_iv":
                out[inside] = np.interp(x, self.k, self.sigma)
            elif self.method == "linear_w":
                out[inside] = np.sqrt(np.interp(x, self.k, self.sigma ** 2 * self.T) / self.T)
            elif self.method == "cubic_iv":
                out[inside] = self._f(x)
            elif self.method in ("linear_iv_delta", "linear_w_delta"):
                out[inside] = [self._sigma_from_k_via_delta(float(kq_)) for kq_ in x]
            else:   # pchip_price
                c = self._f(x)
                out[inside] = [iv_from_normalized_call(float(cc), float(kk), self.T) for cc, kk in zip(c, x)]
        return float(out[0]) if scalar else out

    def _sigma_of_delta(self, d):
        if self.method == "linear_iv_delta":
            return float(np.interp(d, self._dl, self._sg))
        return math.sqrt(float(np.interp(d, self._dl, self._sg ** 2)))   # w lineare in delta (T fisso)

    def _sigma_from_k_via_delta(self, k, tol=1e-15, maxit=200):
        """Risolve l(delta) = -k sull'intervallo di delta osservato (M2023 eq. (5), Lemma 3.1) per bisezione."""
        sq = math.sqrt(self.T)
        def g(d):
            s = self._sigma_of_delta(d) * sq
            return (ndtri(d) - 0.5 * s) * s + k
        a, b = float(self._dl[0]), float(self._dl[-1])
        ga, gb = g(a), g(b)
        tol_g = 1e-12 * max(1.0, abs(k))                  # estremi: uguaglianza a meno dell'arrotondamento
        if abs(ga) <= tol_g:
            return self._sigma_of_delta(a)
        if abs(gb) <= tol_g:
            return self._sigma_of_delta(b)
        if ga * gb > 0:
            return math.nan
        for _ in range(maxit):
            m = 0.5 * (a + b)
            gm = g(m)
            if (gm < 0) == (ga < 0):
                a, ga = m, gm
            else:
                b = m
            if b - a <= tol:
                break
        return self._sigma_of_delta(0.5 * (a + b))

    def total_variance(self, kq):
        s = self(kq)
        return s * s * self.T
